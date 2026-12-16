"""H02-A/B: private staging-root primitives for synthetic integrity tests.

POSIX only. No application or account integration. A trusted caller selects a
private, canonical absolute root; cooperating writers must hold the same flock.
No defense against an uncooperative same-UID process moving an already opened
ancestor, changing mount topology, or mutating the root. No restore/overwrite
operation, metadata preservation, or power-loss guarantee is provided here.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import errno
import fcntl
import os
import stat
import unicodedata
import uuid

MAX_BYTES = 64 * 1024 * 1024
MAX_ENTRIES = 10000
MAX_DEPTH = 64


@dataclass(frozen=True)
class InventoryEntry:
    path: str
    kind: str
    mode: int
    size: int
    uid: int
    gid: int
    device: int
    inode: int
    links: int
    mtime_ns: int
    link_target: str | None = None
    link_scope: str | None = None
    extended_metadata: str = "UNVERIFIED"
    staging_name_hint: bool = False


class SafetyError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _parts(path):
    if not isinstance(path, str) or not path or '\\' in path or '\x00' in path:
        raise SafetyError('INVALID_PATH')
    parts = path.split('/')
    if any(p in ('', '.', '..') for p in parts):
        raise SafetyError('INVALID_PATH')
    return parts


def _key(name):
    return unicodedata.normalize('NFC', name).casefold()


def _match(fd, name):
    names = [n for n in os.listdir(fd) if _key(n) == _key(name)]
    if names and names != [name]:
        raise SafetyError('NAME_ALIAS')
    return bool(names)


def _identity(st):
    return st.st_dev, st.st_ino, stat.S_IFMT(st.st_mode)


def _version(st):
    return _identity(st), st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_nlink


def _stat(fd, name):
    if not _match(fd, name):
        raise SafetyError('NOT_FOUND')
    try:
        return os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError as exc:
        raise SafetyError('CHANGED') from exc


def _check(st, device, directory=False):
    if stat.S_ISLNK(st.st_mode):
        raise SafetyError('SYMLINK')
    if st.st_dev != device:
        raise SafetyError('CROSS_DEVICE')
    if directory:
        if not stat.S_ISDIR(st.st_mode):
            raise SafetyError('NOT_DIRECTORY')
    else:
        if not stat.S_ISREG(st.st_mode):
            raise SafetyError('NOT_REGULAR')
        if st.st_nlink != 1:
            raise SafetyError('HARDLINK')


def _link_scope(path, target):
    # Pure lexical classification: do not resolve, stat, or access the target.
    if target.startswith('/'):
        return 'ABSOLUTE_UNRESOLVED'
    depth = len(path.split('/')) - 1
    for part in target.split('/'):
        if part in ('', '.'):
            continue
        if part == '..':
            depth -= 1
            if depth < 0:
                return 'LEXICAL_ESCAPE'
        else:
            depth += 1
    return 'RELATIVE_UNRESOLVED'


def _entry_stat(fd, name):
    try:
        return os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError as exc:
        raise SafetyError('CHANGED') from exc


def _inventory_names(fd):
    names = sorted(os.listdir(fd), key=os.fsencode)
    keys = set()
    for name in names:
        _parts(name)
        key = _key(name)
        if key in keys:
            raise SafetyError('NAME_ALIAS')
        keys.add(key)
    return names


class SafeRoot:
    """Exclusive, descriptor-relative access to one caller-approved staging root."""

    def __init__(self, root):
        self._fd = None
        raw = os.fspath(root)
        if (not isinstance(raw, str) or not raw.startswith('/') or raw == '/'):
            raise SafetyError('UNSAFE_ROOT')
        try:
            parts = _parts(raw[1:])
        except SafetyError as exc:
            raise SafetyError('UNSAFE_ROOT') from exc
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        fd = None
        try:
            fd = os.open('/', flags)
            for part in parts:
                child = os.open(part, flags, dir_fd=fd)
                os.close(fd)
                fd = child
            st = os.fstat(fd)
            if st.st_uid != os.geteuid() or st.st_mode & 0o077:
                raise SafetyError('UNSAFE_ROOT')
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise SafetyError('BUSY') from exc
            self._device = st.st_dev
            self._fd = fd
            fd = None
        except OSError as exc:
            raise SafetyError('UNSAFE_ROOT') from exc
        finally:
            if fd is not None:
                os.close(fd)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        if self._fd is not None:
            fd, self._fd = self._fd, None
            os.close(fd)

    @contextmanager
    def _parent(self, path):
        if self._fd is None:
            raise SafetyError('CLOSED')
        parts = _parts(path)
        fd = os.dup(self._fd)
        try:
            for name in parts[:-1]:
                before = _stat(fd, name)
                _check(before, self._device, directory=True)
                try:
                    child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                    dir_fd=fd)
                except OSError as exc:
                    if exc.errno in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP):
                        raise SafetyError('CHANGED') from exc
                    raise
                try:
                    after = os.fstat(child)
                    _check(after, self._device, directory=True)
                    if _identity(before) != _identity(after):
                        raise SafetyError('CHANGED')
                except BaseException:
                    os.close(child)
                    raise
                os.close(fd)
                fd = child
            yield fd, parts[-1]
        except PermissionError as exc:
            raise SafetyError('PERMISSION_DENIED') from exc
        except OSError as exc:
            raise SafetyError('IO_ERROR') from exc
        finally:
            os.close(fd)

    def inventory(self, *, max_entries=MAX_ENTRIES, max_depth=MAX_DEPTH):
        """Inventory metadata without reading file contents or following links.

        The result is all-or-error, not a snapshot of a changing tree. Raw link
        targets are retained as data, never resolved. No ACL/xattr verification.
        A staging-name hint is not proof of provenance or permission to delete.
        """
        if self._fd is None:
            raise SafetyError('CLOSED')
        if (type(max_entries) is not int or not 1 <= max_entries <= MAX_ENTRIES or
                type(max_depth) is not int or not 1 <= max_depth <= MAX_DEPTH):
            raise SafetyError('INVENTORY_LIMIT')
        entries = []

        def walk(fd, prefix, depth):
            initial = os.fstat(fd)
            names = _inventory_names(fd)
            if names and (depth > max_depth or len(entries) + len(names) > max_entries):
                raise SafetyError('INVENTORY_LIMIT')
            for name in names:
                if len(entries) >= max_entries:
                    raise SafetyError('INVENTORY_LIMIT')
                path = prefix + name
                st = _entry_stat(fd, name)
                if st.st_dev != self._device:
                    raise SafetyError('CROSS_DEVICE')
                target = scope = None
                if stat.S_ISLNK(st.st_mode):
                    kind = 'symlink'
                    try:
                        target = os.readlink(name, dir_fd=fd)
                    except OSError as exc:
                        if exc.errno in (errno.ENOENT, errno.EINVAL):
                            raise SafetyError('CHANGED') from exc
                        raise
                    scope = _link_scope(path, target)
                elif stat.S_ISDIR(st.st_mode):
                    kind = 'directory'
                elif stat.S_ISREG(st.st_mode):
                    kind = 'regular' if st.st_nlink == 1 else 'hardlink'
                else:
                    kind = 'special'
                entries.append(InventoryEntry(
                    path, kind, stat.S_IMODE(st.st_mode), st.st_size, st.st_uid,
                    st.st_gid, st.st_dev, st.st_ino, st.st_nlink, st.st_mtime_ns,
                    target, scope, staging_name_hint=name.startswith('.cs-stage-')))
                if kind == 'directory':
                    try:
                        child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                        dir_fd=fd)
                    except OSError as exc:
                        if exc.errno in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP):
                            raise SafetyError('CHANGED') from exc
                        raise
                    try:
                        _check(os.fstat(child), self._device, directory=True)
                        if _version(st) != _version(os.fstat(child)):
                            raise SafetyError('CHANGED')
                        walk(child, path + '/', depth + 1)
                        if _version(st) != _version(os.fstat(child)):
                            raise SafetyError('CHANGED')
                    finally:
                        os.close(child)
                if _version(st) != _version(_entry_stat(fd, name)):
                    raise SafetyError('CHANGED')
            if names != _inventory_names(fd) or _version(initial) != _version(os.fstat(fd)):
                raise SafetyError('CHANGED')

        fd = os.dup(self._fd)
        try:
            walk(fd, '', 1)
            return tuple(entries)
        except PermissionError as exc:
            raise SafetyError('PERMISSION_DENIED') from exc
        except OSError as exc:
            raise SafetyError('IO_ERROR') from exc
        finally:
            os.close(fd)

    def read(self, path, max_bytes=MAX_BYTES):
        if type(max_bytes) is not int or not 0 <= max_bytes <= MAX_BYTES:
            raise SafetyError('SIZE_LIMIT')
        with self._parent(path) as (parent, name):
            before = _stat(parent, name)
            _check(before, self._device)
            if before.st_size > max_bytes:
                raise SafetyError('SIZE_LIMIT')
            try:
                fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                             dir_fd=parent)
            except OSError as exc:
                if exc.errno in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP):
                    raise SafetyError('CHANGED') from exc
                raise
            try:
                after = os.fstat(fd)
                if _version(before) != _version(after):
                    raise SafetyError('CHANGED')
                _check(after, self._device)
                with os.fdopen(os.dup(fd), 'rb') as stream:
                    content = stream.read(max_bytes + 1)
                if len(content) > max_bytes:
                    raise SafetyError('SIZE_LIMIT')
                if (_version(after) != _version(os.fstat(fd)) or
                        _version(after) != _version(_stat(parent, name)) or
                        len(content) != after.st_size):
                    raise SafetyError('CHANGED')
                return content
            finally:
                os.close(fd)

    def create(self, path, content):
        """Publish new bytes without overwrite; never remove an existing destination.

        IO_ERROR before publication is not success. PUBLICATION_UNCERTAIN means
        publication occurred, but staging cleanup or directory sync failed; a
        future journal must reconcile that state instead of retrying blindly.
        """
        if not isinstance(content, bytes) or len(content) > MAX_BYTES:
            raise SafetyError('SIZE_LIMIT')
        with self._parent(path) as (parent, name):
            if _match(parent, name):
                raise SafetyError('EXISTS')
            temporary = '.cs-stage-' + uuid.uuid4().hex
            created = published = False
            try:
                fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=parent)
                created = True
                with os.fdopen(fd, 'wb') as stream:
                    os.fchmod(stream.fileno(), 0o600)
                    stream.write(content)
                    stream.flush()
                    os.fsync(stream.fileno())
                if _match(parent, name):
                    raise SafetyError('EXISTS')
                try:
                    os.link(temporary, name, src_dir_fd=parent, dst_dir_fd=parent,
                            follow_symlinks=False)
                except FileExistsError as exc:
                    raise SafetyError('EXISTS') from exc
                published = True
            finally:
                if created:
                    try:
                        os.unlink(temporary, dir_fd=parent)
                    except OSError as exc:
                        raise SafetyError('PUBLICATION_UNCERTAIN' if published else
                                          'STAGING_CLEANUP_FAILED') from exc
            try:
                os.fsync(parent)
            except OSError as exc:
                raise SafetyError('PUBLICATION_UNCERTAIN') from exc

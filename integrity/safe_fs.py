"""H02-A: private staging-root primitives for synthetic integrity tests.

POSIX only. No application or account integration. A trusted caller selects a
private, canonical absolute root; cooperating writers must hold the same flock.
No defense against an uncooperative same-UID process moving an already opened
ancestor, changing mount topology, or mutating the root. No restore/overwrite
operation, metadata preservation, or power-loss guarantee is provided here.
"""
from contextlib import contextmanager
import errno
import fcntl
import os
import stat
import unicodedata
import uuid

MAX_BYTES = 64 * 1024 * 1024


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

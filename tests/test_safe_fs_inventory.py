"""H02-B synthetic inventory, independent process and permission requirements."""
import errno
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from integrity.safe_fs import SafeRoot, SafetyError

CHILD = '''
import os, sys
from integrity.safe_fs import SafeRoot, SafetyError
try:
    with SafeRoot(sys.argv[1]) as fs:
        print('LOCKED', flush=True)
        sys.stdin.read()
except SafetyError as exc:
    print(exc.code, flush=True)
'''
CRASH_CHILD = '''
import os, sys
from integrity.safe_fs import SafeRoot
from unittest.mock import patch

def pause_before_publish(*args, **kwargs):
    print('STAGED', flush=True)
    sys.stdin.read()
    raise RuntimeError('unexpected continuation')

with SafeRoot(sys.argv[1]) as fs, patch('integrity.safe_fs.os.link', side_effect=pause_before_publish):
    fs.create('new', b'candidate')
'''


class InventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='h02b-')
        self.addCleanup(tmp.cleanup)
        self.parent = Path(tmp.name).resolve()
        self.root = self.parent / 'root'
        self.root.mkdir(mode=0o700)
        self.outside = self.parent / 'outside'
        self.outside.mkdir()
        (self.outside / 'sentinel').write_bytes(b'untouched')

    def assert_code(self, code, action, *args, **kwargs):
        with self.assertRaises(SafetyError) as ctx:
            action(*args, **kwargs)
        self.assertEqual(ctx.exception.code, code)

    def entries(self):
        with SafeRoot(self.root) as fs:
            return {entry.path: entry for entry in fs.inventory()}

    def test_inventory_records_nested_files_and_metadata(self):
        (self.root / 'nested').mkdir(mode=0o700)
        target = self.root / 'nested/file'
        target.write_bytes(b'payload')
        target.chmod(0o640)
        entries = self.entries()
        self.assertEqual(set(entries), {'nested', 'nested/file'})
        self.assertEqual(entries['nested'].kind, 'directory')
        entry = entries['nested/file']
        st = target.stat()
        self.assertEqual((entry.kind, entry.mode, entry.size, entry.uid, entry.gid,
                          entry.device, entry.inode, entry.links, entry.mtime_ns),
                         ('regular', 0o640, 7, st.st_uid, st.st_gid, st.st_dev,
                          st.st_ino, 1, st.st_mtime_ns))
        self.assertIsNone(entry.link_target)
        self.assertEqual(entry.extended_metadata, 'UNVERIFIED')

    def test_inventory_symlinks_preserves_literal_targets_without_following(self):
        (self.root / 'dir').mkdir()
        (self.root / 'dir/file').write_bytes(b'x')
        targets = {'external': str(self.outside), 'internal': 'dir',
                   'dangling': 'missing', 'loop': 'loop',
                   'escape': '../outside', 'dir/relative': '../dir/file'}
        for path, target in targets.items():
            (self.root / path).symlink_to(target)
        entries = self.entries()
        self.assertEqual(set(entries), {'dir', 'dir/file', *targets})
        self.assertEqual({p: entries[p].link_target for p in targets}, targets)
        self.assertTrue(all(entries[p].kind == 'symlink' for p in targets))
        self.assertEqual(entries['external'].link_scope, 'ABSOLUTE_UNRESOLVED')
        self.assertEqual(entries['escape'].link_scope, 'LEXICAL_ESCAPE')
        for path in ('internal', 'dangling', 'loop', 'dir/relative'):
            self.assertEqual(entries[path].link_scope, 'RELATIVE_UNRESOLVED')
        self.assertEqual((self.outside / 'sentinel').read_bytes(), b'untouched')
        self.assertTrue(all((self.root / p).is_symlink() for p in targets))

    def test_inventory_hardlink_identity_and_special_file_without_opening(self):
        (self.root / 'file').write_bytes(b'x')
        os.link(self.root / 'file', self.root / 'alias')
        os.mkfifo(self.root / 'pipe')
        real_open = os.open
        def reject_file_open(path, flags, *args, **kwargs):
            self.assertTrue(flags & os.O_DIRECTORY, 'inventory opened file contents')
            return real_open(path, flags, *args, **kwargs)
        with patch('integrity.safe_fs.os.open', side_effect=reject_file_open):
            entries = self.entries()
        a, b = entries['alias'], entries['file']
        self.assertEqual((a.kind, b.kind, a.links, b.links), ('hardlink', 'hardlink', 2, 2))
        self.assertEqual((a.device, a.inode), (b.device, b.inode))
        self.assertEqual(entries['pipe'].kind, 'special')

    def test_inventory_deterministic_order(self):
        (self.root / 'z').write_bytes(b'z')
        (self.root / 'a').mkdir()
        (self.root / 'a/b').write_bytes(b'b')
        with SafeRoot(self.root) as fs:
            first = fs.inventory()
            self.assertEqual([x.path for x in first], ['a', 'a/b', 'z'])
            self.assertEqual(first, fs.inventory())

    def test_inventory_bounds_and_closed_root(self):
        (self.root / 'a').mkdir()
        (self.root / 'a/b').write_bytes(b'b')
        with SafeRoot(self.root) as fs:
            self.assert_code('INVENTORY_LIMIT', fs.inventory, max_entries=1)
            self.assert_code('INVENTORY_LIMIT', fs.inventory, max_depth=1)
            self.assert_code('INVENTORY_LIMIT', fs.inventory, max_entries=True)
            self.assert_code('INVENTORY_LIMIT', fs.inventory, max_depth=0)
            self.assertEqual(len(fs.inventory(max_entries=2, max_depth=2)), 2)
        self.assert_code('CLOSED', fs.inventory)

    def test_inventory_refuses_ambiguous_names(self):
        (self.root / 'Report').write_bytes(b'x')
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.listdir', return_value=['Report', 'report']):
            self.assert_code('NAME_ALIAS', fs.inventory)
        self.assertEqual((self.root / 'Report').read_bytes(), b'x')

    def test_inventory_refuses_unsupported_name(self):
        (self.root / 'back\\slash').write_bytes(b'x')
        with SafeRoot(self.root) as fs:
            self.assert_code('INVALID_PATH', fs.inventory)
        self.assertEqual((self.root / 'back\\slash').read_bytes(), b'x')

    def test_inventory_detects_symlink_replacement_during_readlink(self):
        path = self.root / 'alias'
        path.symlink_to('missing')
        original = os.readlink
        def race(name, *args, **kwargs):
            target = original(name, *args, **kwargs)
            path.rename(self.root / 'old')
            path.symlink_to(self.outside)
            return target
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.readlink', side_effect=race):
            self.assert_code('CHANGED', fs.inventory)
        self.assertEqual(os.readlink(path), str(self.outside))

    def test_inventory_detects_directory_swap_before_open(self):
        (self.root / 'nested').mkdir()
        original = os.open
        def race(name, flags, *args, **kwargs):
            if name == 'nested':
                (self.root / 'nested').rename(self.root / 'old')
                (self.root / 'nested').symlink_to(self.outside)
            return original(name, flags, *args, **kwargs)
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.open', side_effect=race):
            self.assert_code('CHANGED', fs.inventory)
        self.assertEqual((self.outside / 'sentinel').read_bytes(), b'untouched')

    def test_inventory_detects_new_directory_entry(self):
        (self.root / 'file').write_bytes(b'x')
        original = os.listdir
        calls = 0
        def race(fd):
            nonlocal calls
            names = original(fd)
            calls += 1
            if calls == 1:
                (self.root / 'added').write_bytes(b'new')
            return names
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.listdir', side_effect=race):
            self.assert_code('CHANGED', fs.inventory)
        self.assertEqual((self.root / 'added').read_bytes(), b'new')

    def test_inventory_denied_directory_does_not_return_partial_inventory(self):
        (self.root / 'a').write_bytes(b'x')
        (self.root / 'z').mkdir()
        real = os.open
        def deny(name, flags, *args, **kwargs):
            if name == 'z':
                raise PermissionError(errno.EACCES, 'synthetic permission denial')
            return real(name, flags, *args, **kwargs)
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.open', side_effect=deny):
            self.assert_code('PERMISSION_DENIED', fs.inventory)
        self.assertEqual((self.root / 'a').read_bytes(), b'x')

    def test_read_permission_denied_is_explicit(self):
        (self.root / 'file').write_bytes(b'x')
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.open', side_effect=PermissionError(errno.EACCES, 'synthetic')):
            self.assert_code('PERMISSION_DENIED', fs.read, 'file')
        self.assertEqual((self.root / 'file').read_bytes(), b'x')

    def test_create_permission_denied_does_not_publish(self):
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.open', side_effect=PermissionError(errno.EACCES, 'synthetic')):
            self.assert_code('PERMISSION_DENIED', fs.create, 'new', b'x')
        self.assertEqual(list(self.root.iterdir()), [])

    def child(self, program=CHILD):
        proc = subprocess.Popen([sys.executable, '-c', program, str(self.root)],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)
        def cleanup():
            if proc.poll() is None:
                proc.kill()
            proc.communicate(timeout=10)
        self.addCleanup(cleanup)
        ready, _, _ = select.select([proc.stdout], [], [], 10)
        self.assertTrue(ready, 'child did not report readiness')
        return proc, proc.stdout.readline().strip()

    def test_lock_excludes_independent_process(self):
        with SafeRoot(self.root):
            proc, status = self.child()
            self.assertEqual(status, 'BUSY')
            self.assertEqual(proc.wait(timeout=10), 0)

    def test_lock_released_after_normal_process_exit(self):
        proc, status = self.child()
        self.assertEqual(status, 'LOCKED')
        self.assert_code('BUSY', SafeRoot, self.root)
        proc.communicate('', timeout=10)
        self.assertEqual(proc.returncode, 0)
        with SafeRoot(self.root) as fs:
            fs.create('new', b'x')
        self.assertEqual((self.root / 'new').read_bytes(), b'x')

    def test_lock_released_after_process_sigkill(self):
        proc, status = self.child()
        self.assertEqual(status, 'LOCKED')
        self.assert_code('BUSY', SafeRoot, self.root)
        proc.kill()
        self.assertEqual(proc.wait(timeout=10), -signal.SIGKILL)
        with SafeRoot(self.root) as fs:
            fs.create('new', b'x')
        self.assertEqual((self.root / 'new').read_bytes(), b'x')

    def test_sigkill_before_publish_preserves_original_and_exposes_staging(self):
        (self.root / 'original').write_bytes(b'original')
        proc, status = self.child(CRASH_CHILD)
        self.assertEqual(status, 'STAGED')
        proc.kill()
        self.assertEqual(proc.wait(timeout=10), -signal.SIGKILL)
        with SafeRoot(self.root) as fs:
            self.assertEqual(fs.read('original'), b'original')
            self.assert_code('NOT_FOUND', fs.read, 'new')
            entries = fs.inventory()
            candidates = [x for x in entries if x.path.startswith('.cs-stage-')]
            self.assertEqual(len(candidates), 1)
            self.assertEqual(candidates[0].kind, 'regular')
            self.assertTrue(candidates[0].staging_name_hint)
            self.assertEqual(fs.read(candidates[0].path), b'candidate')
        self.assertEqual((self.root / 'original').read_bytes(), b'original')
        self.assertFalse((self.root / 'new').exists())

    def test_staging_name_hint_does_not_delete_or_certify_origin(self):
        path = self.root / '.cs-stage-example'
        path.write_bytes(b'not necessarily ours')
        entry = self.entries()[path.name]
        self.assertTrue(entry.staging_name_hint)
        self.assertEqual(path.read_bytes(), b'not necessarily ours')

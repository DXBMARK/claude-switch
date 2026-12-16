"""Synthetic H02-A requirements. No application imports or real account data."""
import errno
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from integrity.safe_fs import SafeRoot, SafetyError


class SafeFilesystemTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='h02-')
        self.addCleanup(tmp.cleanup)
        self.parent = Path(tmp.name).resolve()
        self.root = self.parent / 'root'
        self.root.mkdir(mode=0o700)
        self.outside = self.parent / 'outside'
        self.outside.mkdir()
        (self.outside / 'sentinel').write_bytes(b'untouched')

    def assert_code(self, code, action, *args):
        with self.assertRaises(SafetyError) as ctx:
            action(*args)
        self.assertEqual(ctx.exception.code, code)

    def test_read_nested_regular_file(self):
        (self.root / 'nested').mkdir()
        (self.root / 'nested/file').write_bytes(b'payload')
        with SafeRoot(self.root) as fs:
            self.assertEqual(fs.read('nested/file'), b'payload')

    def test_reject_absolute_traversal_and_ambiguous_paths(self):
        with SafeRoot(self.root) as fs:
            for path in ('', '/', '/tmp/file', '..', '../outside/sentinel',
                         'a/../b', './file', 'a//b', 'a/', 'a\\b', 'a\x00b'):
                with self.subTest(path=path):
                    self.assert_code('INVALID_PATH', fs.read, path)
                    self.assert_code('INVALID_PATH', fs.create, path, b'x')
        self.assertEqual((self.outside / 'sentinel').read_bytes(), b'untouched')

    def test_root_symlink_rejected(self):
        link = self.parent / 'alias'; link.symlink_to(self.root)
        self.assert_code('UNSAFE_ROOT', SafeRoot, link)

    def test_root_ancestor_symlink_rejected(self):
        link = self.parent / 'alias'; link.symlink_to(self.parent)
        self.assert_code('UNSAFE_ROOT', SafeRoot, link / 'root')

    def test_root_must_be_private(self):
        self.root.chmod(0o755)
        self.assert_code('UNSAFE_ROOT', SafeRoot, self.root)

    def test_read_rejects_file_symlink(self):
        (self.root / 'link').symlink_to(self.outside / 'sentinel')
        with SafeRoot(self.root) as fs:
            self.assert_code('SYMLINK', fs.read, 'link')

    def test_read_rejects_internal_symlink(self):
        (self.root / 'file').write_bytes(b'internal')
        (self.root / 'link').symlink_to('file')
        with SafeRoot(self.root) as fs:
            self.assert_code('SYMLINK', fs.read, 'link')

    def test_dangling_symlink_rejected_for_read_and_create(self):
        (self.root / 'link').symlink_to('missing')
        with SafeRoot(self.root) as fs:
            self.assert_code('SYMLINK', fs.read, 'link')
            self.assert_code('EXISTS', fs.create, 'link', b'x')
        self.assertTrue((self.root / 'link').is_symlink())
        self.assertFalse((self.root / 'missing').exists())

    def test_directory_symlink_cannot_redirect_reads_or_writes(self):
        (self.root / 'nested').symlink_to(self.outside, target_is_directory=True)
        with SafeRoot(self.root) as fs:
            self.assert_code('SYMLINK', fs.read, 'nested/sentinel')
            self.assert_code('SYMLINK', fs.create, 'nested/new', b'x')
        self.assertEqual(list(self.outside.iterdir()), [self.outside / 'sentinel'])
        self.assertEqual((self.outside / 'sentinel').read_bytes(), b'untouched')

    def test_symlink_swap_before_directory_open_rejected(self):
        (self.root / 'nested').mkdir()
        original = os.open
        swapped = False
        def race(path, flags, *args, **kwargs):
            nonlocal swapped
            if path == 'nested' and flags & os.O_DIRECTORY and not swapped:
                swapped = True
                (self.root / 'nested').rename(self.root / 'old')
                (self.root / 'nested').symlink_to(self.outside)
            return original(path, flags, *args, **kwargs)
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.open', side_effect=race):
            self.assert_code('CHANGED', fs.create, 'nested/new', b'x')
        self.assertTrue(swapped)
        self.assertFalse((self.outside / 'new').exists())
        self.assertFalse((self.root / 'old/new').exists())

    def test_file_symlink_swap_before_open_rejected(self):
        (self.root / 'file').write_bytes(b'original')
        original = os.open
        swapped = False
        def race(path, flags, *args, **kwargs):
            nonlocal swapped
            if path == 'file' and not swapped:
                swapped = True
                (self.root / 'file').rename(self.root / 'old')
                (self.root / 'file').symlink_to(self.outside / 'sentinel')
            return original(path, flags, *args, **kwargs)
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.open', side_effect=race):
            self.assert_code('CHANGED', fs.read, 'file')
        self.assertTrue(swapped)
        self.assertEqual((self.outside / 'sentinel').read_bytes(), b'untouched')

    def test_hardlink_rejected(self):
        os.link(self.outside / 'sentinel', self.root / 'alias')
        with SafeRoot(self.root) as fs:
            self.assert_code('HARDLINK', fs.read, 'alias')
            self.assert_code('EXISTS', fs.create, 'alias', b'x')
        self.assertEqual((self.outside / 'sentinel').read_bytes(), b'untouched')

    def test_fifo_and_directory_are_not_read_as_files(self):
        os.mkfifo(self.root / 'pipe')
        (self.root / 'dir').mkdir()
        with SafeRoot(self.root) as fs:
            self.assert_code('NOT_REGULAR', fs.read, 'pipe')
            self.assert_code('NOT_REGULAR', fs.read, 'dir')

    def test_missing_paths_fail_without_creating_parents(self):
        with SafeRoot(self.root) as fs:
            self.assert_code('NOT_FOUND', fs.read, 'missing')
            self.assert_code('NOT_FOUND', fs.create, 'missing/file', b'x')
        self.assertEqual(list(self.root.iterdir()), [])

    def test_case_alias_refused_even_on_case_sensitive_filesystem(self):
        (self.root / 'Report').write_bytes(b'original')
        with SafeRoot(self.root) as fs:
            self.assert_code('NAME_ALIAS', fs.read, 'report')
            self.assert_code('NAME_ALIAS', fs.create, 'report', b'x')
        self.assertEqual((self.root / 'Report').read_bytes(), b'original')

    def test_unicode_alias_refused(self):
        (self.root / 'caf\u00e9').write_bytes(b'original')
        # APFS may expose a different spelling; use the actual directory entry.
        actual = os.listdir(self.root)[0]
        alternate = 'cafe\u0301' if actual == 'caf\u00e9' else 'caf\u00e9'
        with SafeRoot(self.root) as fs:
            self.assertEqual(fs.read(actual), b'original')
            self.assert_code('NAME_ALIAS', fs.read, alternate)
            self.assert_code('NAME_ALIAS', fs.create, alternate, b'x')

    def test_bounded_read(self):
        (self.root / 'file').write_bytes(b'12345')
        with SafeRoot(self.root) as fs:
            self.assertEqual(fs.read('file', 5), b'12345')
            self.assert_code('SIZE_LIMIT', fs.read, 'file', 4)

    def test_second_writer_refused_and_lock_released(self):
        with SafeRoot(self.root):
            self.assert_code('BUSY', SafeRoot, self.root)
        with SafeRoot(self.root) as fs:
            self.assertEqual(fs.create('new', b'x'), None)

    def test_create_new_private_file(self):
        with SafeRoot(self.root) as fs:
            fs.create('new', b'payload')
            self.assertEqual(fs.read('new'), b'payload')
        self.assertEqual((self.root / 'new').stat().st_mode & 0o777, 0o600)
        self.assertEqual(os.listdir(self.root), ['new'])

    def test_no_overwrite(self):
        (self.root / 'file').write_bytes(b'original')
        with SafeRoot(self.root) as fs:
            self.assert_code('EXISTS', fs.create, 'file', b'replacement')
        self.assertEqual((self.root / 'file').read_bytes(), b'original')

    def test_publication_race_never_overwrites_existing_file(self):
        link = os.link
        def race(src, dst, *args, **kwargs):
            (self.root / 'file').write_bytes(b'racing writer')
            return link(src, dst, *args, **kwargs)
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.link', side_effect=race):
            self.assert_code('EXISTS', fs.create, 'file', b'candidate')
        self.assertEqual((self.root / 'file').read_bytes(), b'racing writer')
        self.assertEqual(os.listdir(self.root), ['file'])

    def test_fsync_failure_before_publication_preserves_destination(self):
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.fsync', side_effect=OSError(errno.ENOSPC, 'synthetic')):
            self.assert_code('IO_ERROR', fs.create, 'file', b'candidate')
        self.assertEqual(os.listdir(self.root), [])

    def test_directory_fsync_failure_is_not_reported_as_rollback(self):
        real = os.fsync
        def fail_directory(fd):
            import stat
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                raise OSError(errno.EIO, 'synthetic directory sync error')
            return real(fd)
        with SafeRoot(self.root) as fs, patch('integrity.safe_fs.os.fsync', side_effect=fail_directory):
            self.assert_code('PUBLICATION_UNCERTAIN', fs.create, 'file', b'candidate')
        self.assertEqual((self.root / 'file').read_bytes(), b'candidate')
        self.assertEqual(os.listdir(self.root), ['file'])

    def test_closed_root_refuses_operations(self):
        with SafeRoot(self.root) as fs:
            pass
        self.assert_code('CLOSED', fs.create, 'file', b'x')
        self.assertFalse((self.root / 'file').exists())

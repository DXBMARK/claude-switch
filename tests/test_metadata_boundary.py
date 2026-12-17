"""H02-C: native metadata characterization, synthetic fixtures only."""
import os
import pathlib
import tempfile
import subprocess
import sys
import unittest

from integrity.safe_fs import SafeRoot


class MetadataBoundaryTests(unittest.TestCase):
    def test_inventory_does_not_certify_extended_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp).resolve()
            source = root / "source"
            source.write_bytes(b"synthetic")
            source.chmod(0o640)
            with SafeRoot(root) as safe:
                entry, = safe.inventory()
                self.assertEqual(entry.extended_metadata, "UNVERIFIED")
                self.assertEqual(entry.mode, 0o640)
                self.assertEqual(safe.read("source"), b"synthetic")
                safe.create("copy", b"synthetic")
            self.assertEqual(source.stat().st_mode & 0o777, 0o640)
            self.assertEqual((root / "copy").stat().st_mode & 0o777, 0o600)

    @unittest.skipUnless(sys.platform == "darwin" or hasattr(os, "setxattr"),
                         "Native xattr API unavailable")
    def test_source_xattr_remains_intact_and_copy_is_not_certified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp).resolve()
            source = root / "source"
            source.write_bytes(b"synthetic")
            if sys.platform == "darwin":
                # Native macOS tool, fixed arguments, private synthetic paths only.
                attr = "com.dxbmark.cs_fixture"
                subprocess.run(["/usr/bin/xattr", "-w", attr, "metadata", str(source)], check=True)
                with SafeRoot(root) as safe:
                    safe.create("copy", safe.read("source"))
                    entries = {e.path: e for e in safe.inventory()}
                    self.assertEqual(entries["source"].extended_metadata, "UNVERIFIED")
                    self.assertEqual(entries["copy"].extended_metadata, "UNVERIFIED")
                self.assertEqual(subprocess.check_output(["/usr/bin/xattr", "-p", attr, str(source)]).rstrip(b"\n"), b"metadata")
                self.assertNotIn(attr.encode(), subprocess.check_output(["/usr/bin/xattr", str(root / "copy")]).splitlines())
                return
            with source.open("rb") as stream:
                os.setxattr(stream.fileno(), "user.cs_fixture", b"metadata")
                with SafeRoot(root) as safe:
                    safe.create("copy", safe.read("source"))
                    entries = {e.path: e for e in safe.inventory()}
                    self.assertEqual(entries["source"].extended_metadata, "UNVERIFIED")
                    self.assertEqual(entries["copy"].extended_metadata, "UNVERIFIED")
                self.assertEqual(os.getxattr(stream.fileno(), "user.cs_fixture"), b"metadata")
            with (root / "copy").open("rb") as stream:
                self.assertNotIn("user.cs_fixture", os.listxattr(stream.fileno()))

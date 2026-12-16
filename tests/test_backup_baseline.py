"""Characterization of the pinned upstream backup and JSON writer.
PASS means observed baseline behavior, not repaired safety. No application import,
login, account switching, real home access, subprocess, or network use.
"""
import ast
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch


class BackupBaselineTests(unittest.TestCase):
    def setUp(self):
        source = (Path(__file__).resolve().parents[1] / 'claude-switch').read_text(encoding='utf-8')
        expected = {
            'make_backup': '28541692118876a0b906cc6c44d3b503b279208e86f0ba5911b08856487ff7cf',
            'write_json': '2f1f1439d6821e90a06dc62fccd4a7a2c9f9bfb43408a354f80afd7a4dd255e2',
        }
        nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in expected]
        self.assertEqual({n.name: hashlib.sha256(ast.get_source_segment(source,n).encode()).hexdigest() for n in nodes}, expected)
        temp = tempfile.TemporaryDirectory(prefix='cs-backup-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.app = self.root / 'synthetic-app'; self.app.mkdir()
        self.home = self.root / 'synthetic-store'; self.home.mkdir()
        self.family = self.app / 'claude-code-sessions'; self.family.mkdir()
        self.scope = dict(HOME=self.home, APP_DIR=self.app, WORKSPACE_DIRS=['claude-code-sessions','local-agent-mode-sessions'], KEEP_BACKUPS=8, datetime=datetime, shutil=shutil, os=os, json=json, Path=Path)
        exec(compile(ast.Module(body=nodes,type_ignores=[]), '<pinned backup helpers>', 'exec'), self.scope)

    def backup(self):
        return self.scope['make_backup']('synthetic')

    def test_basic_session_bytes_are_copied(self):
        data = b'{"id":"fixture"}\n'
        (self.family / 'session.jsonl').write_bytes(data)
        self.assertEqual((self.backup() / self.family.name / 'session.jsonl').read_bytes(),data)
        self.assertEqual((self.family / 'session.jsonl').read_bytes(),data)

    def test_memory_extensions_and_worktree_metadata_omitted(self):
        for name in ('Memory', 'Claude Extensions', 'Extension State'):
            p = self.app / name; p.mkdir(); (p / 'fixture').write_text('synthetic')
        (self.app / 'git-worktrees.json').write_text('{}')
        result = self.backup()
        for name in ('Memory','Claude Extensions','Extension State','git-worktrees.json'):
            self.assertFalse((result / name).exists())
            self.assertTrue((self.app / name).exists())

    def test_excluded_workspace_directories_not_backed_up(self):
        for name in ('skills-plugin','rpm'):
            p = self.family / name; p.mkdir(); (p / 'fixture').write_text('synthetic')
        result = self.backup() / self.family.name
        for name in ('skills-plugin','rpm'):
            self.assertFalse((result / name).exists())

    def test_symlink_target_outside_backup_is_not_archived(self):
        target = self.root / 'fixture-target'; target.write_text('synthetic')
        (self.family / 'fixture-link').symlink_to(target)
        copied = self.backup() / self.family.name / 'fixture-link'
        self.assertTrue(copied.is_symlink())
        target.unlink()
        self.assertFalse(copied.exists())

    def test_backup_has_no_generated_integrity_manifest(self):
        (self.family / 'fixture.txt').write_text('synthetic')
        result = self.backup()
        self.assertEqual(sorted(p.name for p in result.iterdir()), [self.family.name])

    def test_copy_failure_leaves_partial_backup_directory(self):
        (self.app / 'claude_desktop_config.json').write_text('{}')
        with patch.object(shutil,'copytree',side_effect=OSError('synthetic I/O failure')):
            with self.assertRaises(OSError): self.backup()
        backups = list((self.home / 'backups').iterdir())
        self.assertEqual(len(backups),1)
        self.assertTrue((backups[0] / 'claude_desktop_config.json').is_file())
        self.assertFalse((backups[0] / self.family.name).exists())

    def test_retention_does_not_validate_older_backup_before_pruning(self):
        parent = self.home / 'backups'; parent.mkdir()
        for i in range(8):
            (parent / f'20000101-{i:02d}').mkdir()
        oldest = parent / '20000101-00'
        (oldest / 'only-good-copy').write_text('synthetic')
        self.backup()
        self.assertFalse(oldest.exists())
        self.assertEqual(len(list(parent.iterdir())),8)

    def test_writer_interruption_preserves_destination_but_leaves_temp(self):
        path = self.app / 'fixture.json'; path.write_text('{"x":1}')
        with patch.object(os,'replace',side_effect=OSError('synthetic interrupted replace')):
            with self.assertRaises(OSError): self.scope['write_json'](path,{'x':2})
        self.assertEqual(json.loads(path.read_text()),{'x':1})
        self.assertTrue(path.with_name(path.name+'.claude-switch.tmp').exists())

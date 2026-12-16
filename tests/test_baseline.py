"""Reproduce known baseline defects; passing means the defect WAS reproduced.
Only selected function definitions are loaded; never import or execute the CLI.
All file operations are restricted to disposable synthetic fixtures by test design.
Remove/replace these characterization tests when integrating real fixes.
"""
import ast
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


class BaselineTests(unittest.TestCase):
    def setUp(self):
        source = (Path(__file__).resolve().parents[1] / 'claude-switch').read_text(encoding='utf-8')
        tree = ast.parse(source)
        names = {'read_json', 'write_json', 'merge_json_lists', 'merge_move'}
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
        self.assertEqual({n.name for n in nodes}, names)
        # Fail before executing definitions if the pinned baseline changes.
        expected = {
            'read_json': 'd7dfb4cc3c13564542befe8f7932d46d90920a818d3bb3f0d5487147a75f6626',
            'write_json': '2f1f1439d6821e90a06dc62fccd4a7a2c9f9bfb43408a354f80afd7a4dd255e2',
            'merge_json_lists': 'adf821da87f108eaca2d28db91bac5a54464b647f87f5497211e03cc294fd3d4',
            'merge_move': '78c0f56a6ee8ae36ffef119e68b275fe12143a2eaeffa08c8095e5e76da49640',
        }
        self.assertEqual({n.name: hashlib.sha256(ast.get_source_segment(source, n).encode()).hexdigest() for n in nodes}, expected)
        self.scope = dict(Path=Path, json=json, os=os, MERGEABLE_JSON={'tasks.json', 'scheduled-tasks.json'}, ARCHIVED_HINT='archived-sessions.idx')
        exec(compile(ast.Module(body=nodes, type_ignores=[]), '<baseline helpers>', 'exec'), self.scope)
        temporary = tempfile.TemporaryDirectory(prefix='cs-baseline-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.src, self.dst, self.conflicts = [self.root / n for n in ('src', 'dst', 'conflicts')]
        self.src.mkdir(); self.dst.mkdir()

    def move(self):
        self.scope['merge_move'](self.src, self.dst, self.conflicts)

    def test_conflicting_record_is_silently_discarded(self):
        a, b = self.src / 'tasks.json', self.dst / 'tasks.json'
        a.write_text('{"items":[{"id":"a","value":1}]}')
        b.write_text('{"items":[{"id":"a","value":2}]}')
        self.move()
        self.assertEqual(json.loads(b.read_text())['items'], [{'id':'a','value':1}])
        self.assertFalse(a.exists())
        self.assertFalse(self.conflicts.exists())

    def test_malformed_source_becomes_active_destination(self):
        (self.src / 'tasks.json').write_text('{bad')
        b = self.dst / 'tasks.json'; b.write_text('{}')
        self.move()
        self.assertEqual(b.read_text(), '{bad')
        self.assertEqual((self.conflicts / 'tasks.json').read_text(), '{}')

    def test_interruption_leaves_destination_missing(self):
        a, b = self.src / 'sample.txt', self.dst / 'sample.txt'
        a.write_text('new'); b.write_text('old')
        rename = os.rename
        def fail_second(source, dest):
            if source == a: raise OSError('synthetic interrupted rename')
            return rename(source, dest)
        with patch.object(os, 'rename', side_effect=fail_second):
            with self.assertRaises(OSError): self.move()
        self.assertFalse(b.exists())
        self.assertEqual(a.read_text(), 'new')
        self.assertEqual((self.conflicts / 'sample.txt').read_text(), 'old')

    def test_directory_symlink_allows_write_outside_destination(self):
        outside = self.root / 'outside'; outside.mkdir()
        (outside / 'sentinel').write_text('unchanged')
        (self.dst / 'nested').symlink_to(outside, target_is_directory=True)
        (self.src / 'nested').mkdir()
        (self.src / 'nested' / 'new.txt').write_text('synthetic')
        self.move()
        self.assertEqual((outside / 'new.txt').read_text(), 'synthetic')
        self.assertEqual((outside / 'sentinel').read_text(), 'unchanged')

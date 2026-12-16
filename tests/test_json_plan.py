"""Synthetic schema only; this does not exercise account switching."""
import json
import unittest
from integrity.json_plan import plan_merge


def doc(*records):
    return json.dumps({'records': list(records)}).encode()


class JsonPlanTests(unittest.TestCase):
    def test_disjoint_records_preserved_in_destination_order(self):
        result = plan_merge(doc({'id':'b','extra':{'x':1}}), doc({'id':'a'}))
        self.assertEqual(result.status, 'MERGEABLE')
        self.assertEqual(json.loads(result.output), {'records':[{'id':'a'},{'id':'b','extra':{'x':1}}]})

    def test_identical_record_is_deduplicated(self):
        value = doc({'id':'a','x':1})
        result = plan_merge(value, value)
        self.assertEqual(result.status, 'UNCHANGED')
        self.assertEqual(result.output, value)

    def test_conflict_never_returns_replacement(self):
        result = plan_merge(doc({'id':'a','x':1}), doc({'id':'a','x':2}))
        self.assertEqual((result.status, result.side, result.output), ('RECORD_CONFLICT', 'both', None))

    def test_numeric_and_boolean_values_not_equivalent(self):
        result = plan_merge(doc({'id':'a','x':True}), doc({'id':'a','x':1}))
        self.assertEqual(result.status, 'RECORD_CONFLICT')

    def test_invalid_destination_reports_side(self):
        result = plan_merge(doc(), b'{')
        self.assertEqual((result.status, result.side, result.output), ('INVALID_JSON', 'destination', None))

    def test_invalid_utf8(self):
        self.assertEqual(plan_merge(b'\xff', doc()).status, 'INVALID_JSON')

    def test_duplicate_nested_keys(self):
        self.assertEqual(plan_merge(b'{"records":[{"id":"a","x":1,"x":2}]}', doc()).status, 'DUPLICATE_KEY')

    def test_nonfinite_numbers(self):
        for literal in (b'NaN', b'Infinity', b'1e400'):
            with self.subTest(literal=literal):
                self.assertEqual(plan_merge(b'{"records":[{"id":"a","x":'+literal+b'}]}', doc()).status, 'INVALID_NUMBER')

    def test_unsupported_schema(self):
        self.assertEqual(plan_merge(b'{"records":[],"unknown":1}', doc()).status, 'UNSUPPORTED_SCHEMA')

    def test_missing_or_invalid_identifier(self):
        for value in ({}, {'id':None}, {'id':[]}, {'id':''}, {'id':1}):
            with self.subTest(value=value):
                self.assertEqual(plan_merge(doc(value), doc()).status, 'INVALID_ID')

    def test_duplicate_ids_within_one_document(self):
        value = doc({'id':'a'}, {'id':'a'})
        self.assertEqual(plan_merge(value, doc()).status, 'DUPLICATE_ID')

    def test_size_limit(self):
        self.assertEqual(plan_merge(b' '*1048577, doc()).status, 'SIZE_LIMIT')

    def test_malformed_source_reports_side(self):
        result = plan_merge(b'[]', doc())
        self.assertEqual((result.status, result.side, result.output), ('UNSUPPORTED_SCHEMA','source',None))

    def test_precise_numeric_conflict(self):
        a = b'{"records":[{"id":"a","x":1.0000000000000001}]}'
        b = b'{"records":[{"id":"a","x":1.0000000000000002}]}'
        self.assertEqual(plan_merge(a,b).status, 'RECORD_CONFLICT')

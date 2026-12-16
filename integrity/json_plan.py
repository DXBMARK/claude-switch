"""Offline merge planner for a synthetic, explicitly bounded record schema.
No file operations, account state, credentials, or Claude schema assumptions.
Not wired into the application. A blocked result never carries replacement bytes.
"""
from dataclasses import dataclass
from decimal import Decimal
import json
import math

LIMIT = 1024 * 1024


@dataclass(frozen=True)
class Result:
    status: str
    side: str
    output: bytes | None = None


class Invalid(ValueError):
    pass


def _pairs(items):
    obj = {}
    for key, value in items:
        if key in obj:
            raise Invalid('DUPLICATE_KEY')
        obj[key] = value
    return obj


def _float(text):
    value = Decimal(text)
    # Keep numeric tokens exact. Reject magnitudes not representable as finite doubles.
    if not math.isfinite(float(value)):
        raise Invalid('INVALID_NUMBER')
    return value


def _constant(_):
    raise Invalid('INVALID_NUMBER')


def _encode(value):
    # A lossless encoding for JSON values, including arbitrary decimal precision.
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, list):
        return '[' + ','.join(_encode(x) for x in value) + ']'
    if isinstance(value, dict):
        return '{' + ','.join(json.dumps(k, ensure_ascii=True)+':'+_encode(v) for k,v in sorted(value.items())) + '}'
    return json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(',', ':'))


def _records(raw):
    if len(raw) > LIMIT:
        raise Invalid('SIZE_LIMIT')
    try:
        obj = json.loads(raw.decode('utf-8'), object_pairs_hook=_pairs,
                         parse_float=_float, parse_constant=_constant)
    except Invalid:
        raise
    except (ValueError, UnicodeError, RecursionError, ArithmeticError) as exc:
        raise Invalid('INVALID_JSON') from exc
    if not isinstance(obj, dict) or set(obj) != {'records'} or not isinstance(obj['records'], list):
        raise Invalid('UNSUPPORTED_SCHEMA')
    records = {}
    for item in obj['records']:
        if not isinstance(item, dict) or not isinstance(item.get('id'), str) or not item['id']:
            raise Invalid('INVALID_ID')
        if item['id'] in records:
            raise Invalid('DUPLICATE_ID')
        records[item['id']] = item
    return records


def plan_merge(source: bytes, destination: bytes) -> Result:
    """Return a dry-run decision; the caller retains both original byte strings."""
    for side, raw in (('source', source), ('destination', destination)):
        try:
            records = _records(raw)
        except Invalid as exc:
            return Result(str(exc), side)
        if side == 'source':
            left = records
        else:
            right = records
    try:
        for key in left.keys() & right.keys():
            if _encode(left[key]) != _encode(right[key]):
                return Result('RECORD_CONFLICT', 'both')
        if left.keys() <= right.keys():
            return Result('UNCHANGED', 'none', destination)
        combined = {**right, **{k:v for k,v in left.items() if k not in right}}
        output = _encode({'records': list(combined.values())}).encode('ascii')
        if len(output) > LIMIT:
            return Result('SIZE_LIMIT', 'output')
        return Result('MERGEABLE', 'none', output)
    except (RecursionError, ValueError, ArithmeticError):
        return Result('INVALID_JSON', 'both')

"""Half-open intervals on one authenticated UTC millisecond timeline."""

from collections.abc import Iterable
from datetime import UTC, datetime, timedelta

type Span = tuple[int, int]
type Spans = tuple[Span, ...]


def epoch_ms(stamp: datetime) -> int:
    if stamp.utcoffset() is None:
        raise ValueError("missing UTC offset")
    return (stamp - datetime(1970, 1, 1, tzinfo=UTC)) // timedelta(milliseconds=1)


def union(spans: Iterable[Span]) -> Spans:
    result = []
    for start, end in sorted(spans):
        if type(start) is not int or type(end) is not int or not 0 <= start <= end:
            raise ValueError("invalid UTC millisecond span")
        if start == end:
            continue
        if result and result[-1][1] >= start:
            result[-1] = (result[-1][0], max(result[-1][1], end))
        else:
            result.append((start, end))
    return tuple(result)


def difference(spans: Iterable[Span], exclusions: Iterable[Span]) -> Spans:
    cuts = union(exclusions)
    cursor = 0
    result = []
    for start, end in union(spans):
        while cursor < len(cuts) and cuts[cursor][0] < end:
            left, right = cuts[cursor]
            if left > start:
                result.append((start, left))
            start = max(start, right)
            if start >= end:
                break
            cursor += 1
        if start < end:
            result.append((start, end))
    return tuple(result)


def duration(spans: Spans) -> int:
    return sum(end - start for start, end in spans)

from decimal import ROUND_HALF_EVEN, Decimal

from aitm_core.metrics.intervals import difference, duration, union


def measure(scope, timing, reason):
    story, cycle, spans, pauses, reconstructed, gaps, eligible = timing
    if (story, cycle) != (scope.story, scope.cycle) or scope.cutoff < scope.start:
        raise ValueError("wrong delivery window")
    clipped = tuple(
        (max(a, scope.start), min(b, scope.cutoff))
        for a, b in union(spans)
        if a < scope.cutoff and b > scope.start
    )
    if not clipped:
        raise ValueError("missing intervals")
    if (
        not gaps
        and union((*clipped, *pauses))
        and difference(((scope.start, scope.cutoff),), (*clipped, *pauses))
    ):
        raise ValueError("unexplained delivery gap")
    partial = reconstructed or bool(gaps) or eligible is not True
    if partial and (not reason or eligible):
        raise ValueError("partial requires approval and training exclusion")
    hours = Decimal(duration(difference(clipped, pauses))) / 3600000
    return float(
        hours.quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)
    ), "Partial" if partial else "Verified"

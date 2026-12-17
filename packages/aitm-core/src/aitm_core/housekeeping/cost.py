from decimal import Decimal


def table(scope, rows, reason):
    seen = set()
    for actor, owner, cached, new, output, rate, cutoff in rows:
        key = (actor, owner)
        if (
            not actor.strip()
            or owner != str(scope.story)
            or key in seen
            or not rate.strip()
            or cutoff != scope.cutoff
        ):
            raise ValueError("actor, scope, price or cutoff")
        seen.add(key)
        for count in (cached, new, output):
            if count is None and reason:
                continue
            if type(count) is not int or count < 0:
                raise ValueError("token count or approved unknown")
    if not seen:
        raise ValueError("missing Agent Cost receipts")
    return tuple(sorted(rows))


def amount(scope, series, charges, reason):
    basis, currency, precision = series
    if (
        basis not in ("reported", "estimated", "billed")
        or not currency
        or type(precision) is not int
        or not 0 <= precision <= 18
    ):
        raise ValueError("invalid cost series")
    seen = set()
    ticks = 0
    for receipt, owner, kind, unit, cutoff, total, shares in charges:
        if (
            not receipt
            or receipt in seen
            or (kind, unit, cutoff) != (basis, currency, scope.cutoff)
        ):
            raise ValueError("receipt identity, series, currency or cutoff")
        seen.add(receipt)
        assigned = dict(shares)
        if (
            owner not in assigned
            or scope.story not in assigned
            or len(assigned) != len(shares)
            or any(type(x) is not int or x < 0 for x in (*assigned.values(), total))
            or sum(assigned.values()) != total
        ):
            raise ValueError("non-conserving allocation")
        ticks += assigned[scope.story]
    if not seen:
        if reason:
            return None
        raise ValueError("missing cost evidence")
    return float(Decimal(ticks).scaleb(-precision))

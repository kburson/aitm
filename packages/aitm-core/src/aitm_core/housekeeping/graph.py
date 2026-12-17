def blockers(rows):
    results = {}
    for story, declared, remaining, external in rows:
        if story in results or not set(remaining) <= set(declared):
            raise ValueError("inconsistent dependency declarations")
        results[story] = tuple(sorted(set(remaining) | set(external)))
    return results


def children(scope, required, proofs, observed):
    current = {row[0]: row[1:] for row in observed}
    records = {row[0]: row[1:] for row in proofs}
    if (
        len(current) != len(observed)
        or len(records) != len(proofs)
        or (scope.kind == "epic" and not required)
    ):
        raise ValueError("ambiguous or missing child scope")
    verified = set()

    def visit(story, path):
        if story in path or story not in records or story not in current:
            raise ValueError(f"child {path}/{story} missing or cyclic")
        cycle, policy, checks, nested = records[story]
        pin = (story, cycle, policy)
        if pin in verified:
            return
        actual, profile, terminal, confirmed = current[story]
        if (actual, profile) != (cycle, policy) or terminal is not True:
            raise ValueError(f"child {path}/{story} stale terminal proof")
        for check in checks:
            if check not in confirmed:
                raise ValueError(f"child {path}/{story} failed {check}")
        for child in nested:
            visit(child, (*path, story))
        verified.add(pin)

    for child in required:
        visit(child, (scope.story,))

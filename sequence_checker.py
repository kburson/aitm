# Accept positive integer sequence numbers; reject booleans, zero, and missing.
def accepts(event):
    return isinstance(event, dict) and type(event.get("sequence")) is int and event["sequence"] > 0

assert accepts({"sequence": 1})
assert all(not accepts(event) for event in ({}, {"sequence": True}, {"sequence": 0}, {"sequence": -1}))

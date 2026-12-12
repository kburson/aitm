# Accept a nonempty string event ID; reject missing, blank, and non-string IDs.
def accepts(event):
    return isinstance(event, dict) and isinstance(event.get("id"), str) and bool(event["id"].strip())

assert accepts({"id": "native:source"})
assert all(not accepts(event) for event in ({}, {"id": ""}, {"id": "  "}, {"id": 1}))

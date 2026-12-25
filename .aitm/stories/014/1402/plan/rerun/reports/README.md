# Two disconnected dry-run reports

These expanded JSON files retain the public inventory, transformations and deviations for the two input commits. Each distinct CLI result is represented once. The private lab retains raw output. Recover its exact bytes in Python 3.13 from either expanded report with the following procedure. Compare SHA256 against the named tip in each stage log.

```python
import json
import hashlib
from pathlib import Path

for path in Path('.').glob('*.json'):
    value = json.loads(path.read_bytes())
    value['evidence'][0] = json.dumps(value['evidence'][0], ensure_ascii=False, indent=2)
    raw = json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode() + b'\n'
    print(path.stem, hashlib.sha256(raw).hexdigest())
```

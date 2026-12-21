import { execFileSync } from 'node:child_process';
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';

const cwd = resolve(import.meta.dirname, '../../../../..');
const folder = resolve(cwd, 'tools/story_dashboard/tests/fixtures/dependency-maps');
const exportsByName = JSON.parse(
  execFileSync(
    process.env.VIEWER_PYTHON || 'uv',
    [
      ...(process.env.VIEWER_PYTHON ? [] : ['run', '--locked', '--package', 'aitm-core', 'python']),
      '-B',
      '-c',
      `
import sys
sys.path.append("packages/aitm-viewer/src")
from tools.qualification.dependency_export import *
out={}
for path in CASES.glob("*.json"):
    case=json.loads(STATE_FILESYSTEM.read(path))
    qualify(case)
    try:
        snapshot=admit(case)
        out[path.stem]=dict(epic=case["epic_id"],snapshot=json.loads(snapshot.wire()),pin=snapshot.pin.model_dump(),key=snapshot.profile_key)
    except api.Unavailable:
        out[path.stem]=None
print(json.dumps(out))
`,
    ],
    { cwd, encoding: 'utf8' },
  ),
);
export const cases = readdirSync(folder)
  .filter((f) => f.endsWith('.json'))
  .map((f) => {
    const name = f.slice(0, -5);
    return {
      name,
      ...JSON.parse(readFileSync(resolve(folder, f), 'utf8')),
      packet: exportsByName[name],
    };
  });
export const fixture = (name = 'diamond') => structuredClone(exportsByName[name]);

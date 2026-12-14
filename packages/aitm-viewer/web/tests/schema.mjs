import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

test('matches the supported Core relationship and nullable ID schema', () => {
 const output = readFileSync('src/core.generated.ts','utf8');
 assert.match(output,/story_id\?: number \| null;/);
 assert.match(output,/relationships\?: Relationships \| null;/);
 assert.match(output,/kind: "story" \| "idea" \| "draft";/);
});

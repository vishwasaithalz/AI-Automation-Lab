import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const cli = fileURLToPath(new URL('../src/cli.js', import.meta.url));
test('CLI validates file inputs before provider execution', () => {
  const dir = mkdtempSync(join(tmpdir(), 'automation-cli-'));
  try {
    const run = path => spawnSync(process.execPath, [cli, path], { encoding: 'utf8', timeout: 10000 });
    const file = join(dir, 'input.json');
    writeFileSync(file, JSON.stringify({ prompt: 'Test workflow' }));
    assert.equal(run(file).status, 0);
    writeFileSync(file, Buffer.alloc(128 * 1024 + 1, 32));
    const large = run(file);
    assert.equal(large.status, 2);
    assert.match(large.stderr, /128 KiB/);
    writeFileSync(file, Buffer.from([0xff, 0xfe]));
    assert.equal(run(file).status, 2);
    const directory = run(dir);
    assert.equal(directory.status, 2);
    assert.match(directory.stderr, /regular file/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

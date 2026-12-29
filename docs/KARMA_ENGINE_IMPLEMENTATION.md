# KARMA Engine: what it actually does

KARMA Engine is a local planning prototype for six kinds of work: website/SEO, security/CI, video/music preparation, research/career, isolated memory evaluation, and publication preparation. It reads a JSON plan whose jobs specify an ID, an engine, an action and optional inputs. The engine validates those jobs against an allowlist and returns structured review checklists. It does not run those planned actions.

The implementation lives in `src/karma-engine.mjs`. `validate()` rejects malformed plans, duplicate IDs, unknown actions and more than 30 jobs. `run()` only accepts the mock policy, redacts sensitive-looking input fields and labels every result with `executed: false` and `network_used: false`. Publication and memory jobs receive an approval-required status. A successful result means the plan was prepared, not that a security audit, video or publication has happened. Redaction is a convenience, so never supply real credentials.

Use this prototype to make a workflow explicit before connecting real adapters. The repository also contains separate read-only audit adapters and opt-in text providers; those are not automatically invoked by KARMA Engine. The CLI can write JSON and Markdown to new files and refuses to overwrite existing output. It installs no scheduler and activates no external integrations. Keeping the KARMA name is useful once these boundaries are clear.

## Run a real example

```sh
node src/karma-engine.mjs examples/karma-engine-plan.json
node src/karma-engine.mjs examples/karma-engine-plan.json review.json review.md
node --test tests/karma-engine.test.mjs
```

The response includes `ok`, `mode`, `summary.jobs`, `summary.executed` and per-job `results`. In the supported mode, `summary.executed` and `summary.external_actions` are zero. Invalid plans return `ok: false`, errors and a failing CLI exit status.

## Quality checks

`npm test` checks JavaScript workflows, adapters and browser-module logic. `npm run lint` covers source modules, top-level Node tests and the project web modules. The separate Quora application retains its own Next.js configuration and dependency lifecycle. `make test` checks the Python tests; `make lint` checks medium/high Bandit findings in the Python automation source. Install `bandit==1.9.4` for that target.

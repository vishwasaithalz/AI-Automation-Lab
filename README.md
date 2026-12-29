# AI Automation Lab

**One repository, many practical experiments.** Explore local AI workflows, read-only operations reporting, content tools and six engineering workbenches.

[Open the live lab showcase](https://vishwasaithalz.github.io/vishwasaithalz/automation-lab/) · [Explore the workbenches](#-vishwas-aithal-engineering-workbenches) · [Run the CLI](#-quick-start) · [Showcase source](showcase/index.html) · [Content tools](content-distribution/)

The showcase can be opened locally: clone this repository and open `showcase/index.html` in a browser. The Quora research assistant is one optional module in this lab; it is not the whole project. The GitHub About website is a separate repository setting.

<!-- VISHWAS.EXE UNIFIED THEME START -->
<p align="center"><a href="https://github.com/vishwasaithalz/AI-Automation-Lab"><img src="https://raw.githubusercontent.com/vishwasaithalz/vishwasaithalz/main/assets/brand/vishwas-exe-automation-lab.svg" width="100%" alt="VISHWAS.EXE uniform retro GitHub interface for AI Automation Lab, created by Vishwas Aithal" /></a></p>
<p align="center"><strong>VISHWAS.EXE / AI Automation Lab</strong><br/>Reproducible automation workflow experiments<br/><sub>Designed and built by <strong>Vishwas Aithal</strong> · Same computer universe, its own personality</sub></p>
<p align="center">
  <a href="https://vishwasaithalz.github.io/vishwasaithalz/"><strong>💾 BOOT MANAGER</strong></a> &nbsp;·&nbsp;
  <a href="https://vishwasaithalz.github.io/vishwasaithalz/overload/"><strong>🖥️ OVERLOAD OS</strong></a> &nbsp;·&nbsp;
  <a href="https://vishwasaithalz.github.io/vishwasaithalz/arcade/"><strong>🎮 ARCADE</strong></a> &nbsp;·&nbsp;
  <a href="https://github.com/vishwasaithalz?tab=repositories"><strong>📁 ALL PROJECTS</strong></a> &nbsp;·&nbsp;
  <a href="https://vishwasaithal.ai.studio/"><strong>🌐 PORTFOLIO</strong></a>
</p>
<!-- VISHWAS.EXE UNIFIED THEME END -->

<details>
<summary><strong>🎞 Open legacy project visuals and original navigation</strong></summary>

<p align="center"><a href="https://github.com/vishwasaithalz/AI-Automation-Lab"><img src="https://raw.githubusercontent.com/vishwasaithalz/vishwasaithalz/main/assets/tiles/automation-lab.svg" width="68%" alt="Open 🤖 AI Automation Lab project" /></a></p>
<p align="center"><strong>🤖 AI Automation Lab</strong> · Provider-neutral workflow experiments</p>
<p align="center">
<a href="https://github.com/vishwasaithalz/AI-Automation-Lab"><img src="https://raw.githubusercontent.com/vishwasaithalz/vishwasaithalz/main/assets/nav/code.svg" width="46%" alt="Explore automation source" /></a>
<a href="https://vishwasaithalz.github.io/vishwasaithalz/arcade/#terminal"><img src="https://raw.githubusercontent.com/vishwasaithalz/vishwasaithalz/main/assets/nav/terminal.svg" width="46%" alt="Explore the browser terminal" /></a>
</p>

<details><summary>🎨 Open original full-size project artwork</summary>
<p align="center"><img src="assets/automation-hero.svg" alt="AI Automation Lab custom project artwork" width="90%" /></p>
</details>

</details>

<p align="center">
  <a href="https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/tests.yml"><img src="https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/tests.yml/badge.svg" alt="AI Automation Lab tests" /></a>
  <img src="https://img.shields.io/badge/Node.js-20%2B-339933?style=flat-square&logo=nodedotjs&logoColor=white" alt="Node.js 20+" />
  <img src="https://img.shields.io/badge/Dependencies-None-1f2937?style=flat-square" alt="No runtime dependencies" />
  <img src="https://img.shields.io/badge/Demo-Offline%20mock-7c3aed?style=flat-square" alt="Offline mock demo" />
</p>

<p align="center"><strong>Small, testable automation workflows with explicit data and provider boundaries.</strong></p>

<p align="center"><a href="#-architecture">Architecture</a> · <a href="#-quick-start">Quick start</a> · <a href="#-privacy--secrets">Privacy</a> · <a href="#-roadmap">Roadmap</a></p>

## Automation workbench / START HERE

This is a multi-module automation repository, not just a Quora drafting app. Start with an actual engineering task below.

| Module | What runs today | Entry point |
|---|---|---|
| AI workflow core | Offline mock by default; explicit local OpenAI-compatible model adapter | [Local inference](#local-model-inference) |
| Website and CI reporting | Real read-only public HTTPS and GitHub checks; no writes | `npm run ops:report` |
| Content distribution | Generates five distinct review-ready technical drafts from one source-grounded story | [Draft engine](content-distribution/) |
| Media factory | Python/FFmpeg procedural video rendering; optional GPU experiments | [Reels](social/reels/) · [Video lab](video-lab/) |
| Security and web engineering | Six independent browser and CLI workbenches | [Project index](projects/) |
| Research studio | Optional Quora research and drafting, manual publication | [Research source](quora-assistant/) |

[Read-only adapter details](docs/KARMA_READ_ONLY_ADAPTERS.md) · [GitHub Actions](https://github.com/vishwasaithalz/AI-Automation-Lab/actions)

### Local model inference

Requires a running, compatible local inference server and an installed model. No hosted fallback, paid API, API token or external endpoint is configured by this CLI.

```powershell
$env:LOCAL_AI_BASE_URL = "http://127.0.0.1:11434/v1"
$env:LOCAL_AI_MODEL = "<your-installed-model>"
npm run run -- examples/input.json --provider local
```

Use your actual model name and loopback port. The adapter rejects remote URLs, sets a 120-second timeout and requests at most 512 output tokens. Its tests use synthetic loopback HTTP responses; they do not prove any particular model has been installed or run. Review local server data handling before supplying sensitive content.

### Read-only operations report

```powershell
npm run ops:report
```

Queries the two configured public websites and three flagship public GitHub repositories. Returns structured JSON covering basic SEO metadata, sitemap/robots responses and recent CI runs. It does not publish, deploy, scan private hosts or change accounts. Network failures and rate limits are possible; use mock mode for offline testing.

## Real automation CLI demonstration

![Actual local AI Automation Lab CLI output from the mock workflow](assets/demos/automation-real-demo.gif)

This GIF shows **real Node.js CLI output** produced by the repository's deterministic mock provider, using synthetic examples. It demonstrates input handling, workflow execution, structured reporting and provider disclosure. It does **not** depict external model inference or a hosted AI system.

Reproduce the output locally:

```bash
npm test
npm run demo
node src/cli.js examples/input.json
python -m pip install Pillow==11.3.0
python scripts/record-workflow-demo.py
```

[View the successful CI recording run](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/runs/47486315550). The run captures actual commands before publishing the GIF.

## 🚀 Vishwas Aithal engineering workbenches

**Six interactive engineering workbenches** with separate demo destinations, GitHub source and automated checks. Each app is a small, measurable demonstration and **does not claim production security certification or enterprise-scale performance**.

| Lab | Try the live app | Review the implementation |
|:--|:--|:--|
| **SentinelPulse** | [Inspect an L7 request](https://karma-sentinelpulse.vercel.app/) | [Python checks, browser workbench, tests](projects/SentinelPulse/) |
| **SERPMatrix** | [Audit SEO metadata](https://karma-serpmatrix.vercel.app/) | [HTML analyzer, sitemap tool, tests](projects/SERPMatrix/) |
| **CloudHardener** | [Analyze Kubernetes JSON](https://karma-cloudhardener.vercel.app/) | [Read-only policy checker and tests](projects/CloudHardener/) |
| **ApexVitals** | [Inspect asset performance](https://karma-apexvitals.vercel.app/) | [Glyph and compression tools](projects/ApexVitals/) |
| **ZeroAuth** | [Try real browser WebAuthn](https://karma-zeroauth.vercel.app/) | [Authenticator code, cryptographic tests](projects/ZeroAuth/) |
| **Spectra UI** | [Explore accessible components](https://karma-spectra-ui.vercel.app/) | [Contrast algorithm, UI and tests](projects/SpectraUI/) |

[All six labs](projects/) · [Chromium desktop/mobile and WebAuthn tests](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/karma-browser-e2e.yml) · [Daily live checks](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/karma-live-endpoints.yml) · [Repository test suite](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/tests.yml)

These are distinct applications inside one GitHub repository, **not** six separate repositories. Secure auth, high-throughput filtering, real cluster auditing and unverified numeric benchmarks remain future work.
**Portfolio reference:** [vishwasaithal.ai.studio](https://vishwasaithal.ai.studio/) is the intended visual/product reference. Its live design must be inspected before claiming a pixel-accurate match. Real Chromium screenshots of the six apps are available in [E2E workflow artifacts](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/karma-browser-e2e.yml).

**Standalone repository route without TinyFish:** [Reviewed, dry-run-first GitHub CLI publisher](scripts/publish-standalone-repos.ps1). It requires the owner to authenticate with GitHub CLI on their own computer. Nothing automatically creates new repos or changes production Vercel Git connections.


## 🧠 What this is

AI-Automation-Lab is a provider-neutral Node.js workspace for experimenting with workflow design before connecting an external AI service. The default implementation uses a deterministic mock provider, so the demo runs without API keys or network calls. An explicit local provider supports a compatible running local model server.

### Current capabilities

- Provider adapter interface that separates workflow logic from vendor-specific code.
- Deterministic local mock mode and an opt-in loopback-only AI provider.
- Input validation and predictable error handling.
- Local JSON input and structured output.
- Automated tests using Node.js built-ins.

## ⚡ Quick start

**Requirements:** Node.js 20 or newer and npm.

```powershell
git clone https://github.com/vishwasaithalz/AI-Automation-Lab.git
cd AI-Automation-Lab
npm test
npm run demo
```

Run the example workflow:

```powershell
npm run run -- examples/input.json
```

Export a workflow result to a new JSON file:

```powershell
npm run run -- examples/input.json --output reports\workflow.json
```

The export uses exclusive file creation and will not overwrite an existing report.

## 🧩 Architecture

```text
JSON input
   |
   v
Validation
   |
   v
Workflow runner
   |
   +---- Provider adapter
   |        |
   |        +---- Mock provider (default)
   |        +---- Local chat provider (explicit opt-in)
   |
   v
Structured result
```

The adapter boundary is intentional: workflow code should not need to know which model vendor is used.

## 🔐 Privacy & secrets

- Mock mode is the default and makes no external network calls.
- Never commit API keys, tokens, private prompts, or personal data.
- Store credentials in local environment variables or a secrets manager.
- Review a provider's retention, training, and data-processing terms before sending it information.
- Use synthetic inputs for public examples and tests.

The CLI offers optional local inference only; a compatible server and model must be configured by the operator. No real model execution is claimed by the recorded mock demo or synthetic tests.

## 🧪 Development

```powershell
npm test
npm run demo
```

## 🗺️ Roadmap

- [ ] Add schema-based input and output contracts.
- [ ] Add bounded retries, timeouts, and cancellation.
- [ ] Add structured logs with secret redaction.
- [x] Add one optional local model adapter behind explicit configuration.
- [ ] Add cost and token accounting before enabling live model calls.

## 🤝 Contributing

Keep provider-specific code isolated and include tests for success, failure, timeout, and invalid input paths. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

<p align="center"><sub>Make the workflow reliable before making it clever.</sub></p>


<!-- KARMA VISUAL IDENTITY: START -->
<div align="center">

**WORKFLOWS / SAFETY / AUTOMATION**

<img src="https://img.shields.io/badge/Vishwas_Aithal-SYSTEMS-0f172a?style=for-the-badge" alt="Vishwas Aithal Systems" /> <img src="https://img.shields.io/badge/BUILD-VERIFY-0f766e?style=for-the-badge" alt="Build and verify" />

<sub>Designed for clarity. Built for evidence. No invented status metrics.</sub>

</div>
<!-- KARMA VISUAL IDENTITY: END -->

## What is KARMA Engine?

A six-lane local planning prototype that validates JSON jobs and produces review checklists without executing them. See [implementation, boundaries and examples](docs/KARMA_ENGINE_IMPLEMENTATION.md).

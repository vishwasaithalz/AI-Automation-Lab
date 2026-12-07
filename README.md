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

## NOSTALGIA.EXE | 60 original-photo Reels, three times daily

The **primary** automation reuses [60 real H.264/AAC MP4 Reels](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/runs/47644076672) already rendered from the user's nostalgic photo archive. Six batches of ten passed their FFmpeg checks in the December 6 CI run.

| Plan | India-time delivery | Window |
|---|---|---|
| Original photo-based Reel 1 | 09:03 daily | Dec 8-27, 2026 |
| Original photo-based Reel 2 | 13:33 daily | Dec 8-27, 2026 |
| Original photo-based Reel 3 | 19:33 daily | Dec 8-27, 2026 |

Each of the sixty distinct videos can be queued separately to the exact NOSTALGIA.EXE Instagram Professional account and Facebook Page through Buffer's official API, without separate Meta tokens or a paid scheduler. Videos use stable public GitHub Release media URLs rather than a separate media-hosting account. The previous 14 procedural-video series is retained for manual previews only, to avoid duplicate posting.

**Live connection status (December 7, 2026):** NOSTALGIA.EXE now uses a **Cloudflare Workers** integration, with a signed GitHub OIDC identity and encrypted Cloudflare Worker secrets. The unrelated previous hosting retry is cancelled and its production key invalidated. The Cloudflare Worker source and CI pass offline tests; **Cloudflare account access is not connected to this chat or present in GitHub Actions**, so it has **not been deployed**. Buffer channel verification and posting remain blocked, and **no Reel has been queued or published**. See [Cloudflare deployment instructions](social/buffer/README.md).

[Primary 60-Reel workflow](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/buffer-archive-60.yml) · [Signed Buffer connector](social/buffer/oidc_client.py) · [Original MP4 selection](social/buffer/select_60.py) · [Operational constraints](social/buffer/README.md)

## Project map

| Area | Purpose | Where to start |
| :-- | :-- | :-- |
| **Workflow core** | Deterministic provider-neutral automation examples | Quick start below |
| **Quora Answer Studio** | Private research and drafting interface, with manual publication | [Source and setup](quora-assistant/) |
| **Six engineering workbenches** | Distinct browser prototypes within this one repository | [Project index](projects/) |

The Quora app is a tool in this repository, not a separate GitHub repository. Its live deployment requires Vercel sign-in.

## ✍️ Quora Answer Studio

[Open the private workspace](https://quora-answer-studio.vercel.app/) · [Browse its source and setup guide](quora-assistant/)

A research and drafting tool within this repository. It helps prepare original answers, keeps drafts and the queue in your browser, and exports a JSON backup. Review sources and publish manually through your own Quora account. The deployed workspace requires Vercel sign-in; the source is public and contains no personal drafts or API keys.

## 🚀 Vishwas Aithal engineering workbenches

**Six live interactive prototypes** with independent Vercel projects, GitHub source and automated checks. Each app is a small, measurable demonstration and **does not claim production security certification or enterprise-scale performance**.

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

AI-Automation-Lab is a provider-neutral Node.js workspace for experimenting with workflow design before connecting an external AI service. The initial implementation uses a deterministic mock provider, so the demo runs without API keys or network calls.

### Current capabilities

- Provider adapter interface that separates workflow logic from vendor-specific code.
- Deterministic local mock mode.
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
   |        +---- Mock provider (current default)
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

External provider connectivity is not implemented in this initial version. No live AI inference is claimed.

## 🧪 Development

```powershell
npm test
npm run demo
```

## 🗺️ Roadmap

- [ ] Add schema-based input and output contracts.
- [ ] Add bounded retries, timeouts, and cancellation.
- [ ] Add structured logs with secret redaction.
- [ ] Add one optional provider adapter behind explicit configuration.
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


<p align="center"><img src="assets/karma-signal.svg" alt="Animated Vishwas Aithal automation signal" width="100%" /></p>
<details><summary><strong>Animated project gallery</strong></summary><p><a href="https://karma-ops-monitor.vercel.app">Open the Vishwas Aithal interactive gallery and original audio controls</a>.</p></details>


<!-- KARMA AVATAR GALLERY -->
<p align="center"><img src="assets/karma-avatar.svg" width="112" alt="AI-Automation-Lab original illustrated animated avatar" /></p>
<p align="center"><a href="https://karma-ops-monitor.vercel.app/#gallery">Explore the animated project gallery</a></p>


### Original motion gallery

![AI-Automation-Lab original animated project signal](assets/karma-motion.gif)

[Download this project's GIF](assets/karma-motion.gif) · [View the animated SVG](assets/karma-signal.svg)

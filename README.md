<p align="center">
  <img src="docs/assets/hero.svg" alt="Codex Voice Agent" width="100%">
</p>

<p align="center">
  <a href="https://github.com/Rag-hubk/codex-voice-agent/actions"><img src="https://img.shields.io/github/actions/workflow/status/Rag-hubk/codex-voice-agent/validate.yml?branch=main&style=for-the-badge&label=VALIDATION" alt="Validation"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Rag-hubk/codex-voice-agent?style=for-the-badge&color=7c3aed" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Codex-Skill-111827?style=for-the-badge&logo=openai&logoColor=white" alt="Codex Skill">
  <img src="https://img.shields.io/badge/Languages-EN%20%2B%20RU-0284c7?style=for-the-badge" alt="English and Russian">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OpenAI_Realtime-Compatible-10a37f?style=flat-square" alt="OpenAI Realtime compatible">
  <img src="https://img.shields.io/badge/Hugging_Face-Speech--to--Speech-ffd21e?style=flat-square" alt="Hugging Face Speech-to-Speech">
  <img src="https://img.shields.io/badge/Apple_Silicon-MLX-111111?style=flat-square&logo=apple" alt="Apple Silicon and MLX">
  <img src="https://img.shields.io/badge/NVIDIA-CUDA-76b900?style=flat-square&logo=nvidia&logoColor=white" alt="NVIDIA CUDA">
</p>

<p align="center">
  <strong>Turn Codex into a voice-agent engineer.</strong><br>
  Build, connect, benchmark, and debug open-source realtime voice agents without
  rediscovering the same audio, model, and transport traps.
</p>

<p align="center">
  <a href="docs/README.ru.md"><strong>Русская версия</strong></a>
</p>

## What is Codex Voice Agent?

`codex-voice-agent` is an open-source skill that teaches Codex how to work with
[Hugging Face Speech-to-Speech](https://github.com/huggingface/speech-to-speech):
a modular low-latency pipeline built from **VAD, STT, LLM, and TTS**.

It helps Codex choose the right runtime mode, install only the required
backends, connect OpenAI Realtime-compatible clients, diagnose microphone and
model failures, measure latency, and contribute focused fixes upstream.

The skill does not bundle models or silently install anything. It gives Codex a
repeatable engineering workflow and a non-destructive environment check.

## Why this exists

Voice-agent demos often fail for reasons that have nothing to do with the
prompt:

- the audio device uses the wrong sample rate;
- an Apple Silicon setup accidentally follows CUDA instructions;
- the selected TTS backend needs a different optional extra;
- the server starts, but no complete voice turn works;
- interruption stops the UI while stale audio keeps playing;
- latency tuning begins before anyone measures STT, LLM, and TTS separately.

This skill makes Codex inspect the environment first, choose a deployment
deliberately, verify the protocol, and debug the pipeline one layer at a time.

## What it can do

- Set up package or source-checkout environments
- Select `realtime`, `local`, raw WebSocket, or TCP socket mode
- Choose STT, LLM, and TTS backends for Apple Silicon, NVIDIA, or CPU
- Connect WebSocket and WebRTC clients to `/v1/realtime`
- Work with hosted providers, vLLM, llama.cpp, or in-process local models
- Diagnose PortAudio, microphone, model cache, CUDA, MLX, and transport errors
- Measure time to transcript, first token, first audio, and interruption
- Protect API keys and warn before model downloads or paid provider traffic
- Follow the upstream test and contribution workflow
- Reply in English or Russian

## Install

Clone the repository:

```bash
git clone https://github.com/Rag-hubk/codex-voice-agent.git
cd codex-voice-agent
```

Copy the skill into Codex:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R skills/codex-voice-agent "${CODEX_HOME:-$HOME/.codex}/skills/"
```

Start a new Codex task after installation.

## Use

Invoke it explicitly:

```text
$codex-voice-agent
Set up a local realtime voice agent on this Apple Silicon Mac.
Inspect the environment first and do not download models until I approve.
```

Or ask naturally:

```text
Connect my WebSocket client to a local Hugging Face Speech-to-Speech server.
Verify one complete turn and measure STT, LLM, and TTS latency separately.
```

```text
The voice agent transcribes correctly but does not play audio.
Find the first causal error and change one variable at a time.
```

## Preflight

The bundled script checks the machine without installing packages, starting
models, or printing secret values:

```bash
python3 skills/codex-voice-agent/scripts/preflight.py
```

Inspect an existing upstream checkout:

```bash
python3 skills/codex-voice-agent/scripts/preflight.py \
  --repo /path/to/speech-to-speech \
  --strict
```

Machine-readable output:

```bash
python3 skills/codex-voice-agent/scripts/preflight.py --json
```

## How the skill works

```mermaid
flowchart LR
    A["Inspect hardware and environment"] --> B["Choose mode and backends"]
    B --> C["Install only required dependencies"]
    C --> D["Start server or local pipeline"]
    D --> E["Verify protocol handshake"]
    E --> F["Complete one voice turn"]
    F --> G["Measure VAD, STT, LLM and TTS"]
    G --> H["Tune one variable at a time"]
```

## Supported deployment shapes

| Goal | Starting point |
|---|---|
| Build an app or device | OpenAI Realtime-compatible `realtime` mode |
| Talk directly on one machine | `local` mode |
| Write a minimal PCM client | `raw-websocket` mode |
| Split model host and audio client | TCP `socket` mode |
| Run on Apple Silicon | `--local_mac_optimal_settings` |
| Use a local LLM server | OpenAI-compatible backend pointed at vLLM or llama.cpp |

Exact flags and defaults change upstream. The skill verifies current CLI help
and argument classes instead of treating a copied command as permanent.

## FAQ

### Does this repository contain a voice model?

No. It contains a Codex skill and a preflight utility. Models remain in their
original projects or model hubs.

### Does it install Hugging Face Speech-to-Speech automatically?

No. Installation happens only when the user explicitly asks Codex to perform
it. The preflight script is read-only.

### Can it build an OpenAI Realtime-compatible voice agent?

Yes. The skill covers the upstream WebSocket and WebRTC Realtime interface,
client integration, event verification, interruption, and latency diagnosis.

### Does it work on Apple Silicon?

Yes. It recognizes Apple Silicon and starts from the upstream MLX/MPS-oriented
preset before applying explicit overrides.

### Does it work with NVIDIA GPUs?

Yes. It checks the NVIDIA environment first and tells Codex to verify current
CUDA and Qwen3-TTS wheel requirements before selecting model sizes.

### Can I use a local LLM?

Yes. The upstream pipeline can use in-process local backends or connect to an
OpenAI-compatible vLLM or llama.cpp server.

### Is this an official Hugging Face or OpenAI project?

No. This is an independent community skill by
[Lynto Labs](https://lyntolabs.pro/). It references the public upstream project
but is not affiliated with or endorsed by Hugging Face or OpenAI.

## Project structure

```text
.
├── .codex-plugin/plugin.json
├── skills/codex-voice-agent/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── references/
│   └── scripts/preflight.py
├── docs/README.ru.md
├── llms.txt
├── llms-full.txt
└── tests/
```

## Upstream freshness

The bundled reference was checked against
`huggingface/speech-to-speech` commit `5b443c8` on **August 1, 2026**. The skill
still requires Codex to verify current upstream flags whenever latest behavior
matters.

## Responsible use

Respect model licenses, provider terms, privacy, consent, audio-recording laws,
network boundaries, and API costs. Do not expose unauthenticated proxy
endpoints to the public internet or record people without permission.

## License

MIT. See [LICENSE](LICENSE).

---
name: codex-voice-agent
description: Build, run, integrate, customize, test, and troubleshoot low-latency open-source voice agents with Hugging Face Speech-to-Speech, OpenAI Realtime-compatible WebSocket or WebRTC clients, modular VAD, STT, LLM, and TTS backends. Use for local voice assistants, Apple Silicon or NVIDIA deployment, audio-device failures, model and provider configuration, latency tuning, Docker operation, Realtime API integration, and contributions to huggingface/speech-to-speech.
---

# Codex Voice Agent

Turn Codex into an engineer for modular realtime voice agents. Select a deployment from the user's hardware, protocol, privacy requirements, language, and latency target.

## Start

1. Classify the request:
   - **Operate**: install, configure, run, deploy, benchmark, or diagnose.
   - **Integrate**: connect an application to Realtime, raw WebSocket, or TCP.
   - **Develop**: modify the upstream checkout, add a backend, fix a bug, or contribute.
2. Inspect the workspace before cloning. Reuse an existing checkout.
3. Run `python3 scripts/preflight.py --repo <checkout>` from this skill when environment details are unknown. Omit `--repo` before cloning.
4. Treat exact upstream defaults and flags as time-sensitive. Inspect the checkout's `README.md`, `pyproject.toml`, argument classes, and `speech-to-speech -h`. Verify upstream `main` when latest behavior matters.
5. Read [references/upstream-notes.md](references/upstream-notes.md) for the backend and protocol matrix.
6. Read [references/latency-playbook.md](references/latency-playbook.md) for performance or interruption problems.

## Choose A Mode

- Use `realtime` for applications and devices that need an OpenAI Realtime-compatible API.
- Use `local` for direct microphone and speaker interaction on one machine.
- Use `raw-websocket` for a minimal raw-PCM client.
- Use `socket` only for the project's simple split server/client flow.
- On Apple Silicon, start with `--local_mac_optimal_settings`.
- On Linux with NVIDIA, check driver, CUDA runtime, VRAM, and the current Qwen3-TTS wheel guidance before installation.
- Without a suitable accelerator, benchmark local STT and TTS separately and prefer a hosted or separately served LLM.

Do not download large models, install system packages, expose public ports, or start paid provider traffic without stating the impact.

## Operate

Use an isolated environment. Prefer `uv` for a source checkout.

Package installation:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install speech-to-speech
speech-to-speech -h
```

Source checkout:

```bash
uv sync --group dev
uv run speech-to-speech -h
```

Install only the optional extra required by the selected backend. Preserve upstream platform markers.

Keep credentials in environment variables or an existing secret manager. Never write key values into committed files, logs, examples, or responses.

Before declaring success:

1. Confirm the process listens on the expected interface and port.
2. Complete a protocol handshake with a supplied client.
3. Test microphone capture and playback separately when local audio is involved.
4. Complete one full turn: VAD, transcript, LLM stream, synthesized audio.
5. Record the selected mode, devices, backends, models, and latency observations.

## Integrate

For Realtime clients, target `/v1/realtime` and inspect the event contract in the upstream checkout at `src/speech_to_speech/api/openai_realtime/README.md`.

Use upstream clients as executable specifications:

- `scripts/listen_and_play_realtime.py`
- `scripts/synthetic_conversation_realtime_client.py`
- `scripts/listen_and_play.py`

Validate sample rate, channels, sample width, byte order, and chunk duration at every raw-audio boundary.

When enabling `--enable_llm_proxy`, state that the stock server has no built-in authentication or throttling. Bind to localhost or a trusted network unless an authenticated gateway protects it.

## Develop

Read upstream `AGENTS.md` before editing. Preserve argument-class patterns and component boundaries.

Run focused tests while iterating, then mirror upstream CI:

```bash
uv run ruff check src/ tests/
uv run ruff format --check src/ tests/
uv run mypy src/
uv run pytest tests/ -x -q
uv build
```

Add tests for changed defaults, backend selection, protocol events, cancellation, interruption, and errors. Keep ordinary unit tests independent of model downloads and paid APIs.

## Diagnose

Work from the cheapest layer upward:

1. Python, architecture, dependencies, and native audio libraries.
2. Device permissions, indexes, and audio format.
3. Component imports.
4. Model load, cache, authentication, RAM, VRAM, CUDA, or MLX.
5. Transport bind, port, and handshake.
6. Turn flow through VAD, STT, LLM, and TTS.
7. Per-stage latency.

Change one variable at a time. Capture the exact command, platform summary, backend configuration, and first causal traceback.

## Return

State:

- what changed;
- the exact command with secrets represented by variable names;
- the endpoint or local mode;
- verification performed;
- remaining hardware, model-download, credential, or network requirements.

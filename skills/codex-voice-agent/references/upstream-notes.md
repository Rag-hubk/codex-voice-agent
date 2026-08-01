# Upstream Notes

Snapshot verified against `huggingface/speech-to-speech` commit `5b443c8` on
2026-08-01. Treat this as orientation, not a permanent API contract.

## Source Of Truth

Check:

1. `speech-to-speech -h`
2. `src/speech_to_speech/arguments_classes/`
3. `README.md`
4. `src/speech_to_speech/api/openai_realtime/README.md`
5. `pyproject.toml`
6. `AGENTS.md` and `.github/workflows/ci.yml`

Compare a checkout without changing it:

```bash
git ls-remote https://github.com/huggingface/speech-to-speech.git refs/heads/main
git -C <checkout> rev-parse HEAD
git -C <checkout> status --short
```

Do not pull, reset, or switch branches when user changes exist unless requested.

## Current Shape

- Python: 3.10+
- Package and CLI: `speech-to-speech`
- Pipeline: VAD, STT, LLM, TTS
- Default mode: `realtime`
- Realtime endpoint: `ws://localhost:8765/v1/realtime`
- Default STT: `parakeet-tdt`
- Default LLM backend: `responses-api`
- Default TTS: `qwen3`
- Source environment: `uv sync`

Defaults may call a hosted model and download local STT/TTS models. Explain
both effects before the first full run.

## Modes

| Mode | Interface | Use |
|---|---|---|
| `realtime` | OpenAI Realtime over WebSocket/WebRTC | Apps, browsers, robots |
| `local` | Local microphone and speakers | One-machine testing |
| `raw-websocket` | Raw PCM over WebSocket | Minimal custom clients |
| `socket` | Raw PCM over TCP | Simple remote host and local audio client |

The documented raw format is 16 kHz, signed 16-bit, mono PCM.

## Backends

### STT

- `parakeet-tdt`: default
- `whisper`: Transformers
- `faster-whisper`: optional extra
- `whisper-mlx`: Apple Silicon optional extra
- `mlx-audio-whisper`: Apple Silicon
- `paraformer`: optional extra

### LLM

- `responses-api`: OpenAI-compatible `/v1/responses`
- `chat-completions`: OpenAI-compatible `/v1/chat/completions`
- `transformers`: in-process local model
- `mlx-lm`: in-process Apple Silicon model

The remote backends share `--responses_api_*` connection flags. They can target
a provider, vLLM, or llama.cpp.

### TTS

- `qwen3`: default
- `kokoro`: built in on macOS, optional extra elsewhere
- `pocket`: optional extra
- `chatTTS`: optional extra
- `facebookMMS`: optional extra

Read the current upstream dependency notes before mixing Pocket TTS and
DeepFilterNet or selecting a Qwen3-TTS CUDA wheel.

## Starting Commands

Hosted OpenAI-compatible LLM:

```bash
export OPENAI_API_KEY=...
speech-to-speech
```

Apple Silicon:

```bash
speech-to-speech --local_mac_optimal_settings
```

Local llama.cpp:

```bash
speech-to-speech \
  --mode realtime \
  --stt parakeet-tdt \
  --llm_backend responses-api \
  --tts qwen3 \
  --model_name "<served-model-id>" \
  --responses_api_base_url "http://127.0.0.1:8080/v1" \
  --responses_api_api_key "" \
  --responses_api_stream \
  --enable_live_transcription
```

Realtime source client:

```bash
python scripts/listen_and_play_realtime.py --host 127.0.0.1 --port 8765
```

## Verification

1. CLI help exits successfully.
2. The configured port listens.
3. A client completes its handshake.
4. One full voice turn completes.
5. Interruption works when required.

For upstream development:

```bash
uv run ruff check src/ tests/
uv run ruff format --check src/ tests/
uv run mypy src/
uv run pytest tests/ -x -q
uv build
```

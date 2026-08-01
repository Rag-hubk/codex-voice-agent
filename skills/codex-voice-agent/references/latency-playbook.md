# Latency Playbook

Measure before changing quality settings. Track:

1. speech end to final STT transcript;
2. final transcript to first LLM text token;
3. first text token to first TTS audio chunk;
4. first audio chunk to playback;
5. interruption request to stopped playback.

## First Turn Only

Likely causes:

- model download;
- model initialization;
- kernel compilation;
- cache population;
- provider connection setup.

Warm each component separately and compare the second and third turns.

## Every Turn

Check:

- VAD silence window;
- STT model size and device;
- provider time to first token;
- reasoning or thinking mode;
- TTS prefill and chunk size;
- sample conversion and client buffering;
- network path and proxy buffering.

## Interruption

Verify:

1. speech-start event arrives;
2. active LLM generation is cancelled;
3. stale text and audio are discarded;
4. playback buffer is cleared;
5. the next user turn is accepted.

Do not tune VAD and cancellation together. Confirm transport cancellation first,
then adjust speech thresholds.

## Reporting

Return a table with stage, baseline, changed value, result, and tradeoff. Keep
one variable per experiment.

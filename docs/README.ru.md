<p align="center">
  <img src="assets/hero.svg" alt="Codex Voice Agent" width="100%">
</p>

<p align="center">
  <strong>Превращает Codex в инженера голосовых AI-агентов.</strong><br>
  Помогает собрать, подключить и отладить realtime voice agent без повторного
  поиска одних и тех же проблем с аудио, моделями и транспортом.
</p>

<p align="center">
  <a href="../README.md"><strong>English version</strong></a>
</p>

# Codex Voice Agent

`codex-voice-agent` — open-source skill для работы с
[Hugging Face Speech-to-Speech](https://github.com/huggingface/speech-to-speech),
модульным voice-agent pipeline из **VAD, STT, LLM и TTS**.

Skill учит Codex выбирать режим запуска и backends под конкретное железо,
подключать OpenAI Realtime-совместимые клиенты, искать проблемы с микрофоном,
моделями, CUDA и MLX, измерять задержку и готовить точечные изменения для
upstream-проекта.

Модели в репозиторий не включены. Skill ничего не устанавливает автоматически.

## Зачем он нужен

Голосовой агент часто ломается не из-за промпта:

- микрофон отдаёт звук с неподходящим sample rate;
- инструкция для CUDA случайно применяется на Apple Silicon;
- выбранному TTS не хватает optional extra;
- сервер запустился, но ни один полный голосовой turn не проходит;
- интерфейс остановил ответ, а старое аудио продолжает проигрываться;
- latency пытаются уменьшить, не измерив отдельно STT, LLM и TTS.

Skill заставляет Codex сначала проверить окружение, осознанно выбрать
конфигурацию, проверить протокол и разбирать pipeline по слоям.

## Что умеет

- устанавливать пакет или поднимать source checkout;
- выбирать `realtime`, `local`, raw WebSocket или TCP;
- подбирать STT, LLM и TTS под Apple Silicon, NVIDIA или CPU;
- подключать WebSocket/WebRTC clients к `/v1/realtime`;
- работать с API-провайдерами, vLLM, llama.cpp и локальными моделями;
- диагностировать PortAudio, микрофон, model cache, CUDA, MLX и transport;
- измерять задержку до transcript, первого token и первого audio chunk;
- проверять interruption и очистку устаревшего аудио;
- защищать API-ключи и предупреждать о загрузке моделей и расходах;
- соблюдать upstream workflow для тестов и contributions;
- отвечать на русском и английском.

## Установка

```bash
git clone https://github.com/Rag-hubk/codex-voice-agent.git
cd codex-voice-agent
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R skills/codex-voice-agent "${CODEX_HOME:-$HOME/.codex}/skills/"
```

После установки откройте новую задачу Codex.

## Использование

```text
$codex-voice-agent
Собери локального realtime voice agent на этом Mac с Apple Silicon.
Сначала проверь окружение и не скачивай модели без моего подтверждения.
```

```text
Подключи мой WebSocket-клиент к локальному Speech-to-Speech серверу.
Проверь полный голосовой turn и измерь задержку STT, LLM и TTS отдельно.
```

```text
Транскрипция работает, но голосовой ответ не проигрывается.
Найди первую причинную ошибку и меняй по одной переменной за раз.
```

## Preflight

Скрипт проверяет окружение без установки пакетов, запуска моделей и вывода
значений секретов:

```bash
python3 skills/codex-voice-agent/scripts/preflight.py
```

Проверка существующего checkout:

```bash
python3 skills/codex-voice-agent/scripts/preflight.py \
  --repo /path/to/speech-to-speech \
  --strict
```

JSON-отчёт:

```bash
python3 skills/codex-voice-agent/scripts/preflight.py --json
```

## Как работает skill

1. Проверяет Python, архитектуру, GPU, audio libraries и доступные команды.
2. Выбирает режим и backends.
3. Устанавливает только необходимые зависимости.
4. Запускает локальный pipeline или Realtime server.
5. Проверяет handshake и один полный voice turn.
6. Измеряет VAD, STT, LLM, TTS и interruption.
7. Меняет по одной переменной и фиксирует результат.

## FAQ

### В репозитории есть голосовая модель?

Нет. Здесь находится skill для Codex и диагностический preflight. Модели
остаются в исходных проектах и model hubs.

### Skill сам установит Speech-to-Speech?

Нет. Установка выполняется только по явному запросу пользователя. Preflight
ничего не меняет в системе.

### Можно собрать OpenAI Realtime-совместимого voice agent?

Да. Skill покрывает WebSocket и WebRTC, проверку событий, interruption и
диагностику latency.

### Поддерживается Apple Silicon?

Да. Skill распознаёт Apple Silicon и начинает с MLX/MPS-oriented preset.

### Поддерживается NVIDIA?

Да. Сначала проверяются driver, CUDA runtime и VRAM, затем актуальные
требования к backend и wheels.

### Можно использовать локальную LLM?

Да. Pipeline поддерживает локальные backends и OpenAI-совместимые серверы vLLM
или llama.cpp.

### Это официальный проект Hugging Face или OpenAI?

Нет. Это независимый community skill от
[Lynto Labs](https://lyntolabs.pro/), не аффилированный с Hugging Face или
OpenAI.

## Актуальность

Справочник сверялся с commit `5b443c8` проекта
`huggingface/speech-to-speech` **1 августа 2026 года**. При работе skill всё
равно проверяет текущие upstream flags и defaults.

## Ответственное использование

Учитывайте лицензии моделей, правила провайдеров, приватность, согласие на
запись голоса, региональные законы и стоимость API. Не публикуйте
неаутентифицированные proxy endpoints в открытый интернет.

## Лицензия

MIT.

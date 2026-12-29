# Multimodal AI Assistant & Computer Use Agent

**Self-hosted AI · Agent Harness · Tool Calling · RAG · Computer Use**

Мультимодальный AI-ассистент с поддержкой текста, изображений, аудио и видео, работы с пользовательскими документами и интерактивного взаимодействия с компьютером.

Проект ориентирован на разработку полноценного AI-приложения с собственной агентской архитектурой, поддержкой локальных и облачных моделей, безопасным выполнением инструментов и возможностью дальнейшего масштабирования.

> **Status:** In Development — проект находится на этапе разработки. Представленная архитектура является целевой.

---

## Основные возможности

- **Multimodal Chat** — текстовый чат, анализ изображений, обработка аудио и видео, голосовое взаимодействие.
- **Agent Harness** — собственный агентский цикл, нативный Tool Calling, Structured Outputs, управление контекстом и состоянием.
- **Document RAG** — загрузка документов, семантический поиск и генерация ответов на основе пользовательской базы знаний со ссылками на источники.
- **Multi-provider Support** — поддержка локальных моделей через Ollama и облачных моделей через OpenRouter.
- **Computer Use** — анализ экрана, управление мышью и клавиатурой, выполнение многошаговых задач.
- **Skydive-inspired Mode** — перспективный режим визуального и голосового сопровождения пользователя с экранными подсказками в реальном времени.

---

## Архитектура

Проект организован как монорепозиторий с разделением клиентской логики, серверной оркестрации, inference и хранения данных.

```mermaid
flowchart TD
    subgraph Client["Windows Desktop Client"]
        UI["Chat UI"]
        Capture["Screen & Audio Capture"]
        Executor["Computer Use Executor"]
        Overlay["Screen Overlay"]
    end

    subgraph Backend["Application Backend — FastAPI"]
        API["REST / SSE / WebSocket"]
        Harness["Agent Harness & Tool Calling"]
        Media["Media Pipeline"]
        RAG["Document RAG"]
        Providers["AI Provider Layer"]
    end

    subgraph Inference["AI Inference"]
        Ollama["Ollama — LLM / VLM / Embeddings"]
        Audio["Whisper / TTS"]
        Cloud["OpenRouter / Cloud APIs"]
    end

    subgraph Storage["Data & Storage"]
        PG["PostgreSQL + pgvector"]
        Redis["Redis"]
        S3["Object Storage"]
    end

    Client <-->|HTTP / SSE / WebSocket| API
    API --> Harness
    API --> Media
    Harness --> Providers
    Harness --> RAG
    RAG --> Providers
    Providers --> Ollama
    Providers --> Cloud
    Media --> Audio
    RAG --> PG
    Backend --> Storage
```

### Разделение ответственности

| Компонент | Ответственность |
|---|---|
| Desktop Client | Интерфейс чата, захват экрана и звука, отображение ответов, выполнение разрешённых действий |
| Application Backend | Бизнес-логика, обработка файлов, Agent Harness, Tool Calling, RAG, управление сессиями |
| Inference Layer | Выполнение AI-моделей, генерация текста, анализ изображений, распознавание и синтез речи |
| Data Layer | История диалогов, пользовательские данные, embeddings, документы и медиафайлы |

### Развёртывание и масштабирование

На этапе разработки backend запускается локально на Windows и взаимодействует с удалённым GPU-сервером через Tailscale.

В дальнейшем backend может быть развёрнут непосредственно на Linux-сервере рядом с inference-сервисами для сокращения сетевых задержек.

Архитектура предусматривает возможность независимого масштабирования backend, inference-сервисов, фоновых обработчиков и хранилищ данных.

Для первоначального развёртывания используется Docker Compose.

---

## Технологический стек

| Область | Технологии |
|---|---|
| Language | Python 3.12 |
| Backend | FastAPI, Uvicorn, Pydantic v2 |
| AI Integration | OpenAI SDK, HTTPX, Ollama, OpenRouter |
| Agent Architecture | Custom Agent Harness, Native Tool Calling |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Vector Search | pgvector |
| Cache & Background Tasks | Redis, Celery |
| File Storage | S3-compatible storage / MinIO |
| Document RAG | PyMuPDF, python-docx, Docling |
| Media Processing | Pillow, OpenCV, FFmpeg |
| Speech | faster-whisper, Piper / Kokoro |
| Desktop Application | PyQt6 |
| Computer Use | mss, pynput, pyautogui |
| Communication | REST, SSE, WebSocket |
| Real-Time Media | WebRTC — planned |
| Testing & Evaluations | pytest, AI Evaluations |
| Infrastructure | Docker, Docker Compose, Tailscale |
| CI/CD & Observability | GitHub Actions, OpenTelemetry |

---

## AI Models

Приложение не привязано к конкретной модели или inference runtime.

| Задача | Начальная конфигурация |
|---|---|
| Text Generation | Qwen3.5 9B |
| Vision | Qwen3.5 9B |
| Tool Calling | Qwen3.5 9B |
| Reasoning | DeepSeek R1 |
| Embeddings | nomic-embed-text / bge-m3 |
| Speech-to-Text | Whisper |
| Text-to-Speech | Piper / Kokoro |
| Image Generation | FLUX / Stable Diffusion — planned |

Выбор моделей может изменяться на основе результатов тестирования качества, производительности и потребления ресурсов.

---

## Структура репозитория

```text
multimodal-ai-assistant/
├── backend/
│   ├── app/
│   │   ├── api/          # REST, SSE, WebSocket endpoints
│   │   ├── core/         # Configuration, logging, exceptions
│   │   ├── providers/    # Ollama, OpenRouter, provider abstraction
│   │   ├── harness/      # Agent loop, routing, context, state
│   │   ├── tools/        # Tool registry and execution
│   │   ├── rag/          # Document ingestion and retrieval
│   │   ├── media/        # Image, audio and video processing
│   │   ├── storage/      # Database and object storage
│   │   ├── sessions/     # Session management
│   │   ├── security/     # Authentication and policies
│   │   ├── workers/      # Background processing
│   │   └── main.py
│   ├── migrations/
│   └── tests/
│
├── desktop_agent/
│   ├── ui/               # Desktop chat interface
│   ├── capture/          # Screen and microphone capture
│   ├── executor/         # Mouse and keyboard actions
│   ├── overlay/          # Visual guidance
│   ├── playback/         # Audio playback
│   ├── safety/           # Local safety guard
│   ├── transport/        # HTTP and WebSocket clients
│   └── main.py
│
├── shared/               # Shared Pydantic schemas and contracts
├── evaluations/          # AI benchmarks and evaluation datasets
├── infra/                # Docker and deployment configuration
├── docs/                 # Technical documentation
├── scripts/
├── .env.example
├── .gitignore
├── pyproject.toml
├── LICENSE
└── README.md
```

---

## Computer Use & Skydive-inspired Mode

В проекте предусмотрены два направления взаимодействия с компьютером.

### Computer Use

Агент анализирует скриншоты, определяет необходимые действия, вызывает инструменты управления мышью и клавиатурой и проверяет результаты их выполнения.

### Skydive-inspired Mode

Интерактивный мультимодальный помощник, наблюдающий за экраном и сопровождающий пользователя во время работы.

Предусматриваются три режима:

- **Observe** — анализ происходящего на экране без управления компьютером.
- **Guide** — голосовые инструкции, экранные подсказки и выделение элементов интерфейса.
- **Act** — выполнение разрешённых пользователем действий.

Для снижения задержек и нагрузки предусматриваются адаптивный захват экрана, обнаружение изменений кадров, потоковая обработка аудио и ограничение частоты обращений к VLM.

---

## Security & Privacy

- Явная активация захвата экрана и микрофона.
- Независимый Safety Guard на стороне Windows-клиента.
- Валидация аргументов инструментов.
- Подтверждение критических и необратимых действий.
- Аварийная остановка и отмена агентских сессий.
- Защита от prompt injection.
- Изоляция пользовательских данных.
- Отсутствие сохранения экранного и аудиопотока по умолчанию.
- Аутентификация и авторизация клиентских подключений.

Модель предлагает действия, но не получает прямого неограниченного доступа к операционной системе.

---

## Testing & Evaluations

Качество приложения оценивается с помощью автоматизированных тестов и AI Evaluations.

Основные метрики:

- Tool Calling Accuracy.
- Structured Output Validity.
- Agent Task Success Rate.
- RAG Recall@K.
- Answer Groundedness.
- Computer Use Success Rate.
- Time to First Token (TTFT).
- Tokens per Second.
- End-to-End Latency.
- GPU / VRAM Usage.

---

## Development Environment

Текущая инфраструктура для разработки и тестирования:

| Компонент | Характеристика |
|---|---|
| GPU | NVIDIA RTX A5000 — 24 GB VRAM |
| CPU | AMD Ryzen 9 7950X |
| RAM | 128 GB |
| Server OS | Linux |
| Client OS | Windows |
| Inference Runtime | Ollama |
| Infrastructure | Docker |
| Remote Access | Tailscale |

---

## Roadmap

### Phase 1 — Core Backend

- [ ] FastAPI и интеграция с Ollama.
- [ ] Provider abstraction и OpenRouter.
- [ ] Structured Outputs и потоковый текстовый чат.
- [ ] Unit и integration tests.

### Phase 2 — Desktop & Multimodal Chat

- [ ] PyQt6 desktop application.
- [ ] PostgreSQL и история диалогов.
- [ ] Анализ изображений.
- [ ] Speech-to-Text и Text-to-Speech.
- [ ] Обработка видео.

### Phase 3 — Agent Harness

- [ ] Собственный агентский цикл.
- [ ] Native Tool Calling.
- [ ] Управление контекстом и состоянием.
- [ ] Human-in-the-loop.
- [ ] Agent Evaluations.

### Phase 4 — Document RAG

- [ ] Парсинг и индексация документов.
- [ ] Embeddings и pgvector.
- [ ] Semantic и hybrid search.
- [ ] Ответы со ссылками на источники.
- [ ] Retrieval Evaluations.

### Phase 5 — Computer Use

- [ ] Захват и анализ экрана.
- [ ] Управление мышью и клавиатурой.
- [ ] WebSocket-сессии.
- [ ] Safety Guard и подтверждение действий.

### Phase 6 — Skydive-inspired Mode

- [ ] Адаптивный захват экрана.
- [ ] Потоковое голосовое взаимодействие.
- [ ] Экранный оверлей и визуальные подсказки.
- [ ] Observe / Guide / Act modes.
- [ ] Оптимизация задержек и WebRTC.

### Phase 7 — Production & Scaling

- [ ] Authentication и multi-user isolation.
- [ ] Redis и background workers.
- [ ] Docker deployment.
- [ ] CI/CD и observability.
- [ ] Load testing.
- [ ] Public demo.

---

## License

Проект распространяется на условиях [MIT License](LICENSE).

Сторонние модели и библиотеки регулируются собственными лицензиями.
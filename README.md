# Multimodal AI Assistant & Real-Time Computer Use Agent

Локальный мультимодальный ИИ-ассистент с поддержкой текста, изображений, аудио, видео и управлением компьютером в реальном времени.

Основной упор сделан на модульную архитектуру, собственный **Agent Harness**, нативный **Tool Calling**, **мультимодальный RAG** и взаимодействие между клиентом на **Windows** и **GPU-сервером**.

---

## Архитектура системы

Проект организован как монорепозиторий и разделён на два независимых узла, взаимодействующих по протоколам HTTP/SSE и WebSockets поверх Tailscale, а также общий слой контрактов данных:

```text
[ Windows Laptop ]                          [ GPU Server (Linux) ]
┌───────────────────────────┐   Tailscale   ┌─────────────────────────────────┐
│      Desktop Agent        │◄─────────────►│        FastAPI Backend          │
│ - Screen Capture (mss)    │  WebSockets / │ - Agent Harness & Router        │
│ - Audio Stream (Mic/TTS)  │   HTTP SSE    │ - Tool Calling Engine           │
│ - Input Executor (pynput) │               │ - Multimodal RAG (ChromaDB)     │
│ - Screen Overlay (PyQt6)  │               │ - Media Pipeline (Whisper/FFmpeg)│
└───────────────────────────┘               └────────────────┬────────────────┘
                                                             │ localhost:11434
                                                             ▼
                                            ┌─────────────────────────────────┐
                                            │         Ollama Runtime          │
                                            │ - Chat LLM (Qwen2.5 / Llama 3.1)│
                                            │ - Vision (Qwen2.5-VL)           │
                                            │ - Embeddings (bge-m3)           │
                                            └─────────────────────────────────┘
```

### Принцип разделения ответственности
1. **`backend/` (разворачивается на GPU-сервере):** Ядро оркестрации на FastAPI. Находится рядом с Ollama на одной машине для минимизации сетевых задержек при работе с LLM, векторной базой и тяжёлыми медиа-пайплайнами (транскрибация Whisper, обработка кадров видео, генерация речи).
2. **`desktop_agent/` (запускается на Windows):** Лёгкий клиентский агент для режима Computer Use (Skydive-режим). Захватывает видеопоток экрана и звук с микрофона, передаёт их на сервер по WebSocket, исполняет команды управления мышью/клавиатурой и отрисовывает прозрачный оверлей с подсказками поверх окон Windows.
3. **`shared/`:** Единые Pydantic-схемы сообщений и контракты взаимодействия между клиентом и сервером.

---

## Структура репозитория

```text
multimodal-ai-assistant/
├── backend/                     # Серверная часть (FastAPI + логика ИИ на GPU-сервере)
│   ├── app/
│   │   ├── api/                 # HTTP (SSE) и WebSocket эндпоинты
│   │   ├── core/                # Конфигурация (Pydantic Settings), клиент Ollama, логгер
│   │   ├── harness/             # Агентский цикл (ReAct / loop), роутер модальностей, лимиты шагов
│   │   ├── tools/               # Инструменты (Tool Calling): поиск, код, генерация, desktop-actions
│   │   ├── rag/                 # Парсинг документов/медиа, чанкинг, векторная БД (ChromaDB)
│   │   ├── media/               # STT (faster-whisper), TTS, обработка фото и видео (FFmpeg)
│   │   └── main.py              # Точка входа FastAPI
│   ├── tests/                   # Unit- и интеграционные тесты
│   └── requirements.txt         # Зависимости сервера
│
├── desktop_agent/               # Локальный клиент для Windows (Computer Use)
│   ├── capture/                 # Потоковый захват экрана (mss) и микрофона
│   ├── executor/                # Исполнитель действий мыши/клавиатуры (pynput) + Safety Guard
│   ├── overlay/                 # Прозрачный оверлей поверх окон Windows (PyQt6)
│   ├── client.py                # WebSocket-клиент для связи с FastAPI в реальном времени
│   └── requirements.txt         # Зависимости клиента Windows
│
├── shared/                      # Общие Pydantic-схемы и контракты (JSON / WebSocket)
│   └── schemas.py
│
├── data/                        # Локальное хранилище (в .gitignore: векторная БД, кэш, медиа)
├── .env.example                 # Шаблон переменных окружения
├── .gitignore                   # Исключения для весов моделей, venv, секретов и медиафайлов
├── LICENSE                      # MIT License
└── README.md                    # Документация и архитектурный манифест проекта
```

---

## Технологический стек

* **Backend & API:** Python 3.12, FastAPI, Uvicorn, Pydantic v2, HTTPX / OpenAI SDK (совместимость с Ollama)
* **LLM & Inference:** Ollama (GPU-сервер с 24 ГБ VRAM)
* **Agent Architecture:** Custom Python Agent Harness (управление состоянием, структурированный вывод, защита от зацикливания), нативный Tool Calling
* **RAG & Storage:** ChromaDB (локальное персистентное хранилище), модели эмбеддингов `bge-m3` / `nomic-embed-text`
* **Audio & Video Pipeline:** `faster-whisper` (Speech-to-Text), локальный TTS (Kokoro / Piper), FFmpeg, OpenCV
* **Windows Desktop Agent:** `mss` (высокоскоростной захват экрана), `pynput` / `pyautogui` (управление вводом), `PyQt6` (экранный оверлей)
---

## Быстрый старт

### 1. Развёртывание Backend на GPU-сервере (Linux)
На сервере разворачивается основная логика, RAG и подключение к локальному инстансу Ollama:

```bash
git clone https://github.com<YOUR_USERNAME>/multimodal-ai-assistant.git
cd multimodal-ai-assistant
cp .env.example .env

python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# Запуск FastAPI
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```
Интерактивная документация Swagger UI будет доступна по адресу: `http://<SERVER_IP>:8000/docs`.

### 2. Настройка и запуск Desktop Agent на Windows
На рабочем ноутбуке устанавливаются только лёгкие зависимости для захвата экрана, звука и управления вводом:

```powershell
git clone https://github.com<YOUR_USERNAME>/multimodal-ai-assistant.git
cd multimodal-ai-assistant
copy .env.example .env


python -m venv .venv
.venv\Scripts\activate
pip install -r desktop_agent/requirements.txt

python desktop_agent/client.py
```

---

## Конфигурация (`.env`)

Основные параметры окружения (шаблон находится в `.env.example`):



## Дорожная карта разработки (Roadmap)

- [ ] **Этап 1 (Core & Chat):** FastAPI бэкенд, интеграция с Ollama, потоковый текстовый чат (SSE) и переключение моделей
- [ ] **Этап 2 (Agent Harness & Tool Calling):** Собственный цикл выполнения агента, валидация JSON-схем и базовые Python-инструменты
- [ ] **Этап 3 (Multimodal I/O):** Анализ изображений (Vision), голосовой ввод (`faster-whisper`) и синтез речи (TTS)
- [ ] **Этап 4 (Multimodal RAG):** Индексация документов, аудиозаписей и видео с привязкой к таймкодам в векторную БД
- [ ] **Этап 5 (Real-Time Computer Use / Skydive Mode):** Потоковый захват экрана Windows по WebSocket, управление курсором/клавиатурой, экранный оверлей подсказок и механизмы безопасности

---

## Безопасность в режиме Computer Use

Поскольку агент в режиме управления компьютером получает доступ к экрану и устройствам ввода Windows, в архитектуру заложены обязательные защитные барьеры (Guardrails):
* **Явная активация:** Захват экрана и управление вводом работают только во время активной сессии, запущенной пользователем.
* **Мгновенный перехват управления (Override):** Любое физическое движение мыши пользователем или двойное нажатие `Esc` немедленно останавливает цикл агента и возвращает контроль человеку.
* **Подтверждение критических действий:** Операции удаления файлов, выполнения системных команд в терминале и отправки сообщений требуют ручного подтверждения перед исполнением.
* **Конфиденциальность:** Кадры видеопотока экрана и аудиопоток с микрофона обрабатываются в оперативной памяти в реальном времени и не сохраняются на диск без явного запроса пользователя.

---

## Лицензия

Проект распространяется на условиях лицензии [MIT](LICENSE).

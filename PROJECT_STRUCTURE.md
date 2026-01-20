# Структура проекта

```
text_recognition/
│
├── 📄 README.md                 # Главная документация
├── 📄 requirements.txt          # Зависимости Python
│
├── 📁 scripts/                  # Исполняемые скрипты
│   ├── align_text.py           # CLI: синхронизация текста с аудио
│   ├── api_server.py           # REST API сервер
│   └── test_api_client.py      # Тестовый клиент для API
│
├── 📁 docs/                     # Документация
│   ├── API_DOCS.md             # Полная документация REST API
│   ├── START_API.md            # Быстрый старт API
│   ├── QUICK_START.md          # Быстрый старт CLI
│   └── IMPROVING_ACCURACY.md   # Советы по улучшению точности
│
├── 📁 examples/                 # Примеры файлов для тестирования
│   ├── test1.mp3               # Тестовое аудио
│   ├── test2.mp3               # Тестовое аудио
│   ├── test3.mp3               # Тестовое аудио
│   └── example_lyrics.txt      # Пример текста
│
├── 📁 uploads/                  # Временные загруженные файлы (API)
├── 📁 outputs/                  # Результаты обработки (API)
└── 📁 venv/                     # Виртуальное окружение Python
```

## Описание папок

### 📁 scripts/
Основные исполняемые файлы:
- **align_text.py** - CLI скрипт для синхронизации текста с аудио
- **api_server.py** - FastAPI веб-сервер
- **test_api_client.py** - Пример использования API

### 📁 docs/
Вся документация проекта:
- **API_DOCS.md** - Детальная документация REST API с примерами
- **START_API.md** - Краткая инструкция по запуску API
- **QUICK_START.md** - Краткая инструкция по CLI
- **IMPROVING_ACCURACY.md** - Как улучшить точность синхронизации

### 📁 examples/
Примеры файлов для тестирования:
- Тестовые аудио файлы (test1-3.mp3)
- Пример текста песни (example_lyrics.txt)

### 📁 uploads/ и outputs/
Служебные папки для API сервера:
- **uploads/** - временное хранилище загруженных файлов
- **outputs/** - результаты синхронизации

## Быстрый старт

### CLI (Командная строка)
```bash
python scripts/align_text.py examples/test1.mp3 examples/example_lyrics.txt output
```

### API (Веб-сервер)
```bash
python scripts/api_server.py
```
Затем откройте http://localhost:8000/docs

## Дополнительная информация

Смотрите [README.md](README.md) для полной документации.

# Text-Audio Alignment

Синхронизация текста песни с аудио файлом для получения временных меток.

**Два способа использования:**
- 🖥️ **CLI** - локальный скрипт командной строки
- 🌐 **REST API** - веб-сервер для интеграции

## 📁 Структура проекта

```
├── scripts/           # Основные скрипты
│   ├── align_text.py        # CLI: синхронизация
│   ├── api_server.py        # REST API сервер
│   └── test_api_client.py   # Тест клиент
├── docs/             # Документация
├── examples/         # Примеры файлов
└── requirements.txt  # Зависимости
```

Подробнее: [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)

## Установка

```bash
# Создать виртуальное окружение
python -m venv venv

# Активировать (Windows)
venv\Scripts\activate

# Установить зависимости
pip install -r requirements.txt
```

## Использование

### 🖥️ CLI - Командная строка

#### Способ 1: Синхронизация с готовым текстом (рекомендуется)

Используйте [scripts/align_text.py](scripts/align_text.py) для синхронизации готового текста с аудио:

```bash
python scripts/align_text.py <аудиофайл> <текстовый_файл> [выходной_файл] [модель]
```

**Примеры:**
```bash
# Базовая модель
python scripts/align_text.py song.mp3 lyrics.txt output

# Улучшенная точность
python scripts/align_text.py song.mp3 lyrics.txt output small

# Максимальная точность
python scripts/align_text.py song.mp3 lyrics.txt output large-v3
```

### 🌐 REST API - Веб-сервер

Запустите API сервер:

```bash
python scripts/api_server.py
```

Сервер будет доступен по адресу `http://localhost:8000`

**API документация:** http://localhost:8000/docs

**Пример использования (Python):**
```python
import requests

files = {
    'audio': open('song.mp3', 'rb'),
    'text': open('lyrics.txt', 'rb')
}

data = {
    'model_size': 'small',
    'language': 'ru'
}

response = requests.post('http://localhost:8000/align', files=files, data=data)
result = response.json()

# Скачать результаты
task_id = result['task_id']
srt_url = f"http://localhost:8000/download/{task_id}/srt"
```

**Подробная документация API:** [docs/API_DOCS.md](docs/API_DOCS.md)

### Выходные файлы

Скрипты создают следующие файлы:
- `output.json` - детальная информация с таймингами для каждого слова
- `output.srt` - субтитры в формате SRT (с подсветкой текущего слова)
- `output.vtt` - субтитры в формате WebVTT
- `output_with_timestamps.txt` - текст с таймингами в удобочитаемом формате

## Формат входного текста

Просто создайте текстовый файл с текстом песни. Можно использовать переносы строк для разделения фраз:

```
Первая строка песни
Вторая строка песни
Третья строка песни
```

## Поддерживаемые форматы аудио

- MP3
- WAV
- M4A
- FLAC
- OGG

## Модели Whisper

Скрипт по умолчанию использует модель `base` (быстрая, но менее точная).

Доступные модели:
- `tiny` - самая быстрая, наименее точная (~75 MB)
- `base` - баланс скорости и точности (~140 MB, по умолчанию)
- `small` - лучше точность (~460 MB)
- `medium` - еще лучше (~1.5 GB)
- `large-v3` - самая точная (~3 GB, рекомендуется для песен)

### Для улучшения точности на песнях:

Измените модель на `large-v3` в [scripts/align_text.py:32](scripts/align_text.py#L32):
```python
model = stable_whisper.load_model('large-v3')  # вместо 'base'
```

Это займет больше времени и памяти, но даст намного лучшие результаты, особенно для песен с музыкой.

## Улучшение точности

### Встроенные фильтры
Скрипт использует `only_voice_freq=True` - фильтр частот человеческого голоса (200-5000 Гц), который помогает отсеять музыкальные инструменты.

### Для максимальной точности:
1. **Используйте модель large-v3** (измените в коде)
2. **Предварительно отделите вокал** с помощью:
   - [Ultimate Vocal Remover](https://ultimatevocalremover.com/) (GUI приложение)
   - [LALAL.AI](https://www.lalal.ai/) (онлайн сервис)
   - Vocal Remover Bot в Telegram

   Затем запустите скрипт на отделенном вокале:
   ```bash
   python align_text.py vocals_only.mp3 lyrics.txt output
   ```

## Примечания

- При первом запуске модель будет загружена из интернета
- Обработка может занять время в зависимости от длины аудио и выбранной модели
- Для песен с громкой музыкой рекомендуется предварительно отделить вокал
- Скрипт автоматически находит ffmpeg, установленный через winget

# API Documentation

REST API для синхронизации текста с аудио.

## Запуск сервера

```bash
python api_server.py
```

Сервер запустится на `http://localhost:8000`

## Документация API

После запуска сервера откройте в браузере:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Endpoints

### GET /

Информация об API

**Ответ:**
```json
{
  "message": "Text-Audio Alignment API",
  "version": "1.0.0",
  "docs": "/docs",
  "endpoints": {...}
}
```

### GET /health

Проверка работоспособности сервера

**Ответ:**
```json
{
  "status": "ok",
  "models_loaded": ["base", "small"]
}
```

### GET /models

Список доступных моделей Whisper

**Ответ:**
```json
{
  "models": [
    {
      "name": "tiny",
      "size": "~75 MB",
      "speed": "очень быстрая",
      "accuracy": "низкая"
    },
    {
      "name": "base",
      "size": "~140 MB",
      "speed": "быстрая",
      "accuracy": "средняя",
      "default": true
    },
    ...
  ]
}
```

### POST /align

Синхронизация текста с аудио

**Параметры (multipart/form-data):**

| Параметр | Тип | Обязательный | Описание |
|----------|-----|--------------|----------|
| `audio` | File | Да | Аудио файл (mp3, wav, m4a, flac, ogg) |
| `text` | File | Да | Текстовый файл с текстом (.txt, UTF-8) |
| `model_size` | String | Нет | Размер модели (по умолчанию: "base") |
| `language` | String | Нет | Язык текста (по умолчанию: "ru") |

**Поддерживаемые модели:**
- `tiny` - очень быстрая, низкая точность
- `base` - быстрая, средняя точность (по умолчанию)
- `small` - средняя скорость, хорошая точность (рекомендуется)
- `medium` - медленная, очень хорошая точность
- `large-v3` - очень медленная, отличная точность

**Пример запроса (curl):**

```bash
curl -X POST "http://localhost:8000/align" \
  -F "audio=@song.mp3" \
  -F "text=@lyrics.txt" \
  -F "model_size=small" \
  -F "language=ru"
```

**Пример запроса (Python):**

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

response = requests.post(
    'http://localhost:8000/align',
    files=files,
    data=data
)

result = response.json()
print(result)
```

**Пример ответа:**

```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "success",
  "message": "Синхронизация выполнена успешно",
  "files": {
    "json": "/download/550e8400-e29b-41d4-a716-446655440000.json",
    "srt": "/download/550e8400-e29b-41d4-a716-446655440000.srt",
    "vtt": "/download/550e8400-e29b-41d4-a716-446655440000.vtt",
    "txt": "/download/550e8400-e29b-41d4-a716-446655440000_timestamps.txt"
  },
  "download_all": "/download/550e8400-e29b-41d4-a716-446655440000/all"
}
```

### GET /download/{task_id}/{file_type}

Скачать результат синхронизации

**Параметры URL:**
- `task_id` - ID задачи из ответа `/align`
- `file_type` - Тип файла: `json`, `srt`, `vtt`, `txt`

**Пример:**
```bash
curl -O http://localhost:8000/download/550e8400.../srt
```

**Пример (Python):**
```python
# Скачать SRT субтитры
task_id = result['task_id']
srt_url = f"http://localhost:8000/download/{task_id}/srt"

response = requests.get(srt_url)
with open('output.srt', 'wb') as f:
    f.write(response.content)
```

### GET /download/{task_id}/all

Получить ссылки на все файлы результата

**Ответ:**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "files": {
    "json": "/download/550e8400.../json",
    "srt": "/download/550e8400.../srt",
    "vtt": "/download/550e8400.../vtt",
    "txt": "/download/550e8400.../txt"
  }
}
```

## Форматы выходных файлов

### JSON (.json)
Детальная информация со всеми данными о синхронизации:
- Временные метки для каждого слова
- Сегменты текста
- Метаданные

### SRT (.srt)
Субтитры в формате SubRip с подсветкой текущего слова (караоке-стиль)

### VTT (.vtt)
Субтитры в формате WebVTT для веб-плееров

### TXT (_timestamps.txt)
Текст с таймингами в удобочитаемом формате

## Полный пример использования

```python
import requests
import time

# 1. Загрузить файлы и запустить синхронизацию
files = {
    'audio': open('song.mp3', 'rb'),
    'text': open('lyrics.txt', 'rb')
}

data = {
    'model_size': 'small',  # рекомендуется для хорошей точности
    'language': 'ru'
}

print("Загрузка файлов и синхронизация...")
response = requests.post(
    'http://localhost:8000/align',
    files=files,
    data=data,
    timeout=300  # 5 минут таймаут
)

if response.status_code != 200:
    print(f"Ошибка: {response.json()}")
    exit(1)

result = response.json()
print(f"Успешно! Task ID: {result['task_id']}")

# 2. Скачать SRT субтитры
print("Скачивание SRT...")
task_id = result['task_id']
srt_response = requests.get(f"http://localhost:8000/download/{task_id}/srt")

with open('output.srt', 'wb') as f:
    f.write(srt_response.content)
    print(f"Сохранено: output.srt ({len(srt_response.content)} bytes)")

# 3. Скачать JSON с детальными данными
print("Скачивание JSON...")
json_response = requests.get(f"http://localhost:8000/download/{task_id}/json")

with open('output.json', 'wb') as f:
    f.write(json_response.content)
    print(f"Сохранено: output.json")

print("\nГотово! Файлы сохранены.")
```

## Коды ошибок

| Код | Описание |
|-----|----------|
| 200 | Успешно |
| 400 | Неверный запрос (неподдерживаемый формат, модель и т.д.) |
| 404 | Файл не найден |
| 500 | Ошибка сервера при обработке |

## Производительность

Время обработки зависит от:
- Длины аудио
- Выбранной модели
- Мощности сервера

**Примерное время для песни 3-4 минуты:**
- `tiny`: ~5-10 секунд
- `base`: ~10-20 секунд
- `small`: ~30-60 секунд
- `medium`: ~1-2 минуты
- `large-v3`: ~3-5 минут

## Рекомендации

1. **Для лучшей точности**: используйте модель `small` или `large-v3`
2. **Для быстрой обработки**: используйте модель `base` или `tiny`
3. **Для песен с музыкой**: предварительно отделите вокал
4. **Проверьте текст**: убедитесь что текст правильный и без опечаток

## Ограничения

- Максимальный размер файла: зависит от настроек FastAPI (по умолчанию без ограничений)
- Одновременная обработка: сервер обрабатывает запросы последовательно
- Файлы результатов хранятся на сервере (нужно настроить очистку)

## Безопасность

⚠️ **Внимание**: Этот API предназначен для локального использования!

Для продакшена рекомендуется:
- Добавить аутентификацию (API ключи, JWT)
- Ограничить размеры файлов
- Добавить rate limiting
- Настроить автоматическую очистку старых файлов
- Использовать HTTPS

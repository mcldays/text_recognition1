# Быстрый старт API

## Запуск сервера

```bash
# Активировать venv
venv\Scripts\activate

# Запустить сервер
python api_server.py
```

Сервер запустится на **http://localhost:8000**

## Открыть документацию

Откройте в браузере:
- **Swagger UI**: http://localhost:8000/docs
- **API Reference**: http://localhost:8000/redoc

## Тестовый запрос

```bash
# Тест через тестовый клиент
python test_api_client.py song.mp3 lyrics.txt small

# Или через curl
curl -X POST "http://localhost:8000/align" \
  -F "audio=@song.mp3" \
  -F "text=@lyrics.txt" \
  -F "model_size=small"
```

## Основные endpoint'ы

- `GET /` - Информация об API
- `GET /health` - Проверка работоспособности
- `GET /models` - Список доступных моделей
- `POST /align` - Синхронизация текста с аудио
- `GET /download/{task_id}/{file_type}` - Скачать результат

## Пример использования из Python

```python
import requests

# 1. Загрузить файлы
files = {
    'audio': open('song.mp3', 'rb'),
    'text': open('lyrics.txt', 'rb')
}

data = {
    'model_size': 'small',  # tiny, base, small, medium, large-v3
    'language': 'ru'
}

# 2. Отправить запрос
response = requests.post(
    'http://localhost:8000/align',
    files=files,
    data=data
)

result = response.json()
print(f"Task ID: {result['task_id']}")

# 3. Скачать результаты
task_id = result['task_id']

# Скачать SRT
srt_response = requests.get(f"http://localhost:8000/download/{task_id}/srt")
with open('output.srt', 'wb') as f:
    f.write(srt_response.content)

print("Готово! Файл сохранен: output.srt")
```

## Пример использования из JavaScript

```javascript
const formData = new FormData();
formData.append('audio', audioFile);
formData.append('text', textFile);
formData.append('model_size', 'small');
formData.append('language', 'ru');

fetch('http://localhost:8000/align', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(result => {
    console.log('Task ID:', result.task_id);

    // Скачать SRT
    const srtUrl = `http://localhost:8000/download/${result.task_id}/srt`;
    window.open(srtUrl);
});
```

## Остановка сервера

Нажмите `Ctrl+C` в терминале

## Подробная документация

См. [API_DOCS.md](API_DOCS.md)

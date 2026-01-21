# Text-Audio Alignment API

Синхронизация текста песен с аудио для получения временных меток.

## ⚡ Быстрый старт

### Docker (рекомендуется)
```bash
docker-compose up -d
```
API: **http://localhost:8000/docs**

### Локально
```bash
pip install -r requirements.txt
python scripts/align_text.py song.mp3 lyrics.txt output
```

## 📦 Возможности

- ✅ CLI скрипт + REST API с Swagger
- ✅ Docker (CPU ~3GB / CUDA ~10GB)
- ✅ Форматы: SRT, VTT, JSON
- ✅ Тайминги для каждого слова

## 💻 Использование

### CLI
```bash
python scripts/align_text.py song.mp3 lyrics.txt output [model]

# Примеры:
python scripts/align_text.py song.mp3 lyrics.txt output           # base
python scripts/align_text.py song.mp3 lyrics.txt output small     # ⭐ рекомендуется
python scripts/align_text.py song.mp3 lyrics.txt output large-v3  # максимум
```

### REST API
```bash
python scripts/api_server.py    # http://localhost:8000
```

**Python:**
```python
import requests

response = requests.post('http://localhost:8000/align',
    files={'audio': open('song.mp3', 'rb'), 'text': open('lyrics.txt', 'rb')},
    data={'model_size': 'small', 'language': 'ru'})
```

**cURL:**
```bash
curl -X POST "http://localhost:8000/align" \
  -F "audio=@song.mp3" -F "text=@lyrics.txt" -F "model_size=small"
```

## 🐳 Docker

### CPU (по умолчанию, ~3 GB)
```bash
docker-compose up -d
```
**Скорость:** Песня 4 мин = 15 сек (base) / 45 сек (small)

### CUDA (GPU, ~10 GB)
```bash
docker-compose -f docker-compose.cuda.yml up -d
```
**Скорость:** В 2-3x быстрее. Требуется NVIDIA GPU + nvidia-docker.

## 🎯 Модели

| Модель | Размер | Скорость | Точность |
|--------|--------|----------|----------|
| tiny | 75 MB | Очень быстро | Низкая |
| base | 140 MB | Быстро | Средняя |
| **small** | 460 MB | Средне | Хорошая ⭐ |
| medium | 1.5 GB | Медленно | Очень хорошая |
| large-v3 | 3 GB | Очень медленно | Отличная |

## 💡 Улучшение точности

Для песен с музыкой:

1. **Отделите вокал** (самое важное!)
   - [Ultimate Vocal Remover](https://github.com/Anjok07/ultimatevocalremovergui) (бесплатно)
   - [LALAL.AI](https://www.lalal.ai/) (онлайн)

2. **Используйте модель small/large-v3**

3. **Проверьте текст** на опечатки

**Результат:** С отделенным вокалом + large-v3 = >90% точность

## 📖 API

**Основные endpoints:**
- `POST /align` - синхронизация
- `GET /download/{task_id}/{type}` - скачать результат (json/srt/vtt/txt)
- `GET /models` - список моделей
- `GET /health` - статус

**Swagger UI:** http://localhost:8000/docs

Полная документация: **[docs/API_DOCS.md](docs/API_DOCS.md)**

## 📁 Структура

```
text_recognition/
├── scripts/
│   ├── align_text.py          # CLI
│   ├── api_server.py          # REST API
│   └── test_api_client.py     # Тест
├── docs/
│   ├── API_DOCS.md            # API документация
│   ├── DOCKER.md              # Docker инструкция
│   └── IMPROVING_ACCURACY.md  # Улучшение точности
├── examples/                   # Примеры
├── Dockerfile.cpu             # CPU версия
├── Dockerfile.cuda            # CUDA версия
└── requirements.txt
```

## 📖 Документация

- **[docs/API_DOCS.md](docs/API_DOCS.md)** - REST API с примерами
- **[docs/DOCKER.md](docs/DOCKER.md)** - Docker (CPU/CUDA, оптимизация)
- **[docs/IMPROVING_ACCURACY.md](docs/IMPROVING_ACCURACY.md)** - Точность

## ❓ FAQ

**Q: Какую модель выбрать?**
A: `small` - баланс скорости и точности

**Q: CPU или CUDA?**
A: CPU достаточно для 90% задач, дешевле в облаке

**Q: Форматы аудио?**
A: MP3, WAV, M4A, FLAC, OGG

**Q: Языки?**
A: 100+ языков Whisper, по умолчанию русский

## 🐛 Troubleshooting

**ffmpeg not found:**
```bash
# Windows: winget install ffmpeg
# Linux: apt install ffmpeg
# Mac: brew install ffmpeg
```

**Docker порт занят:** Измените в docker-compose.yml: `ports: - "8001:8000"`

**Медленно:** Используйте модель base или добавьте CPU cores в Docker

## 📄 Лицензия

MIT

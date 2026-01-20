# Быстрый старт

## Два режима работы

### 1️⃣ Есть готовый текст? → Используйте align_text.py

**Самый точный способ!** Синхронизирует ваш текст с аудио.

```bash
python align_text.py song.mp3 lyrics.txt output
```

Для лучшей точности:
```bash
python align_text.py song.mp3 lyrics.txt output small
```

### 2️⃣ Нет текста? → Используйте transcribe_audio.py

Автоматически распознает речь и создаст текст с таймингами.

```bash
python transcribe_audio.py song.mp3
```

Для лучшей точности:
```bash
python transcribe_audio.py song.mp3 output small
```

## Модели (чем больше - тем точнее)

- `tiny` - очень быстрая (~75 MB)
- `base` - быстрая, по умолчанию (~140 MB)
- `small` - хороший баланс (~460 MB) ⭐ Рекомендуется
- `medium` - очень точная (~1.5 GB)
- `large-v3` - максимальная точность (~3 GB)

## Что получите

- **output.srt** - субтитры для видео (караоке-стиль)
- **output.vtt** - субтитры для веб-плеера
- **output.json** - детальные данные с таймингами каждого слова
- **output.txt** - просто текст (только transcribe_audio.py)

## Советы для лучшей точности

### Для песен с музыкой:

1. **Отделите вокал** (самое важное!)
   - Скачайте [Ultimate Vocal Remover](https://github.com/Anjok07/ultimatevocalremovergui)
   - Загрузите песню, выберите модель MDX23C
   - Получите файл с вокалом
   - Используйте его вместо оригинальной песни

2. **Используйте модель small или large-v3**
   ```bash
   python align_text.py vocals.wav lyrics.txt output small
   ```

3. **Проверьте текст**
   - Исправьте опечатки
   - Разбейте длинные строки

### Результат
С отделенным вокалом + модель small/large-v3 + правильный текст = точность >90%

## Примеры команд

### Быстрое распознавание
```bash
python transcribe_audio.py speech.mp3
```

### Качественное распознавание
```bash
python transcribe_audio.py speech.mp3 output small
```

### Синхронизация с готовым текстом
```bash
python align_text.py song.mp3 lyrics.txt output small
```

### Максимальная точность (медленно)
```bash
python align_text.py vocals.wav lyrics.txt output large-v3
```

## Форматы аудио

Поддерживаются: MP3, WAV, M4A, FLAC, OGG

## Проблемы?

- **Медленно работает** → используйте модель `tiny` или `base`
- **Неточно распознает** → отделите вокал и используйте `small` или `large-v3`
- **Не находит ffmpeg** → установите через `winget install ffmpeg`

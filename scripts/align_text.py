"""
Скрипт для синхронизации текста с аудио (forced alignment)
Использует stable-ts для получения временных меток для каждого слова
"""

import stable_whisper
import json
import sys
import os
from pathlib import Path

# Добавляем ffmpeg в PATH, если он установлен через winget
FFMPEG_PATH = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
ffmpeg_dirs = list(FFMPEG_PATH.glob("Gyan.FFmpeg*/ffmpeg*/bin"))
if ffmpeg_dirs:
    os.environ["PATH"] = str(ffmpeg_dirs[0]) + os.pathsep + os.environ["PATH"]


def align_text_with_audio(audio_path, text_path, output_path, language='ru', model_size='base'):
    """
    Синхронизирует готовый текст с аудиофайлом

    Args:
        audio_path: путь к аудиофайлу (mp3, wav, m4a и т.д.)
        text_path: путь к текстовому файлу с текстом песни
        output_path: путь для сохранения результата (без расширения)
        language: язык текста (по умолчанию 'ru' для русского)
        model_size: размер модели Whisper (tiny/base/small/medium/large-v3)
    """

    print(f"Загрузка модели Whisper ({model_size})...")
    # Загружаем модель (base - быстрая, large-v3 - самая точная)
    model = stable_whisper.load_model(model_size)

    print(f"Чтение текста из {text_path}...")
    with open(text_path, 'r', encoding='utf-8') as f:
        reference_text = f.read()

    print(f"Выравнивание текста с аудио (используем фильтр частот голоса)...")
    # Выравниваем готовый текст с аудио
    # only_voice_freq фокусируется на частотах 200-5000 Гц (человеческий голос)
    result = model.align(
        audio_path,
        reference_text,
        language=language,
        original_split=True,
        only_voice_freq=True  # Фильтрует музыку, оставляя только голос
    )

    # Сохраняем результаты в разных форматах
    print(f"Сохранение результатов...")

    # JSON с детальной информацией
    result.to_dict()
    with open(f"{output_path}.json", 'w', encoding='utf-8') as f:
        json.dump(result.to_dict(), f, ensure_ascii=False, indent=2)

    # SRT субтитры
    result.to_srt_vtt(f"{output_path}.srt")

    # VTT субтитры
    result.to_srt_vtt(f"{output_path}.vtt", word_level=False)

    # TXT с таймингами
    result.to_txt(f"{output_path}_with_timestamps.txt")

    print(f"\n[OK] Готово!")
    print(f"Созданы файлы:")
    print(f"  - {output_path}.json (детальная информация)")
    print(f"  - {output_path}.srt (субтитры)")
    print(f"  - {output_path}.vtt (субтитры)")
    print(f"  - {output_path}_with_timestamps.txt (текст с таймингами)")

    return result


def print_alignment_info(result):
    """Выводит информацию о выравнивании"""
    print("\n" + "="*50)
    print("Информация о синхронизации:")
    print("="*50)

    for segment in result.segments:
        print(f"\n[{segment.start:.2f}s - {segment.end:.2f}s]")
        print(f"  {segment.text}")

        # Выводим слова с таймингами
        if hasattr(segment, 'words'):
            for word in segment.words:
                print(f"    {word.word} [{word.start:.2f}s - {word.end:.2f}s]")


if __name__ == "__main__":
    # Пример использования
    if len(sys.argv) < 3:
        print("Использование:")
        print("  python align_text.py <аудиофайл> <текстовый_файл> [выходной_файл] [модель]")
        print("\nПример:")
        print("  python align_text.py song.mp3 lyrics.txt output")
        print("  python align_text.py song.mp3 lyrics.txt output large-v3")
        print("\nМодели (от быстрой к точной):")
        print("  tiny, base (по умолчанию), small, medium, large-v3")
        print("\nПоддерживаемые форматы аудио: mp3, wav, m4a, flac, ogg")
        sys.exit(1)

    audio_file = sys.argv[1]
    text_file = sys.argv[2]
    output_file = sys.argv[3] if len(sys.argv) > 3 else "output"
    model_size = sys.argv[4] if len(sys.argv) > 4 else "base"

    # Проверяем существование файлов
    if not Path(audio_file).exists():
        print(f"[ERROR] Ошибка: файл {audio_file} не найден")
        sys.exit(1)

    if not Path(text_file).exists():
        print(f"[ERROR] Ошибка: файл {text_file} не найден")
        sys.exit(1)

    # Выполняем синхронизацию
    result = align_text_with_audio(audio_file, text_file, output_file, language='ru', model_size=model_size)

    # Выводим детальную информацию
    print_alignment_info(result)

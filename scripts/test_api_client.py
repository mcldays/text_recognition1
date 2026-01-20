"""
Тестовый клиент для API
"""

import requests
import sys
from pathlib import Path


def test_api(audio_file: str, text_file: str, model_size: str = "base"):
    """Протестировать API с локальными файлами"""

    base_url = "http://localhost:8000"

    # 1. Проверка здоровья сервера
    print("1. Проверка сервера...")
    response = requests.get(f"{base_url}/health")
    print(f"   Статус: {response.json()}")

    # 2. Загрузка файлов
    print("\n2. Загрузка файлов и синхронизация...")
    print(f"   Аудио: {audio_file}")
    print(f"   Текст: {text_file}")
    print(f"   Модель: {model_size}")

    files = {
        'audio': open(audio_file, 'rb'),
        'text': open(text_file, 'rb')
    }

    data = {
        'model_size': model_size,
        'language': 'ru'
    }

    response = requests.post(
        f"{base_url}/align",
        files=files,
        data=data,
        timeout=300
    )

    if response.status_code != 200:
        print(f"\n[ERROR] Ошибка: {response.status_code}")
        print(response.json())
        return

    result = response.json()
    print(f"\n   Успешно!")
    print(f"   Task ID: {result['task_id']}")

    # 3. Скачивание результатов
    print("\n3. Скачивание результатов...")

    task_id = result['task_id']

    # Скачиваем SRT
    print("   Скачивание SRT...")
    srt_response = requests.get(f"{base_url}/download/{task_id}/srt")
    with open('api_test_output.srt', 'wb') as f:
        f.write(srt_response.content)
    print(f"   Сохранено: api_test_output.srt ({len(srt_response.content)} bytes)")

    # Скачиваем VTT
    print("   Скачивание VTT...")
    vtt_response = requests.get(f"{base_url}/download/{task_id}/vtt")
    with open('api_test_output.vtt', 'wb') as f:
        f.write(vtt_response.content)
    print(f"   Сохранено: api_test_output.vtt ({len(vtt_response.content)} bytes)")

    # Скачиваем JSON
    print("   Скачивание JSON...")
    json_response = requests.get(f"{base_url}/download/{task_id}/json")
    with open('api_test_output.json', 'wb') as f:
        f.write(json_response.content)
    print(f"   Сохранено: api_test_output.json ({len(json_response.content)} bytes)")

    print("\n[OK] Тест пройден успешно!")
    print("\nСозданные файлы:")
    print("  - api_test_output.srt")
    print("  - api_test_output.vtt")
    print("  - api_test_output.json")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование:")
        print("  python test_api_client.py <аудиофайл> <текстовый_файл> [модель]")
        print("\nПример:")
        print("  python test_api_client.py song.mp3 lyrics.txt base")
        sys.exit(1)

    audio_file = sys.argv[1]
    text_file = sys.argv[2]
    model_size = sys.argv[3] if len(sys.argv) > 3 else "base"

    if not Path(audio_file).exists():
        print(f"[ERROR] Файл не найден: {audio_file}")
        sys.exit(1)

    if not Path(text_file).exists():
        print(f"[ERROR] Файл не найден: {text_file}")
        sys.exit(1)

    try:
        test_api(audio_file, text_file, model_size)
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Не удалось подключиться к API")
        print("Убедитесь что сервер запущен: python api_server.py")
    except Exception as e:
        print(f"\n[ERROR] Ошибка: {e}")

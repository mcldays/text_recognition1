"""
FastAPI сервер для синхронизации текста с аудио
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import stable_whisper
import json
import os
import uuid
from pathlib import Path
from typing import Optional
import shutil

# Добавляем ffmpeg в PATH
FFMPEG_PATH = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
ffmpeg_dirs = list(FFMPEG_PATH.glob("Gyan.FFmpeg*/ffmpeg*/bin"))
if ffmpeg_dirs:
    os.environ["PATH"] = str(ffmpeg_dirs[0]) + os.pathsep + os.environ["PATH"]

app = FastAPI(
    title="Text-Audio Alignment API",
    description="API для синхронизации текста песен с аудио файлами",
    version="1.0.0"
)

# CORS для возможности обращения из браузера
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Папки для хранения файлов
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# Кэш загруженных моделей
models_cache = {}


def get_model(model_size: str):
    """Получить модель из кэша или загрузить новую"""
    if model_size not in models_cache:
        print(f"Загрузка модели {model_size}...")
        models_cache[model_size] = stable_whisper.load_model(model_size)
    return models_cache[model_size]


def cleanup_files(audio_path: Path, text_path: Path):
    """Удалить временные файлы"""
    try:
        if audio_path.exists():
            audio_path.unlink()
        if text_path.exists():
            text_path.unlink()
    except Exception as e:
        print(f"Ошибка при удалении файлов: {e}")


@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "message": "Text-Audio Alignment API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "align": "/align - Синхронизация текста с аудио",
            "health": "/health - Проверка работоспособности",
            "models": "/models - Список доступных моделей"
        }
    }


@app.get("/health")
async def health():
    """Проверка работоспособности сервера"""
    return {"status": "ok", "models_loaded": list(models_cache.keys())}


@app.get("/models")
async def list_models():
    """Список доступных моделей Whisper"""
    return {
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
                "default": True
            },
            {
                "name": "small",
                "size": "~460 MB",
                "speed": "средняя",
                "accuracy": "хорошая",
                "recommended": True
            },
            {
                "name": "medium",
                "size": "~1.5 GB",
                "speed": "медленная",
                "accuracy": "очень хорошая"
            },
            {
                "name": "large-v3",
                "size": "~3 GB",
                "speed": "очень медленная",
                "accuracy": "отличная"
            }
        ]
    }


@app.post("/align")
async def align_text_with_audio(
    background_tasks: BackgroundTasks,
    audio: UploadFile = File(..., description="Аудио файл (mp3, wav, m4a, flac, ogg)"),
    text: UploadFile = File(..., description="Текстовый файл с текстом песни (txt)"),
    model_size: str = Form("base", description="Размер модели Whisper"),
    language: str = Form("ru", description="Язык текста"),
):
    """
    Синхронизировать текст с аудио

    Загрузите аудио файл и текстовый файл с текстом песни.
    API вернет файлы с временными метками в разных форматах.
    """

    # Проверка расширений
    audio_ext = Path(audio.filename).suffix.lower()
    if audio_ext not in ['.mp3', '.wav', '.m4a', '.flac', '.ogg']:
        raise HTTPException(400, "Неподдерживаемый формат аудио. Используйте: mp3, wav, m4a, flac, ogg")

    if not text.filename.endswith('.txt'):
        raise HTTPException(400, "Текстовый файл должен быть в формате .txt")

    if model_size not in ['tiny', 'base', 'small', 'medium', 'large-v3']:
        raise HTTPException(400, f"Неподдерживаемая модель: {model_size}")

    # Создаем уникальный ID для задачи
    task_id = str(uuid.uuid4())

    # Сохраняем загруженные файлы
    audio_path = UPLOAD_DIR / f"{task_id}{audio_ext}"
    text_path = UPLOAD_DIR / f"{task_id}.txt"

    with open(audio_path, "wb") as f:
        shutil.copyfileobj(audio.file, f)

    with open(text_path, "wb") as f:
        shutil.copyfileobj(text.file, f)

    try:
        # Загружаем модель
        model = get_model(model_size)

        # Читаем текст
        with open(text_path, 'r', encoding='utf-8') as f:
            reference_text = f.read()

        # Выполняем выравнивание
        result = model.align(
            str(audio_path),
            reference_text,
            language=language,
            original_split=True,
            only_voice_freq=True
        )

        # Сохраняем результаты
        output_base = OUTPUT_DIR / task_id

        # JSON
        json_path = f"{output_base}.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(result.to_dict(), f, ensure_ascii=False, indent=2)

        # SRT
        srt_path = f"{output_base}.srt"
        result.to_srt_vtt(srt_path)

        # VTT
        vtt_path = f"{output_base}.vtt"
        result.to_srt_vtt(vtt_path, word_level=False)

        # TXT с таймингами
        txt_path = f"{output_base}_timestamps.txt"
        result.to_txt(txt_path)

        # Планируем удаление входных файлов
        background_tasks.add_task(cleanup_files, audio_path, text_path)

        return {
            "task_id": task_id,
            "status": "success",
            "message": "Синхронизация выполнена успешно",
            "files": {
                "json": f"/download/{task_id}.json",
                "srt": f"/download/{task_id}.srt",
                "vtt": f"/download/{task_id}.vtt",
                "txt": f"/download/{task_id}_timestamps.txt"
            },
            "download_all": f"/download/{task_id}/all"
        }

    except Exception as e:
        # Удаляем файлы при ошибке
        cleanup_files(audio_path, text_path)
        raise HTTPException(500, f"Ошибка при обработке: {str(e)}")


@app.get("/download/{task_id}/{file_type}")
async def download_file(task_id: str, file_type: str):
    """
    Скачать результат синхронизации

    file_type: json, srt, vtt, txt
    """

    if file_type == "txt":
        file_path = OUTPUT_DIR / f"{task_id}_timestamps.txt"
    else:
        file_path = OUTPUT_DIR / f"{task_id}.{file_type}"

    if not file_path.exists():
        raise HTTPException(404, "Файл не найден")

    return FileResponse(
        file_path,
        media_type="application/octet-stream",
        filename=file_path.name
    )


@app.get("/download/{task_id}/all")
async def download_all_files(task_id: str):
    """Скачать все файлы результата в виде JSON со ссылками"""

    files = {
        "json": OUTPUT_DIR / f"{task_id}.json",
        "srt": OUTPUT_DIR / f"{task_id}.srt",
        "vtt": OUTPUT_DIR / f"{task_id}.vtt",
        "txt": OUTPUT_DIR / f"{task_id}_timestamps.txt"
    }

    # Проверяем существование файлов
    available_files = {}
    for file_type, file_path in files.items():
        if file_path.exists():
            available_files[file_type] = f"/download/{task_id}/{file_type}"

    if not available_files:
        raise HTTPException(404, "Файлы не найдены")

    return {
        "task_id": task_id,
        "files": available_files
    }


if __name__ == "__main__":
    import uvicorn

    print("="*50)
    print("Text-Audio Alignment API Server")
    print("="*50)
    print("\nСервер запускается на http://localhost:8000")
    print("API документация: http://localhost:8000/docs")
    print("\nДля остановки нажмите Ctrl+C")
    print("="*50)

    uvicorn.run(app, host="0.0.0.0", port=8000)

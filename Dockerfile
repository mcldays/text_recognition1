# Симлинк на CPU версию по умолчанию
# Для CPU: docker build -f Dockerfile.cpu (или просто docker build .)
# Для CUDA: docker build -f Dockerfile.cuda

# Multi-stage build для уменьшения размера образа (CPU-only)
FROM python:3.11-slim as builder

# Устанавливаем системные зависимости только для сборки
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Создаем виртуальное окружение
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Копируем requirements
COPY requirements-docker.txt .

# Устанавливаем зависимости (CPU-only версии PyTorch)
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements-docker.txt

# Финальный stage - минимальный образ
FROM python:3.11-slim

# Устанавливаем только runtime зависимости
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Копируем виртуальное окружение из builder
COPY --from=builder /opt/venv /opt/venv

# Создаем рабочую директорию
WORKDIR /app

# Копируем только необходимые файлы
COPY scripts/ ./scripts/

# Создаем папки для загрузок и результатов
RUN mkdir -p uploads outputs

# Используем виртуальное окружение
ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

# Открываем порт 8000
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Запускаем API сервер
CMD ["python", "scripts/api_server.py"]

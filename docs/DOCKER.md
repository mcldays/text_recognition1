# Docker Deployment

## Quick Start

### CPU Version (Default, ~3 GB)
```bash
docker-compose up -d
```
API доступен на http://localhost:8000/docs

### CUDA Version (GPU, ~10 GB)
```bash
docker-compose -f docker-compose.cuda.yml up -d
```

**Требования:** NVIDIA GPU + [nvidia-docker](https://github.com/NVIDIA/nvidia-docker)

## Характеристики

| Версия | Размер | Скорость (песня 4 мин) | Требования |
|--------|--------|------------------------|------------|
| **CPU** | ~3 GB | 15 сек (base) / 45 сек (small) | Любой процессор |
| **CUDA** | ~10 GB | В 2-3x быстрее | NVIDIA GPU |

## Управление

```bash
# Запуск
docker-compose up -d

# Логи
docker-compose logs -f

# Остановка
docker-compose down

# Пересборка
docker-compose up -d --build

# Очистка
docker-compose down -v
docker system prune -a
```

## Настройка

### Изменить порт
В `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # вместо 8000:8000
```

### Увеличить память/CPU
В `docker-compose.yml`:
```yaml
deploy:
  resources:
    limits:
      cpus: '8'      # больше CPU
      memory: 8G     # больше RAM
```

## Структура файлов

```
uploads/   - загруженные файлы (авто-удаляются)
outputs/   - результаты выравнивания (сохраняются)
```

Папки монтируются как volumes для сохранения между перезапусками.

## Отладка

**Контейнер не запускается:**
```bash
docker-compose logs
```

**Порт занят:**
Измените порт в `docker-compose.yml` (см. выше)

**CUDA не работает:**
```bash
# Проверка GPU
nvidia-smi

# Проверка nvidia-docker
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

**Мало памяти:**
Используйте модель `base` вместо `small` или увеличьте `memory` в docker-compose

## Сборка без compose

### CPU
```bash
docker build -f Dockerfile.cpu -t text-audio-alignment:cpu .
docker run -d -p 8000:8000 --name alignment-api text-audio-alignment:cpu
```

### CUDA
```bash
docker build -f Dockerfile.cuda -t text-audio-alignment:cuda .
docker run -d --gpus all -p 8000:8000 --name alignment-api text-audio-alignment:cuda
```

## Оптимизация

CPU версия использует специальную сборку PyTorch без CUDA для уменьшения размера:
- Полная версия (CUDA): ~12 GB
- CPU версия: ~3 GB (экономия 75%)

Multi-stage build удаляет компиляторы из финального образа.

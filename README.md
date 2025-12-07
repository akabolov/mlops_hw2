# gRPC ML Service

Минимальный ML-сервис с gRPC интерфейсом, упакованный в Docker контейнер.

## Структура проекта

```
ml_grpc_service/
├── protos/
│   └── model.proto          # Описание gRPC API
├── server/
│   ├── __init__.py
│   ├── server.py            # gRPC сервер
│   ├── model_pb2.py         # Сгенерированный код
│   └── model_pb2_grpc.py    # Сгенерированный код
├── client/
│   ├── __init__.py
│   └── client.py            # gRPC клиент для тестирования
├── models/
│   ├── model.pkl            # Обученная ML модель
│   └── create_model.py      # Скрипт создания модели
├── requirements.txt         # Зависимости Python
├── Dockerfile              # Конфигурация Docker
├── .dockerignore           # Исключения для Docker
└── README.md               # Документация
```

## Быстрый старт

### Вариант 1: Запуск в Docker (рекомендуется)

```bash
# 1. Сборка Docker образа
docker build -t grpc-ml-service .

# 2. Запуск контейнера
docker run -p 50051:50051 grpc-ml-service

# 3. В другом терминале - проверка работы
# С помощью grpcurl:
grpcurl -plaintext localhost:50051 mlservice.v1.PredictionService.Health

# Или с помощью Python клиента:
python -m client.client
```

### Вариант 2: Локальный запуск (без Docker)

```bash
# 1. Установка зависимостей
pip install -r requirements.txt

# 2. Генерация proto (если не сгенерирован)
python -m grpc_tools.protoc -I./protos --python_out=./server --grpc_python_out=./server ./protos/model.proto

# 3. Создание модели (если нет model.pkl)
python models/create_model.py

# 4. Установка переменных окружения
export MODEL_PATH=./models/model.pkl
export MODEL_VERSION=v1.0.0
export PORT=50051

# 5. Запуск сервера
python -m server.server

# 6. В другом терминале - запуск клиента
python -m client.client
```

## API Endpoints

### Health Check

Проверка состояния сервиса.

**gRPC метод:** `mlservice.v1.PredictionService.Health`

**Запрос:** пустой

**Ответ:**
```json
{
  "status": "ok",
  "modelVersion": "v1.0.0"
}
```

**Пример с grpcurl:**
```bash
grpcurl -plaintext localhost:50051 mlservice.v1.PredictionService.Health
```

### Predict

Получение предсказания от модели.

**gRPC метод:** `mlservice.v1.PredictionService.Predict`

**Запрос:**
```json
{
  "features": [0.5, -0.2, 0.8, 0.1]
}
```

**Ответ:**
```json
{
  "prediction": "1",
  "confidence": 0.92,
  "modelVersion": "v1.0.0"
}
```

**Пример с grpcurl:**
```bash
grpcurl -plaintext -d '{"features": [0.5, -0.2, 0.8, 0.1]}' \
  localhost:50051 mlservice.v1.PredictionService.Predict
```

## Переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `PORT` | Порт gRPC сервера | `50051` |
| `MODEL_PATH` | Путь к файлу модели | `/app/models/model.pkl` |
| `MODEL_VERSION` | Версия модели | `v1.0.0` |

## Тестирование

### С помощью Python клиента

```bash
# Базовый тест
python -m client.client

# С указанием параметров
python -m client.client --host localhost --port 50051 --features 1.0 2.0 3.0 4.0
```

### С помощью grpcurl

Установка grpcurl:
- Linux: `sudo apt install grpcurl` или скачать с https://github.com/fullstorydev/grpcurl/releases
- macOS: `brew install grpcurl`
- Windows: скачать grpcurl.exe с GitHub releases

```bash
# Health check
grpcurl -plaintext localhost:50051 mlservice.v1.PredictionService.Health

# Predict
grpcurl -plaintext -d '{"features": [0.5, -0.2, 0.8, 0.1]}' \
  localhost:50051 mlservice.v1.PredictionService.Predict

# Список доступных сервисов
grpcurl -plaintext localhost:50051 list

# Описание сервиса
grpcurl -plaintext localhost:50051 describe mlservice.v1.PredictionService
```

## Docker команды

```bash
# Сборка образа
docker build -t grpc-ml-service .

# Запуск контейнера
docker run -p 50051:50051 grpc-ml-service

# Запуск в фоновом режиме
docker run -d -p 50051:50051 --name ml-service grpc-ml-service

# Просмотр логов
docker logs ml-service

# Остановка контейнера
docker stop ml-service

# Удаление контейнера
docker rm ml-service

# Запуск с переопределением переменных окружения
docker run -p 50051:50051 \
  -e MODEL_VERSION=v2.0.0 \
  grpc-ml-service
```

## Отладка

```bash
# Проверка запущенных контейнеров
docker ps

# Просмотр логов контейнера
docker logs <container_id>

# Вход в контейнер
docker exec -it <container_id> /bin/bash

# Проверка, что порт слушается
netstat -tlnp | grep 50051
```

## Модель

Используется логистическая регрессия (sklearn) для бинарной классификации.
- Входные данные: 4 числовых признака (float)
- Выход: класс (0 или 1) + вероятность (confidence)

Для создания новой модели:
```bash
python models/create_model.py
```

## Требования

- Python 3.11+
- Docker (для контейнеризации)
- grpcurl (опционально, для тестирования)

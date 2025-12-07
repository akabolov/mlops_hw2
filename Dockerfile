FROM python:3.11-slim

# Переменные окружения
ENV PORT=50051 \
    MODEL_PATH=/app/models/model.pkl \
    MODEL_VERSION=v1.0.0 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Рабочая директория
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем proto файлы и генерируем Python код
COPY protos/ ./protos/

# Копируем исходный код сервера
COPY server/ ./server/

# Копируем клиент (опционально, для тестирования)
COPY client/ ./client/

# Копируем модели
COPY models/model.pkl ./models/

# Генерируем gRPC код из proto (на случай если не сгенерирован)
RUN python -m grpc_tools.protoc \
    -I./protos \
    --python_out=./server \
    --grpc_python_out=./server \
    ./protos/model.proto

# Открываем порт
EXPOSE 50051

# Запуск сервера
CMD ["python", "-m", "server.server"]

"""
gRPC сервер для ML-модели.
Реализует методы Health и Predict.
"""
import os
import sys
import logging
from concurrent import futures

import grpc
from grpc_reflection.v1alpha import reflection
import numpy as np
import joblib

# Добавляем путь к сгенерированным файлам
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import model_pb2
import model_pb2_grpc

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PredictionServiceServicer(model_pb2_grpc.PredictionServiceServicer):
    """Реализация gRPC сервиса предсказаний."""
    
    def __init__(self):
        """Инициализация сервиса и загрузка модели."""
        self.model_path = os.environ.get('MODEL_PATH', '/app/models/model.pkl')
        self.model_version = os.environ.get('MODEL_VERSION', 'v1.0.0')
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Загрузка ML-модели из файла."""
        try:
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                logger.info(f"Модель успешно загружена: {self.model_path}")
            else:
                logger.warning(f"Файл модели не найден: {self.model_path}")
                logger.warning("Сервис будет работать в демо-режиме")
        except Exception as e:
            logger.error(f"Ошибка загрузки модели: {e}")
            self.model = None
    
    def Health(self, request, context):
        """
        Проверка состояния сервиса.
        
        Returns:
            HealthResponse: статус и версия модели
        """
        logger.info("Получен запрос Health")
        
        return model_pb2.HealthResponse(
            status="ok",
            model_version=self.model_version
        )
    
    def Predict(self, request, context):
        """
        Получение предсказания от модели.
        
        Args:
            request: PredictRequest с входными признаками
            
        Returns:
            PredictResponse: предсказание, уверенность и версия модели
        """
        logger.info(f"Получен запрос Predict с features: {list(request.features)}")
        
        features = list(request.features)
        
        # Валидация входных данных
        if not features:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details("Требуется передать хотя бы один признак (feature)")
            return model_pb2.PredictResponse()
        
        try:
            if self.model is not None:
                # Реальное предсказание
                features_array = np.array(features).reshape(1, -1)
                
                # Проверка количества признаков
                expected_features = self.model.n_features_in_
                if len(features) != expected_features:
                    context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                    context.set_details(
                        f"Ожидается {expected_features} признаков, получено {len(features)}"
                    )
                    return model_pb2.PredictResponse()
                
                prediction = self.model.predict(features_array)[0]
                probabilities = self.model.predict_proba(features_array)[0]
                confidence = float(max(probabilities))
                
                logger.info(f"Предсказание: {prediction}, уверенность: {confidence:.4f}")
                
                return model_pb2.PredictResponse(
                    prediction=str(prediction),
                    confidence=confidence,
                    model_version=self.model_version
                )
            else:
                # Демо-режим без модели
                logger.warning("Работа в демо-режиме (модель не загружена)")
                
                # Простое правило для демо
                demo_prediction = "1" if sum(features) > 0 else "0"
                demo_confidence = 0.75
                
                return model_pb2.PredictResponse(
                    prediction=demo_prediction,
                    confidence=demo_confidence,
                    model_version=self.model_version + "-demo"
                )
                
        except Exception as e:
            logger.error(f"Ошибка предсказания: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Внутренняя ошибка: {str(e)}")
            return model_pb2.PredictResponse()


def serve():
    """Запуск gRPC сервера."""
    port = os.environ.get('PORT', '50051')
    
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    model_pb2_grpc.add_PredictionServiceServicer_to_server(
        PredictionServiceServicer(), server
    )
    
    # Включаем gRPC reflection для grpcurl
    SERVICE_NAMES = (
        model_pb2.DESCRIPTOR.services_by_name['PredictionService'].full_name,
        reflection.SERVICE_NAME,
    )
    reflection.enable_server_reflection(SERVICE_NAMES, server)
    
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    
    logger.info(f"gRPC сервер запущен на порту {port}")
    logger.info(f"MODEL_PATH: {os.environ.get('MODEL_PATH', '/app/models/model.pkl')}")
    logger.info(f"MODEL_VERSION: {os.environ.get('MODEL_VERSION', 'v1.0.0')}")
    
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        logger.info("Остановка сервера...")
        server.stop(0)


if __name__ == '__main__':
    serve()

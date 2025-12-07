"""
gRPC клиент для тестирования ML-сервиса.
"""
import os
import sys
import argparse

import grpc

# Добавляем путь к сгенерированным файлам
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'server'))

import model_pb2
import model_pb2_grpc


class MLServiceClient:
    """Клиент для взаимодействия с ML gRPC сервисом."""
    
    def __init__(self, host='localhost', port=50051):
        """
        Инициализация клиента.
        
        Args:
            host: адрес сервера
            port: порт сервера
        """
        self.channel = grpc.insecure_channel(f'{host}:{port}')
        self.stub = model_pb2_grpc.PredictionServiceStub(self.channel)
        print(f"Подключение к серверу {host}:{port}")
    
    def health_check(self):
        """
        Проверка состояния сервиса.
        
        Returns:
            dict: статус и версия модели
        """
        try:
            request = model_pb2.HealthRequest()
            response = self.stub.Health(request)
            
            return {
                'status': response.status,
                'model_version': response.model_version
            }
        except grpc.RpcError as e:
            return {
                'error': str(e.details()),
                'code': e.code().name
            }
    
    def predict(self, features):
        """
        Получение предсказания от модели.
        
        Args:
            features: список признаков (float)
            
        Returns:
            dict: предсказание, уверенность и версия модели
        """
        try:
            request = model_pb2.PredictRequest(features=features)
            response = self.stub.Predict(request)
            
            return {
                'prediction': response.prediction,
                'confidence': response.confidence,
                'model_version': response.model_version
            }
        except grpc.RpcError as e:
            return {
                'error': str(e.details()),
                'code': e.code().name
            }
    
    def close(self):
        """Закрытие соединения."""
        self.channel.close()


def main():
    """Основная функция для тестирования клиента."""
    parser = argparse.ArgumentParser(description='gRPC ML Service Client')
    parser.add_argument('--host', default='localhost', help='Адрес сервера')
    parser.add_argument('--port', type=int, default=50051, help='Порт сервера')
    parser.add_argument('--features', type=float, nargs='+', 
                        default=[0.5, -0.2, 0.8, 0.1],
                        help='Признаки для предсказания')
    args = parser.parse_args()
    
    client = MLServiceClient(host=args.host, port=args.port)
    
    print("Тестирование gRPC ML Service")
    
    # Тест Health
    print("\n[1] Проверка /health:")
    health_result = client.health_check()
    print(f"    Результат: {health_result}")
    
    # Тест Predict
    print(f"\n[2] Проверка /predict с features={args.features}:")
    predict_result = client.predict(args.features)
    print(f"    Результат: {predict_result}")
    
    # Дополнительные тесты
    print("\n[3] Дополнительные тесты predict:")
    
    test_cases = [
        [1.0, 2.0, 3.0, 4.0],
        [-1.0, -2.0, -3.0, -4.0],
        [0.0, 0.0, 0.0, 0.0],
    ]
    
    for features in test_cases:
        result = client.predict(features)
        print(f"    features={features} -> {result}")
    
    # Тест с неверным количеством признаков
    print("\n[4] Тест с неверным количеством признаков:")
    result = client.predict([1.0, 2.0])  # Ожидается 4 признака
    print(f"    features=[1.0, 2.0] -> {result}")
    
    client.close()
    print("Тестирование завершено")


if __name__ == '__main__':
    main()

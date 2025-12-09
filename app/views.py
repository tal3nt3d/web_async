from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
import time
import random
import requests
from concurrent import futures
import math

MAIN_SERVICE_URL = "http://192.168.195.38:8080/api/v1"
AUTH_TOKEN = "secret123"

executor = futures.ThreadPoolExecutor(max_workers=5)

def calculate_device_amperage_single(amperage_application_id, device_id, dev_power, amount):
    """Асинхронное вычисление нагрузки одного устройства"""
    try:
        calculation_time = random.randint(5, 10)
        print(f"Начинаем расчёт для расчёта {amperage_application_id}, устройство {device_id} - расчёт займёт {calculation_time} секунд")
        time.sleep(calculation_time)

        if amount and amount > 0:
            amperage = (dev_power*1000/220)*amount
            success = True
            print(f"Расчёт выполнен: устройство {device_id}, нагрузка = {amperage} A")
        else:
            amperage = 0
            success = False
            print(f"Ошибка при расчёте: неправильное количество = {amount}")
        
        return {
            "amperage_application_id": amperage_application_id,
            "device_id": device_id,
            "amperage": amperage,
            "success": success,
            "calculation_time": calculation_time
        }
    except Exception as e:
        print(f"Ошибка при расчёте устройства {device_id}: {e}")
        return {
            "amperage_application_id": amperage_application_id,
            "device_id": device_id,
            "amperage": 0,
            "success": False,
            "error": str(e)
        }

def send_calculation_result(task):
    """Колбэк для отправки результата одного устройства в основной сервис"""
    try:
        result = task.result()
        print(f"Отправка результатов для расчёта {result['amperage_application_id']}, устройство {result['device_id']}: {result['amperage']} A")
        
        if result['success']:
            update_url = f"{MAIN_SERVICE_URL}/amperage_application/{result['amperage_application_id']}/device_amperage"
            
            payload = {
                "device_id": result["device_id"],
                "amperage": result["amperage"],
            }
            
            headers = {
                "Authorization": AUTH_TOKEN,
                "Content-Type": "application/json"
            }
            
            response = requests.put(update_url, json=payload, headers=headers, timeout=10)
            
            print(f"Ответ на обновление устройства {result['device_id']}: {response.status_code}")
            if response.status_code == 200:
                print(f"Успешно обновлена нагрузка для устройства {result['device_id']}")
            else:
                print(f"Ошибка в обновлении нагрузки для устройства {result['device_id']}: {response.text}")
        else:
            print(f"Расчёт не удался для устройства {result['device_id']}, не отправлен результат")
        
    except Exception as e:
        print(f"Ошибка в отправке расчёта: {e}")

@api_view(['POST'])
def calculate_amperage(request):
    required_fields = ["amperage_application_id", "device_id", "dev_power", "amount"]
    
    if all(field in request.data for field in required_fields):   
        amperage_application_id = request.data["amperage_application_id"]
        device_id = request.data["device_id"] 
        dev_power = request.data["dev_power"]
        amount = request.data["amount"]
        
        print(f"Получено одно устройство для расчёта: расчёт={amperage_application_id}, устройство={device_id}, мощность={dev_power}, количество={amount}")
        
        task = executor.submit(
            calculate_device_amperage_single, 
            amperage_application_id, 
            device_id, 
            dev_power,
            amount
        )
        task.add_done_callback(send_calculation_result)
        
        return Response(
            {
                "message": "Расчёт одного устройства начался", 
                "amperage_application_id": amperage_application_id,
                "device_id": device_id,
                "estimated_time": "5-10 секунд"
            },
            status=status.HTTP_202_ACCEPTED
        )
    
    return Response(
        {"error": "Не все поля были получены"}, 
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(['POST'])
def calculate_amperage_application_amperage(request):
    """Запуск расчета нагрузки для всех устройств в расчёте"""
    if "amperage_application_id" in request.data:   
        amperage_application_id = request.data["amperage_application_id"]
        
        print(f"Получен запрос на расчёт нагрузки для расчёта {amperage_application_id}")
        
        return Response(
            {
                "message": "Начат расчёт нагрузки", 
                "amperage_application_id": amperage_application_id,
            },
            status=status.HTTP_202_ACCEPTED
        )
    
    return Response(
        {"error": "amperage_application_id не получен"}, 
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(['GET'])
def health_check(request):
    """Проверка здоровья сервиса"""
    return Response({"status": "healthy", "service": "async-amperage-calculator"}, status=status.HTTP_200_OK)
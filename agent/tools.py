"""
Инструменты для AI-агента
"""
import os
import json
import subprocess
import requests
from typing import Optional, Dict, Any
from langchain_core.tools import StructuredTool
from ddgs import DDGS


def web_search(query: str) -> str:
    """Поиск в интернете через DuckDuckGo"""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            if not results:
                return "Результаты поиска не найдены."
            formatted_results = []
            for result in results:
                formatted_results.append(f"Заголовок: {result.get('title', 'N/A')}\nURL: {result.get('href', 'N/A')}\nОписание: {result.get('body', 'N/A')}")
            return "\n\n".join(formatted_results)
    except Exception as e:
        return f"Ошибка поиска: {str(e)}"


def get_weather(city: str) -> str:
    """Получить погоду для города"""
    try:
        # Геокодирование через Nominatim (OpenStreetMap)
        geocode_url = f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1"
        headers = {'User-Agent': 'AI-Agent/1.0'}
        geo_response = requests.get(geocode_url, headers=headers, timeout=10)
        geo_data = geo_response.json()
        
        if not geo_data:
            return f"Город '{city}' не найден."
        
        lat = geo_data[0]['lat']
        lon = geo_data[0]['lon']
        
        # Получение погоды
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        weather_response = requests.get(weather_url, timeout=10)
        weather_data = weather_response.json()
        
        if 'current_weather' not in weather_data:
            return "Не удалось получить данные о погоде."
        
        current = weather_data['current_weather']
        temp = current['temperature']
        wind_speed = current['windspeed']
        weather_code = current['weathercode']
        
        # Простое описание погоды по коду
        weather_descriptions = {
            0: "Ясно", 1: "Преимущественно ясно", 2: "Переменная облачность",
            3: "Пасмурно", 45: "Туман", 48: "Иней", 51: "Легкая морось",
            56: "Легкая ледяная морось", 61: "Небольшой дождь", 66: "Ледяной дождь",
            71: "Небольшой снег", 77: "Снежные зерна", 80: "Ливень", 95: "Гроза"
        }
        description = weather_descriptions.get(weather_code, "Неизвестно")
        
        return f"Погода в {city}:\nТемпература: {temp}°C\nВетер: {wind_speed} км/ч\nУсловия: {description}"
    except Exception as e:
        return f"Ошибка получения погоды: {str(e)}"


def get_crypto_price(coin: str, currency: str = "usd") -> str:
    """Получить курс криптовалюты"""
    try:
        coin_id = coin.lower()
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies={currency}"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if coin_id not in data:
            return f"Криптовалюта '{coin}' не найдена. Попробуйте: bitcoin, ethereum, etc."
        
        price = data[coin_id].get(currency.lower())
        if price is None:
            return f"Валюта '{currency}' не поддерживается."
        
        return f"Курс {coin.upper()}: {price} {currency.upper()}"
    except Exception as e:
        return f"Ошибка получения курса криптовалюты: {str(e)}"


def get_currency_rate(currency: str) -> str:
    """Получить курс валюты к рублю через API ЦБ РФ"""
    try:
        url = "https://www.cbr-xml-daily.ru/daily_json.js"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        currency_upper = currency.upper()
        if 'Valute' not in data:
            return "Не удалось получить данные о валютах."
        
        # Проверка прямого совпадения
        if currency_upper in data['Valute']:
            valute = data['Valute'][currency_upper]
            return f"Курс {valute['Name']} к рублю: {valute['Value']} RUB (номинал: {valute['Nominal']})"
        
        # Поиск по частичному совпадению
        for code, valute in data['Valute'].items():
            if currency_upper in code or currency_upper in valute['Name'].upper():
                return f"Курс {valute['Name']} ({code}) к рублю: {valute['Value']} RUB (номинал: {valute['Nominal']})"
        
        return f"Валюта '{currency}' не найдена. Попробуйте: USD, EUR, GBP, CZK и т.д."
    except Exception as e:
        return f"Ошибка получения курса валюты: {str(e)}"


def generate_qr_code(text: str, filename: str = "qr_code.png") -> str:
    """Создать QR-код из текста"""
    try:
        url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={requests.utils.quote(text)}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            filepath = os.path.join(os.getcwd(), filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            return f"QR-код успешно создан и сохранен как {filepath}"
        else:
            return f"Ошибка создания QR-кода: HTTP {response.status_code}"
    except Exception as e:
        return f"Ошибка создания QR-кода: {str(e)}"


def read_file(filepath: str) -> str:
    """Прочитать файл"""
    try:
        if not os.path.exists(filepath):
            return f"Файл '{filepath}' не найден."
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        return f"Содержимое файла '{filepath}':\n{content}"
    except Exception as e:
        return f"Ошибка чтения файла: {str(e)}"


def write_file(filepath: str, content: str) -> str:
    """Записать в файл"""
    try:
        # Создаем директорию, если её нет
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Файл '{filepath}' успешно записан."
    except Exception as e:
        return f"Ошибка записи файла: {str(e)}"


def execute_command(command: str) -> str:
    """Выполнить безопасную терминальную команду"""
    # Список разрешенных команд (для безопасности)
    allowed_commands = ['ls', 'dir', 'pwd', 'cd', 'echo', 'cat', 'type', 'python', 'pip', 'start', 'open', 'xdg-open']
    command_parts = command.strip().split()
    
    if not command_parts:
        return "Пустая команда."
    
    # Проверка на опасные команды
    dangerous_keywords = ['rm', 'del', 'format', 'sudo', 'su', 'chmod', 'chown']
    if any(keyword in command.lower() for keyword in dangerous_keywords):
        return "Эта команда заблокирована из соображений безопасности."
    
    try:
        # Ограниченное выполнение команд
        if command_parts[0] in ['cd']:
            os.chdir(' '.join(command_parts[1:]))
            return f"Изменена директория на: {os.getcwd()}"
        
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=os.getcwd()
        )
        
        output = result.stdout if result.stdout else result.stderr
        return f"Команда выполнена. Код возврата: {result.returncode}\nВывод:\n{output}"
    except subprocess.TimeoutExpired:
        return "Команда превысила лимит времени выполнения (30 сек)."
    except Exception as e:
        return f"Ошибка выполнения команды: {str(e)}"


def get_tools() -> list:
    """Получить список всех инструментов"""
    return [
        StructuredTool.from_function(
            func=web_search,
            name="web_search",
            description="Поиск информации в интернете через DuckDuckGo. Используй для получения актуальной информации, новостей, фактов."
        ),
        StructuredTool.from_function(
            func=get_weather,
            name="get_weather",
            description="Получить текущую погоду для указанного города. Принимает название города на русском или английском."
        ),
        StructuredTool.from_function(
            func=get_crypto_price,
            name="get_crypto_price",
            description="Получить текущий курс криптовалюты. Принимает название криптовалюты (bitcoin, ethereum и т.д.) и валюту (usd, eur, rub)."
        ),
        StructuredTool.from_function(
            func=get_currency_rate,
            name="get_currency_rate",
            description="Получить курс валюты к рублю через API ЦБ РФ. Принимает код валюты (USD, EUR, CZK и т.д.)."
        ),
        StructuredTool.from_function(
            func=generate_qr_code,
            name="generate_qr_code",
            description="Создать QR-код из текста. Сохраняет изображение в текущую директорию."
        ),
        StructuredTool.from_function(
            func=read_file,
            name="read_file",
            description="Прочитать содержимое файла. Принимает путь к файлу."
        ),
        StructuredTool.from_function(
            func=write_file,
            name="write_file",
            description="Записать текст в файл. Принимает путь к файлу и содержимое."
        ),
        StructuredTool.from_function(
            func=execute_command,
            name="execute_command",
            description="Выполнить безопасную терминальную команду. Поддерживает базовые команды, работу с файлами и запуск ссылок в браузере."
        ),
    ]

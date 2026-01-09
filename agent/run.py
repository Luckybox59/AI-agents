"""
CLI интерфейс для запуска AI-агента
"""
import os
import sys
from dotenv import load_dotenv

# Добавляем текущую директорию в путь для импорта
sys.path.insert(0, os.path.dirname(__file__))
from agent import AIAgent


def main():
    """Главная функция запуска агента"""
    # Загрузка переменных окружения
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    load_dotenv(env_path)
    
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("ОШИБКА: Не найден OPENAI_API_KEY в файле .env")
        print("Создайте файл agent/.env и добавьте туда:")
        print("OPENAI_API_KEY=your_api_key_here")
        sys.exit(1)
    
    # Инициализация агента
    print("=" * 60)
    print("🤖 AI-Агент запущен!")
    print("=" * 60)
    print("\nДоступные возможности:")
    print("  • Поиск в интернете")
    print("  • Получение погоды")
    print("  • Курс криптовалют")
    print("  • Курс валют к рублю")
    print("  • Генерация QR-кодов")
    print("  • Работа с файлами")
    print("  • Выполнение команд")
    print("\nВведите 'exit' или 'quit' для выхода")
    print("=" * 60)
    print()
    
    try:
        agent = AIAgent(api_key=api_key, model="gpt-3.5-turbo")
    except Exception as e:
        print(f"ОШИБКА инициализации агента: {e}")
        sys.exit(1)
    
    # Основной цикл взаимодействия
    while True:
        try:
            user_input = input("\n👤 Вы: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit', 'выход']:
                print("\n👋 До свидания!")
                break
            
            print("\n🤖 Агент думает...\n")
            response = agent.process(user_input)
            print(f"\n🤖 Агент: {response}")
            
        except KeyboardInterrupt:
            print("\n\n👋 До свидания!")
            break
        except Exception as e:
            print(f"\n❌ Ошибка: {e}")


if __name__ == "__main__":
    main()

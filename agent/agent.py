"""
Логика AI-агента с использованием LangChain
"""
import os
import json
from typing import Optional, List
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage, SystemMessage
from langchain_core.chat_history import InMemoryChatMessageHistory
try:
    from .tools import get_tools
except ImportError:
    from tools import get_tools


class SimpleMemory:
    """Простая реализация памяти для агента"""
    def __init__(self):
        self.chat_memory = InMemoryChatMessageHistory()

    @property
    def messages(self):
        return self.chat_memory.messages


class AIAgent:
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        """Инициализация агента"""
        self.llm = ChatOpenAI(
            temperature=0,
            api_key=api_key,
            model=model,
            base_url="https://gptunnel.ru/v1"
        )
        self.tools = get_tools()
        self.memory_file = os.path.join(os.path.dirname(__file__), "memory.json")
        self.memory = SimpleMemory()
        self.system_prompt = "Ты полезный AI-агент. Используй доступные инструменты для выполнения задач пользователя."

        # Загрузка истории из файла
        self._load_memory()

        # Создание агента через новый API LangChain 1.2+
        try:
            self.agent = create_agent(
                model=self.llm,
                tools=self.tools,
                system_prompt=self.system_prompt
            )
        except Exception as e:
            print(f"Предупреждение: не удалось создать агента: {e}")
            self.agent = None
    
    def _load_memory(self):
        """Загрузить историю диалога из файла"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if 'history' in data:
                        for msg in data['history']:
                            if msg['type'] == 'human':
                                self.memory.chat_memory.add_message(HumanMessage(content=msg['content']))
                            elif msg['type'] == 'ai':
                                self.memory.chat_memory.add_message(AIMessage(content=msg['content']))
            except Exception as e:
                print(f"Ошибка загрузки памяти: {e}")
    
    def _save_memory(self):
        """Сохранить историю диалога в файл"""
        try:
            history = []
            for msg in self.memory.chat_memory.messages:
                if isinstance(msg, HumanMessage):
                    history.append({'type': 'human', 'content': msg.content})
                elif isinstance(msg, AIMessage):
                    history.append({'type': 'ai', 'content': msg.content})
            
            data = {
                'history': history,
                'summary': f"Последний диалог: {len(history)} сообщений"
            }
            
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения памяти: {e}")
    
    def process(self, query: str) -> str:
        """Обработать запрос пользователя"""
        try:
            if self.agent is None:
                return "Ошибка: агент не инициализирован"

            # Получаем историю из памяти
            chat_history = self.memory.messages

            # Создаем сообщения для агента
            messages = [SystemMessage(content=self.system_prompt)] + chat_history + [HumanMessage(content=query)]

            # Выполнение запроса через агента
            response = self.agent.invoke({"messages": messages})

            # Получаем последнее сообщение AI
            ai_messages = [msg for msg in response["messages"] if isinstance(msg, AIMessage)]
            if ai_messages:
                result = ai_messages[-1].content
            else:
                result = "Не удалось получить ответ от агента"

            # Сохраняем в память
            self.memory.chat_memory.add_message(HumanMessage(content=query))
            self.memory.chat_memory.add_message(AIMessage(content=result))

            # Сохранение памяти после каждого запроса
            self._save_memory()

            return result
        except Exception as e:
            error_msg = f"Ошибка обработки запроса: {str(e)}"
            print(error_msg)
            return error_msg

import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from prompts import get_system_prompt
from tools import AVAILABLE_TOOLS

# Загружаем переменные окружения из файла .env
load_dotenv()

# Инициализация клиента OpenAI
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

class AutonomousAgent:
    def __init__(self, goal):
        self.goal = goal
        self.history = [] # Будет хранить историю взаимодействия
        self.system_prompt = get_system_prompt()

    def run(self, max_iterations=10):
        """Основной цикл работы агента."""
        print(f"🎯 ЦЕЛЬ АГЕНТА: {self.goal}\n" + "="*50)

        for i in range(max_iterations):
            print(f"\n--- ИТЕРАЦИЯ {i+1} ---\n")
            # Формируем промпт для LLM, включая историю
            messages=[
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": f"Цель: {self.goal}\n\nИстория взаимодействия: \n{self._format_history()}"
                }
            ]

            # Вызов LLM

            response = client.chat.completions.create(
                model="meta-llama/llama-3.3-70b-instruct:free",
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.7
            )

            # Получаем ответ в формате JSON
            try:
                llm_output = json.loads(response.choices[0].message.content)
                thought = llm_output.get("thought", "")
                action = llm_output.get("action", "")
            except (json.JSONDecodeError, AttributeError) as e:
                print(f"❌ Ошибка парсинга ответа LLM: {e}")
                print(f"Ответ LLM: {response.choices[0].message.content}")
                #  Даем агенту шанс исправиться
                observation = "Ошибка: твой ответ не был валидным JSON. Пожалуйста, строго следуй формату."
                self.history.append({"observation": observation})
                continue

            print(f"🤔 МЫСЛЬ: {thought}")
            print(f"🎬 ДЕЙСТВИЕ: {json.dumps(action, indent=2, ensure_ascii=False)}")

            # Добавляем мысль и действие в историю
            self.history.append({"thought": thought, "action": action})

            # Проверяем, не хочет ли агент завершить работу
            if action.get("tool_name") == "finish":
                print("\n" + "="*50)
                print(f"✅ АГЕНТ ЗАВЕРШИЛ РАБОТУ.")
                print(f"Ответ: {action.get('args', {}).get('answer')}")
                break

            # Выполнение действия
            observation = self._execute_action(action)
            print(f"👀 НАБЛЮДЕНИЕ: {observation}\n")

            # Добавляем наблюдение в историю
            self.history.append({"observation": observation})

        else:
            print("\n" + "="*50)
            print("⚠ АГЕНТ ДОСТИГ ЛИМИТА ИТЕРАЦИЙ.")

    def _execute_action(self, action):
        """Выполнение действия."""
        tool_name = action.get("tool_name")
        args = action.get("args", {})

        if tool_name not in AVAILABLE_TOOLS:
            return f"Ошибка: Неизвестный инструмент '{tool_name}'. Доступные инструменты: {list(AVAILABLE_TOOLS.keys())}"

        try:
            tool_function = AVAILABLE_TOOLS[tool_name]
            # Важно: передаем аргументы как kwargs
            return tool_function(**args)
        except TypeError as e:
            return f"Ошибка: Неверные аргументы для инструмента '{tool_name}'. {e}"
        except Exception as e:
            return f"Ошибка выполнения инструмента '{tool_name}': {e}"
        
    def _format_history(self) -> str:
        """Форматирование истории выполнения действий."""
        if not self.history:
            return "Пока не было сделано ни одного шага."
        
        formatted_history = ""
        # Собираем историю в пары "Действие-Наблюдение"
        for i,item in enumerate(self.history):
            if "action" in item:
                formatted_history += f"Шаг {i//2 + 1}:\n"
                formatted_history += f"Мысль: {item.get('thought','N/A')}\n"
                formatted_history += f"Действие: {json.dumps(item.get('action'), indent=2, ensure_ascii=False)}\n"
            elif "observation" in item:
                formatted_history += f"Наблюдение: {item.get('observation')}\n"
        
        return formatted_history

if __name__ == "__main__":
    agent_goal = """
Проанализировать текущее состояние рынка автономных ИИ-агентов на 2025 год. Выделить 3 ключевых фреймворка, их основные преимущества
и сохранить результат в файл 'ai_agents_market__2025.txt'
"""
    agent = AutonomousAgent(goal=agent_goal)
    agent.run()
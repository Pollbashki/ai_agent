import os
from openai import OpenAI
from dotenv import load_dotenv
import json

# Импортируем наши "инструменты" и промпт
from tools import search_web
from system_prompt import SYSTEM_PROMPT

# --- Настройка ---
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENROUTER_API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENAI_API_KEY
)

MODEL_NAME = "openai/gpt-3.5-turbo"  # Более стабильная модель

# --- Основной цикл агента ---
def run_agent(user_request: str):
    print(f"🚀 Агент запущен с задачей: {user_request}\n")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_request}
    ]

    available_tools = {
        "search_web": search_web
    }

    turn_count = 1
    max_turns = 10

    while turn_count <= max_turns:
        print(f"--- 🔄 Ход {turn_count} ---")

        # 1. Отправляем запрос в LLM
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                response_format={"type": "json_object"}
            )
            response_message = response.choices[0].message
            messages.append(response_message)
        except Exception as e:
            print(f"❌ Ошибка API: {e}")
            break

        # 2. Парсим JSON ответа
        try:
            parsed_response = json.loads(response_message.content)
            thought = parsed_response.get("thought")
            action = parsed_response.get("action")
        except (json.JSONDecodeError, AttributeError) as e:
            print(f"❌ Ошибка парсинга ответа LLM: {e}")
            print(f"Полученный ответ: {response_message.content}")
            break

        print(f"🤔 Мысль: {thought}")

        # 3. Выполняем действие
        if action:
            tool_name = action.get("tool_name")
            tool_params = action.get("parameters")  # Исправлено: "parameters", а не "params"

            if tool_name == "finish_task":
                final_answer = tool_params.get("final_answer")
                print("\n✅ Агент завершил работу.")
                print("--- Итоговый ответ ---")
                print(final_answer)  # Исправлено: print(), а не tool_name()
                break

            if tool_name in available_tools:  # Исправлено: убраны лишние скобки
                tool_function = available_tools[tool_name]
                try:
                    observation = tool_function(**tool_params)
                    messages.append({
                        "role": "tool",
                        "content": f"Observation: {observation}",
                        "name": tool_name
                    })
                    print(f"🔧 Результат: {observation[:100]}...")
                except Exception as e:
                    print(f"❌ Ошибка вызова инструмента {tool_name}: {e}")
                    messages.append({
                        "role": "tool",
                        "content": f"Error: Tool {tool_name} failed with error: {e}",
                        "name": tool_name
                    })
            else:
                print(f"⚠ Неизвестный инструмент: {tool_name}")
                messages.append({
                    "role": "tool",
                    "content": f"Error: Unknown tool '{tool_name}'.",
                    "name": tool_name
                })
        else:
            print("❌ В ответе LLM отсутствует 'action'.")
            break

        turn_count += 1
        print("-" * 20)

    if turn_count > max_turns:
        print("\n⚠ Достигнут лимит ходов. Агент остановлен.")

if __name__ == "__main__":
    USER_GOAL = """
    Провести исследование и выяснить, какие три фреймворка для
    создания ИИ-агентов на Python являются самыми популярными в 2025 году.
    Для каждого фреймворка нужно кратко описать его ключевые особенности, плюсы и минусы.
    """
    run_agent(USER_GOAL)
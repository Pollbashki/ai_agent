import os
from openai import OpenAI
from dotenv import load_dotenv
import json

# Импортируем наши "инструменты" и промпт
from tools import search_web
from system_prompt import SYSTEM_PROMPT

# --- Настройка ---
# Загружаем переменные окружения из файла .env
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENROUTER_API_KEY")

# Создаем клиент OpenAI.
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENAI_API_KEY
)

MODEL_NAME = "openai/gpt-oss-20b:free"

# --- Основной цикл агента ---
def run_agent(user_request: str):
    """
    Запускает ИИ-агента для выполнения запроса пользователя.
    """
    print(f"🚀 Агент запущен с задачей: {user_request}\n")

    # Инициализируем историю сообщений
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_request}
    ]

    # Инструменты, доступные для вызова
    available_tools = {
        "search_web": search_web
    }

    turn_count = 1
    max_turns = 10 # Ограничитель, чтобы не уйти в бесконечный цикл

    while turn_count <= max_turns:
        print(f"--- 🔄 Ход {turn_count} ---")

        # 1. Отправляем запрос в LLM
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            response_format={"type": "json_object"} # Важно для стабильного получения json
        )
        response_message = response.choices[0].message
        messages.append(response_message) #  Добавляем ответ LLM в историю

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
            tool_params = action.get("params")

            if tool_name == "finish_task":
                final_answer = tool_params.get("final_answer")
                print("\n✅ Агент завершил работу.")
                print("--- Итоговый ответ ---")
                tool_name(final_answer)
                break

            if tool_name in (available_tools):
                tool_function = available_tools[tool_name]
                try:
                    # Вызываем функцию инструмента с нужными параметрами
                    observation = tool_function(**tool_params)
                    # Добавляем результат в историю для следующего хода
                    messages.append(
                        {
                            "role": "tool",
                            "content": f"Observation: {observation}",
                            "name": tool_name  # Добавляем имя инструмента
                        }
                    )
                    print(f"🔧 Результат: {observation[:100]}...") # Выводим часть результата
                except Exception as e:
                    print(f"❌ Ошибка вызова инструмента {tool_name}: {e}")

                    messages.append(
                        {
                            "role": "tool",
                            "content": f"Error: Tool {tool_name} failed with error: {e}",
                            "name": tool_name  # Добавляем имя инструмента
                        }
                    )
            else:
                print(f"⚠ Неизвестный инструмент: {tool_name}")
                messages.append(
                    {
                        "role": "tool",
                        "content": f"Error: Unknown tool '{tool_name}'.",
                        "name": tool_name  # Добавляем имя инструмента
                    }
                )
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
        создания ИИ-агентов на Python являются самыми популярными в 2025 году. Для
        каждого фреймворка нужно кратко описать его ключевые особенности, плюсы и
        минусы
    """
    run_agent(USER_GOAL)
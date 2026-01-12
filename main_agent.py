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

MODEL_NAME = "openai/gpt-oss-20b:free"  # Используем стабильную модель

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
        print(f"\n--- 🔄 Ход {turn_count} ---")
        
        # ДЛЯ ОТЛАДКИ: выводим промпт, который отправляется
        if turn_count == 1:
            print("📤 Отправляемый промпт (первые 500 символов):")
            print(messages[0]["content"][:500] + "...")
            print("-" * 40)

        # 1. Отправляем запрос в LLM
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.1,  # Низкая температура для стабильности
                max_tokens=500
            )
            response_message = response.choices[0].message
            print(f"📥 Получен ответ от LLM (длина: {len(response_message.content)} символов)")
            
            # ВАЖНО: Проверяем, не пустой ли ответ
            if not response_message.content or response_message.content.strip() == "":
                print("⚠️ LLM вернула пустой ответ!")
                messages.append({
                    "role": "system",
                    "content": "Твой предыдущий ответ был пустым. Пожалуйста, ответь в формате JSON как указано в инструкциях."
                })
                turn_count += 1
                continue
                
            messages.append(response_message)
            
        except Exception as e:
            print(f"❌ Ошибка API: {e}")
            break

        # 2. Парсим JSON ответа с расширенной отладкой
        print(f"📋 Сырой ответ LLM: {response_message.content[:200]}...")
        
        try:
            # Убираем возможные markdown-обрамления ```json ... ```
            content = response_message.content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            parsed_response = json.loads(content)
            
            # Проверяем обязательные поля
            if "thought" not in parsed_response or "action" not in parsed_response:
                print("⚠️ В ответе отсутствуют обязательные поля 'thought' или 'action'")
                print(f"Полный ответ: {parsed_response}")
                
                # Добавляем исправляющее сообщение
                messages.append({
                    "role": "system",
                    "content": "Твой ответ должен содержать оба поля: 'thought' и 'action'. Пожалуйста, исправь."
                })
                turn_count += 1
                continue
                
            thought = parsed_response.get("thought")
            action = parsed_response.get("action")
            
        except json.JSONDecodeError as e:
            print(f"❌ Ошибка парсинга JSON: {e}")
            print(f"💾 Полный полученный ответ: '{response_message.content}'")
            
            # Добавляем сообщение об ошибке в историю
            messages.append({
                "role": "system",
                "content": f"Твой ответ не является валидным JSON. Ошибка: {str(e)}. Пожалуйста, ответь строго в формате JSON как в примере."
            })
            turn_count += 1
            continue
            
        except AttributeError as e:
            print(f"❌ Ошибка атрибута: {e}")
            turn_count += 1
            continue

        print(f"🤔 Мысль: {thought}")

        # 3. Выполняем действие
        if action:
            if not isinstance(action, dict):
                print(f"⚠️ 'action' не является словарем: {action}")
                messages.append({
                    "role": "system", 
                    "content": "Поле 'action' должно быть словарем с ключами 'tool_name' и 'parameters'."
                })
                turn_count += 1
                continue
                
            tool_name = action.get("tool_name")
            tool_params = action.get("parameters")
            
            # Проверяем tool_name
            if not tool_name:
                print("⚠️ Не указано tool_name в action")
                messages.append({
                    "role": "system",
                    "content": "В поле 'action' отсутствует 'tool_name'."
                })
                turn_count += 1
                continue

            if tool_name == "finish_task":
                if tool_params and "final_answer" in tool_params:
                    final_answer = tool_params.get("final_answer")
                    print("\n✅ Агент завершил работу.")
                    print("📋 --- Итоговый ответ ---")
                    print(final_answer)
                    return  # Выходим из функции
                else:
                    print("⚠️ finish_task вызван без final_answer")
                    messages.append({
                        "role": "system",
                        "content": "При использовании finish_task укажи 'final_answer' в parameters."
                    })
                    turn_count += 1
                    continue

            if tool_name in available_tools:
                tool_function = available_tools[tool_name]
                try:
                    # Если tool_params нет или None, передаем пустой словарь
                    params = tool_params if tool_params else {}
                    observation = tool_function(**params)
                    
                    messages.append({
                        "role": "tool",
                        "content": f"Observation: {observation}",
                        "name": tool_name
                    })
                    
                    print(f"🔧 Результат инструмента '{tool_name}': {observation[:150]}...")
                    
                except TypeError as e:
                    error_msg = f"Ошибка аргументов для {tool_name}: {e}. Ожидаемые аргументы: {tool_function.__doc__}"
                    print(f"❌ {error_msg}")
                    
                    messages.append({
                        "role": "tool",
                        "content": f"Error: {error_msg}",
                        "name": tool_name
                    })
                    
                except Exception as e:
                    error_msg = f"Ошибка выполнения {tool_name}: {e}"
                    print(f"❌ {error_msg}")
                    
                    messages.append({
                        "role": "tool", 
                        "content": f"Error: {error_msg}",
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
            messages.append({
                "role": "system",
                "content": "Твой ответ должен содержать поле 'action'."
            })
            turn_count += 1
            continue

        turn_count += 1

    if turn_count > max_turns:
        print("\n⚠ Достигнут лимит ходов. Агент остановлен.")

if __name__ == "__main__":
    USER_GOAL = "Провести исследование и выяснить, какие три фреймворка для создания ИИ-агентов на Python являются самыми популярными в 2025 году."
    run_agent(USER_GOAL)
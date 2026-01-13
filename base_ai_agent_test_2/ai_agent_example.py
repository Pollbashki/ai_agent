import json
from .tools.google_search import google_search
from .tools.read_file import read_file
from .tools.safe_calculator import safe_calculator
import sys
import os

# Добавляем путь к системному промпту
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from system_prompt import SYSTEM_PROMPT

# "Реестр" наших инструментов, чтобы легко вызывать их по имени
tool_registry = {
    "google_search": google_search,
    "read_file": read_file,
    "safe_calculator": safe_calculator,
}

def run_agent_loop(user_goal: str):
    """
    Запускает основной цикл работы агента.
    :param user_goal: Цель пользователя.
    """

    # Здесь должен быть ваш код для вызова LLM (например, через API OpenAI)
    def call_llm(prompt: str) -> str:
        # ЗАГЛУШКА: В реальном коде здесь будет вызов API
        # response = openai.ChatCompletion.create(...)
        # return response.choices[0].message.content
        print("--- ОТПРАВЛЕНО В LLM ---\n", prompt)
        # Имитируем ответ LLM для примера
        if "Сколько будет 2*2" in prompt:
            return '''{
    "thought": "Пользователь задал математический вопрос. Я не должен считать в уме, а должен использовать инструмент калькулятор для вычисления.",
    "action": {
        "tool_name": "safe_calculator",
        "arguments": {
            "expression": "2*2"
        }
    }
}'''
        # ... другие имитации ответов
        else:
            return '''{
    "thought": "Я не знаю, как выполнить эту задачу, и у меня нет инструментов для выполнения.",
    "final_answer": "Я не могу выполнить ваш запрос."
}'''
        
    history = f"Цель пользователя: {user_goal}"
    max_turns = 5 # Ограничение, чтобы агент не ушел в бесконечный цикл

    for i in range(max_turns):
        print(f"\n--- ИТЕРАЦИЯ {i+1} ---")

        prompt_for_llm = f"{SYSTEM_PROMPT}\n\nИстория диалога и действий:\n{history}"

        llm_output_str = call_llm(prompt_for_llm)

        # Извлекаем JSON из ответа LLM (он может быть в блоке ```json ...```)
        try:
            # Убираем "обертку" для JSON
            json_str = llm_output_str.strip().lstrip("```json").rstrip("```").strip()
            llm_response = json.loads(json_str)
        except json.JSONDecodeError:
            print("Ошибка декодирования JSON ответа LLM")
            history += "\nСистемная ошибка: не удалось распознать твой ответ."
            continue

        print("--- ОТВЕТ LLM ---\n", json.dumps(llm_response, indent=2, ensure_ascii=False))

        if "action" in llm_response:
            action = llm_response["action"]
            tool_name = action["tool_name"]
            arguments = action["arguments"]

            if tool_name in tool_registry:
                tool_function = tool_registry[tool_name]
                # Вызываем инструмент и получаем результат
                observation = tool_function(**arguments)
                print(f"---РЕЗУЛЬТАТ ИНСТРУМЕНТА {tool_name}---\n", observation)
                history += f"\nМысль: {llm_response['thought']}\nДействие: Вызов {tool_name} с аргументами {arguments}\nНаблюдение: {observation}"
            else:
                history += f"\nНаблюдение: Ошибка, ты попытался вызвать неизвестный инструмент '{tool_name}'"
        
        elif "final_answer" in llm_response:
            print("\n--- ФИНАЛЬНЫЙ ОТВЕТ АГЕНТА ---")
            print(llm_response["final_answer"])
            return
        
    print("\nАгент достиг максимального числа итераций.")
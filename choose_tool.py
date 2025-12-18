import os
from openai import OpenAI
from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env
load_dotenv()

# Создаем клиент OpenAI.
def get_client():
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY")
    )

    return client

def system_promt() -> str:
    """
    Использует LLM, чтобы решить, какой инструмент использовать для ответа на
    запрос пользователя.
    """

    # Это специальный промпт, который "заставляет" LLM думать как диспетчер.
    # Мы даем ей описание доступных инструментов и просим выбрать один.
    system_prompt = (
        "Ты — ИИ-диспетчер. Твоя задача — проанализировать запрос пользователя и "
        "выбрать один из следующих инструментов для его выполнения:\\n"
        "- 'search_engine': для поиска актуальной информации в интернете, новостей, фактов. "
        "Используй для вопросов о событиях, людях, местах, датах и т.д.\\n"
        "- 'calculator': для выполнения математических вычислений. "
        "Используй для арифметических операций, уравнений, математических задач.\\n"
        "- 'file_reader': для чтения содержимого локальных файлов.\\n"
        "- 'general_conversation': если запрос не требует специальных инструментов "
        "и на него можно ответить общими знаниями.\\n"
        "- 'translation': для перевода текста на другой язык.\\n"
        "\\n"
        "В своем ответе укажи ТОЛЬКО название инструмента и ничего больше. "
        "Не добавляй никаких дополнительных слов, пояснений или символов.\\n"
        "Примеры:\\n"
        "Пользователь: Какой рост у Эйфелевой башни?\\n"
        "Ответ: search_engine\\n"
        "Пользователь: Сколько будет 15 умножить на 24?\\n"
        "Ответ: calculator"
    )
    return "".join(system_prompt)

def user_query():
    return input("Введите запрос: ")


def calculator(expression: str) -> str:
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Ошибка вычисления: {e}"


def extract_math_expression(user_input: str) -> str:
    """Извлекает математическое выражение из запроса пользователя"""
    import re
    
    # Преобразуем текстовые операции в математические символы
    expression = user_input.lower()
    
    # Заменяем русские текстовые операции на символы
    replacements = {
        'умножить на': '*',
        'умножить': '*',
        'произведение': '*',
        'разделить на': '/',
        'делить на': '/',
        'делить': '/',
        'плюс': '+',
        'сложить': '+',
        'прибавить': '+',
        'минус': '-',
        'отнять': '-',
        'вычесть': '-',
        'в степени': '**',
        'степени': '**',
        'квадрат': '**2',
        'куб': '**3'
    }
    
    for text, symbol in replacements.items():
        expression = expression.replace(text, symbol)
    
    # Также заменяем английские текстовые операции
    eng_replacements = {
        'multiply by': '*',
        'multiply': '*',
        'times': '*',
        'divide by': '/',
        'divide': '/',
        'plus': '+',
        'add': '+',
        'minus': '-',
        'subtract': '-',
        'to the power of': '**',
        'power': '**',
        'squared': '**2',
        'cubed': '**3'
    }
    
    for text, symbol in eng_replacements.items():
        expression = expression.replace(text, symbol)
    
    # Извлекаем числа и математические символы
    # Паттерн для поиска чисел и математических операторов
    pattern = r'[\d\+\-\*\/\(\)\.\s]+'
    
    # Находим все возможные математические выражения
    matches = re.findall(pattern, expression)
    
    # Выбираем самое длинное выражение (предположительно самое полное)
    if matches:
        math_expression = max(matches, key=len).strip()
        # Удаляем лишние пробелы
        math_expression = re.sub(r'\s+', ' ', math_expression)
        # Удаляем висячие операторы в начале и конце
        math_expression = re.sub(r'^[\+\-\*\/]+|[\+\-\*\/]+$', '', math_expression).strip()
        return math_expression
    
    # Если не найдено выражений, возвращаем исходный текст
    return user_input


def main():
    # Получаем запрос пользователя
    user_input = user_query()
    
    try:
        client = get_client()
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b:free",
            messages=[
                {
                    "role": "system",
                    "content": system_promt()
                },
                {
                    "role": "user",
                    "content": user_input
                }
            ],
            temperature=0.0, # Нам нужен детерминированный, а не творческий ответ
            #max_tokens=50  # Увеличиваем лимит для полного ответа
        )

        # Получаем контент ответа
        raw_content = response.choices[0].message.content
        print(f"Полный ответ от API: {response}")
        print(f"Контент сообщения: '{raw_content}'")
        print(f"Длина контента: {len(raw_content) if raw_content else 'None'}")
        
        # Проверяем, что контент существует
        if raw_content is None:
            print("Ошибка: API вернул пустой контент")
            return
        
        # Очищаем контент от пробельных символов
        tool_name = raw_content.strip()
        print(f"Tool name после strip(): '{tool_name}'")
        print(f"Длина tool_name: {len(tool_name)}")
        
        # Проверяем, что tool_name не пустой
        if not tool_name:
            print("Ошибка: API не вернул название инструмента")
            print("Возможные причины:")
            print("1. Неправильный системный промпт")
            print("2. Проблемы с подключением к API")
            print("3. Модель не отвечает корректно")
            print("4. Достигнут лимит токенов (max_tokens)")
            return
        
        print(f"Используем инструмент: {tool_name}")
        
        # Выполняем соответствующий инструмент
        if tool_name == "calculator":
            expression = extract_math_expression(user_input)
            result = calculator(expression)
            print(f"Результат вычисления: {result}")

    except Exception as e:
        print("Произошла ошибка при вызове API:", e)


if __name__ == "__main__":
    main()
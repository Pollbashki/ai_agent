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
        "- 'search_engine': для поиска актуальной информации в интернете, новостей, фактов.\\n"
        "- 'calculator': для выполнения математических вычислений.\\n"
        "- 'file_reader': для чтения содержимого локальных файлов.\\n"
        "- 'general_conversation': если запрос не требует специальных инструментов "
        "и на него можно ответить общими знаниями.\\n"
        "- 'translation': для перевода текста на другой язык.\\n"
        "\\n"
        "В своем ответе укажи ТОЛЬКО название инструмента и ничего больше. "
        "Не добавляй никаких дополнительных слов, пояснений или символов.\\n"
        "Пример:\\n"
        "Пользователь: Какой рост у Эйфелевой башни?\\n"
        "Ответ: search_engine"
    )
    return "".join(system_prompt)

def user_query():
    return input("Введите запрос: ")

def main():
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
                    "content": user_query()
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

    except Exception as e:
        print("Произошла ошибка при вызове API:", e)


if __name__ == "__main__":
    main()
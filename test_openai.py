import os
from openai import OpenAI
from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env
load_dotenv()

# Создаем клиент OpenAI.
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

print("Отправка запроса к OpenAI...")
try:
    completion = client.chat.completions.create(
        model="openai/gpt-oss-20b:free",
        # Сообщения передаются в виде списка словарей.
        # Это позволяет создавать сложные диалоги с разными ролями.
        messages=[
            {"role": "system", "content": "Ты — полезный ассистент."},
            {"role": "user", "content": "Напиши короткий стих о первом контакте с искусственным интеллектом."}
        ]
    )

    # Извлекаем и печатаем текстовый ответ
    response_text = completion.choices[0].message.content
    print("\nОтвет от OpenAI:")
    print(response_text)

except Exception as e:
    print("Произошла ошибка:", e)
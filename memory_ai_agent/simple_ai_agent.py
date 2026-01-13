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

# Просто список для хранения истории
chat_history = [
    {
        "role": "system", "content": "Ты — полезный ассистент. Твоя задача — поддерживать диалог."
    },
]

print("Отправка запроса к OpenAI...")
print("Агент готов к диалогу. Введите 'выход', чтобы закончить.")

while True:
    user_input = input("Вы: ")

    if user_input.lower() == "выход":
        print("Агент: До свидания!")
        break

    # Добавляем сообщение пользователя в историю
    chat_history.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model="google/gemma-3-27b-it:free",
            # Сообщения передаются в виде списка словарей.
            # Это позволяет создавать сложные диалоги с разными ролями.
            messages=chat_history
        )

        # Извлекаем и печатаем текстовый ответ
        assistant_message = response.choices[0].message.content
        print(f"Агент: {assistant_message}")

        # Добавляем ответ ассистента в историю
        chat_history.append({"role": "assistant", "content": assistant_message})

    except Exception as e:
        print("Произошла ошибка:", e)
        # В случае ошибки удаляем последний вопрос пользователя, чтобы не засорять историю
        chat_history.pop()
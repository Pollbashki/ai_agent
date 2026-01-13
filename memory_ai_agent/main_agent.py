import os
from openai import OpenAI
from dotenv import load_dotenv

from memory_manager import ConversationMemory # Импортируем наш класс

# Загружаем переменные окружения из файла .env
load_dotenv()

# Создаем клиент OpenAI.
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

# Создаем экземпляр нашей памяти
# Будем хранить последние 5 пар "вопрос-ответ"
agent_memory = ConversationMemory(
    system_prompt="Ты — полезный AI-ассистент по имени 'Агент-006'. Твоя задача — поддерживать осмысленный диалог. Отвечай кратко, но информативно.",
    max_messages=5
)

print("Агент готов к диалогу. Введите 'выход', чтобы закончить.")

while True:
    user_input = input("Вы: ")

    if user_input.lower() == "выход":
        print("Агент: До свидания!")
        break

    # 1. Добавляем сообщение пользователя в историю
    agent_memory.add_message(
        role="user",
        content=user_input
    )

    # 2. Получаем полную историю для API из нашего менеджера памяти
    messages_to_send = agent_memory.get_history()

    try:
        response = client.chat.completions.create(
            model="google/gemma-3-27b-it:free",
            # Сообщения передаются в виде списка словарей.
            # Это позволяет создавать сложные диалоги с разными ролями.
            messages=messages_to_send
        )

        # Извлекаем и печатаем текстовый ответ
        assistant_message = response.choices[0].message.content
        print(f"Агент: {assistant_message}")

        # 3.Добавляем ответ ассистента в историю
        agent_memory.add_message(
            role="assistant", 
            content=assistant_message
        )

    except Exception as e:
        print("Произошла ошибка:", e)
        # Если что-то пошло не так, можно реализовать логику отката,
        # но наш класс памяти уже достаточно устойчив.
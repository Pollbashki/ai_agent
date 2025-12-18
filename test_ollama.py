# test_ollama.py
import ollama

print("Отправка запроса к локальной модели через Ollama...")

try:
    # Для Ollama не нужен API ключ, так как она работает локально
    response = ollama.chat(
        model="llama3", # Указываем имя модели, которую мы скачали
        messages=[
            {
                "role": "user",
                "content": "Почему запуск LLM локально — это важно для приватности данных?"
            },
        ]
    )

    # Структура ответа похожа на OpenAI
    response_text = response["message"]["content"]
    print("\nОтвет от локальной модели Llama 3:")
    print(response_text)

except Exception as e:
    print("Произошла ошибка:", e)
    print("Убедитесь, что приложение Ollama запущено и модель 'llama3' скачана (команда: ollama pull llama3).")
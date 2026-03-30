import os
import time
from functools import wraps
from dotenv import load_dotenv

import langchain
from langchain_openai import ChatOpenAI
from langchain_core.caches import InMemoryCache

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

langchain.llm_cache = InMemoryCache()

llm = ChatOpenAI(
    base_url="https://openrouter.ai/api/v1",
    model="nvidia/nemotron-3-super-120b-a12b:free",
    api_key=OPENROUTER_API_KEY,
    temperature=0
)


def timing_decorator(label):
    """Decorator to measure and print function execution time."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            print(f"{label}: {result.content}")
            print(f"Время выполнения: {end_time - start_time:.2f} сек.")
            return result
        return wrapper
    return decorator


@timing_decorator("Первый вызов")
def call_llm_first(prompt):
    return llm.invoke(prompt)


@timing_decorator("Второй вызов")
def call_llm_second(prompt):
    return llm.invoke(prompt)


@timing_decorator("Третий вызов")
def call_llm_third(prompt):
    return llm.invoke(prompt)


# Первый вызов - будет выполнен и займет время
response1 = call_llm_first("Расскажи интересный факт о ленивцах.")

# Второй, ТОЧНО ТАКОЙ ЖЕ вызов - будет взят из кэша
response2 = call_llm_second("Расскажи интересный факт о ленивцах.")

# Третий, СЛЕГКА ИЗМЕНЕННЫЙ вызов - будет выполнен заново
response3 = call_llm_third("Расскажи интересный факт про ленивцах.")
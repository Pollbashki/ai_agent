import os
from dotenv import load_dotenv

import langchain
from langchain_openai import ChatOpenAI
from langchain_core.caches import InMemoryCache
import time

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

langchain.llm_cache = InMemoryCache()

llm = ChatOpenAI(
    base_url="https://openrouter.ai/api/v1",
    model="nvidia/nemotron-3-super-120b-a12b:free",
    api_key=OPENROUTER_API_KEY,
    temperature=0
)

# Первый вызов - будет выполнен и займет время
start_time = time.time()
response1 = llm.invoke("Расскажи интересный факт о ленивцах.")
end_time = time.time()
print(f"Первый вызов: {response1.content}")
print(f"Время выполнения: {end_time - start_time:.2f} сек.")

# Второй, ТОЧНО ТАКОЙ ЖЕ вызов - будет взят из кэша
start_time = time.time()
response2 = llm.invoke("Расскажи интересный факт о ленивцах.")
end_time = time.time()
print(f"Второй вызов: {response2.content}")
print(f"Время выполнения: {end_time - start_time:.2f} сек.")

# Третий, СЛЕГКА ИЗМЕНЕННЫЙ вызов - будет выполнен заново
start_time = time.time()
response3 = llm.invoke("Расскажи интересный факт про ленивцах.")
end_time = time.time()
print(f"Третий вызов: {response3.content}")
print(f"Время выполнения: {end_time - start_time:.2f} сек.")
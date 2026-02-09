import os
from langchain_core.tools import tool
from duckduckgo_search import DDGS
from langsmith import Client

from langchain_openai import ChatOpenAI
from langchain_core.agents import create_react_agent

@tool
def search_internet(query: str) -> str:
    """
    Выполняет поиск в интернете с помощью DuckDuckGo по заданному запросу
    (query)
    и возвращает наиболее релевантные результаты. Используй этот инструмент,
    чтобы найти актуальную информацию или ответы на вопросы, которых нет
    во внутренних знаниях.
    """
    print(f"--- Выполняется поиск по запросу: {query} ---")
    with DDGS() as ddgs:
        # max_results=5 означает, что мы берем 5 самых релевантных фрагментов
        result = [r["body"] for r in ddgs.text(query, max_results=5)]
        return "\n".join(result) if result else "результатов не найдено."
    
# Создаем список инструментов, которые будут доступны агенту
tools = [search_internet]
# Скачиваем готовый шаблон промпта для ReAct-агентов

# Создаем клиент для работы с Langsmith
client = Client()
# Загружаем готовый шаблон промпта для ReAct-агентов
prompt = client.pull_prompt("hwchase17/react")

# Выбираем модель.
llm = ChatOpenAI(
    base_url=os.getenv("OPENAI_API_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY"),
    model="google/gemma-3-27b-it:free",
    temperature=0
)

# Теперь собираем агента.
# Эта функция связывает LLM с промптом и набором инструментов.
# Она создает "мозг" агента, который знает, как использовать инструменты
# для ответа на вопросы в соответствии с логикой ReAct.
agent = create_react_agent(llm, prompt, tools)
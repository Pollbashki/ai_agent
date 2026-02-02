import os
from langchain.agents import tool
from duckduckgo_search import DDGS

from openai import OpenAI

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


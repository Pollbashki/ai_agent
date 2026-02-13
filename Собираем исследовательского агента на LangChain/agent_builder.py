import os
from langchain_core.tools import tool
from duckduckgo_search import DDGS
from langsmith import Client

from langchain_openai import ChatOpenAI
# from langchain_core.agents import initialize_agent, AgentType  # Устаревший импорт
from langchain.agents import create_agent  # Актуальный способ создания агентов
# AgentExecutor теперь создается через create_react_agent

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



# Проверяем наличие API ключа
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
if not openrouter_api_key:
    raise ValueError("OPENROUTER_API_KEY не установлен. Пожалуйста, установите переменную окружения OPENROUTER_API_KEY.")

# Используем ChatOpenAI с настройками для OpenRouter
llm = ChatOpenAI(
    base_url="https://openrouter.ai/api/v1",  # URL OpenRouter
    api_key=openrouter_api_key,
    model="google/gemma-3-27b-it:free",  # Модель на OpenRouter
    temperature=0
)

# Теперь собираем агента.
# Эта функция связывает LLM с промптом и набором инструментов.
# Она создает "мозг" агента, который знает, как использовать инструменты
# для ответа на вопросы в соответствии с логикой ReAct.
# Создаем агента с помощью актуального API
agent = create_agent(
    llm=llm,
    agent_type="react",
    tools=tools,
    prompt=prompt
)

# Создаем исполнителя агента.
# Он будет использовать агент для ответа на вопросы.
# executor теперь встроен в агент, созданный через create_react_agent
executor = agent  # Используем агент напрямую как исполнителя

if __name__ == "__main__":
    print("Агент-исследователь готов к работе. Введите ваш вопрос:")
    user_question = input()
    
    # Запускаем исполнителя агента
    try:
        result = executor.invoke({"input": user_question})
        print("\n--- Финальный ответ агента ---")
        print(result["output"])
    except Exception as e:
        print(f"Произошла ошибка: {e}")
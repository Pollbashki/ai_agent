import os
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableBranch

# Установите ваш API ключ
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# 1. Определяем наши модели
llm_fast = ChatOpenAI(
    base_url="https://openrouter.ai/api/v1",
    model="z-ai/glm-4.5-air:free",
    api_key=OPENROUTER_API_KEY,
    temperature=0
)

llm_smart = ChatOpenAI(
    base_url="https://openrouter.ai/api/v1",
    model="z-ai/glm-4.5-air:free",
    api_key=OPENROUTER_API_KEY,
    temperature=0
)

# 2. Создаем цепочку для классификации задачи
classifycation_prompt = PromptTemplate(
    template="""Оцени сложность пользовательского запроса для ИИ-агента.
Твоя задача - классифицировать запрос как 'simple' или 'complex'.
Отвечай только одним словом: 'simple' или 'complex'.

'simple' - это запросы на извлечение фактов, простая классификация,
форматирование, короткий ответ на вопрос.

'complex' - это запросы, требующие многошагового планирования, анализа,
равнения, генерации кода, написания отчетов.

Запрос пользователя:
'{user_query}'
""",
    input_variables=["user_query"],

)

# Цепочка, которая берет запрос и возвращает 'simple' или 'complex'
classifier_chain = classifycation_prompt | llm_fast | StrOutputParser()

# 3. Создаем цепочки для каждого типа задач
simple_prompt = PromptTemplate(
    template="""Ты - быстрый ИИ-ассистент. Кратко и по делу ответь на вопрос: {user_query}
""",
    input_variables=["user_query"],
)

simple_chain = simple_prompt | llm_fast

complex_prompt = PromptTemplate(
    template="""Ты - мощный ИИ-ассистент. Подробно, структурированно и глубоко ответь на запрос.
Используй все свои возможности для анализа и планирования.
Запрос пользователя: {user_query}
""",
    input_variables=["user_query"],
)

complex_chain = complex_prompt | llm_smart

# 4. Собираем все вместе с помощью RunnableBranch
# RunnableBranch принимает список кортежей (условие, цепочка) и дефолтную цепочку

full_chain = RunnableBranch(
    (
        # Если классификатор говорит 'complex', используем сложную цепочку
        lambda x: "complex" in x["classification"],
        complex_chain
    ),
    simple_chain  # default branch для 'simple'
)

# 5. Создаем итоговую цепочку, которая сначала классифицирует, а потом выполняет
# Мы передаем результат классификации вместе с исходным запросом
final_chain = (
    lambda x: {
        "classification": classifier_chain.invoke({"user_query": x["user_query"]}),
        "user_query": x["user_query"]
    }
) | full_chain

# 6. Тестируем цепочку
query_simple = "Сколько лет было Пушкину, когда он погиб?"
query_complex = """Сравни экономические последствия пандемии COVID-19 для IT-
сектора в США и в России. Подготовь отчет с ключевыми выводами и прогнозом на 2 года"""

print("-- Обработка простого результата ---")
# Передаем словарь в 'invoke'
response_simple = final_chain.invoke({"user_query": query_simple})
print(response_simple.content)


print("-- Обработка сложного результата ---")
response_complex = final_chain.invoke({"user_query": query_complex})
print(response_complex.content)
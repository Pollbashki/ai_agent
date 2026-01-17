import os
from openai import OpenAI
import chromadb
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env
load_dotenv()

# Создаем клиент OpenAI.
def get_client():
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY")
    )

    return client

def system_prompt():
    return """
Ты — умный ИИ-ассистент, эксперт по содержанию книги "ИИ агенты на Python и API LLM".
Твоя задача — отвечать на вопросы пользователя, основываясь ИСКЛЮЧИТЕЛЬНО на предоставленном ниже контексте.
Не придумывай информацию. Если в контексте нет ответа, так и скажи: "В предоставленной мне информации нет ответа на этот вопрос".
Отвечай четко и по делу.
"""

def retrieve_chunks(query_text, n_results=2):
    """
    Извлекаем релевантные чанки из нашей памяти
    """
    db = chromadb.PersistentClient(path="./term_memory/chroma_db")

    collection_name = "book_expert_memory"
    collection = db.get_or_create_collection(collection_name)

    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

    query_embedding = embedding_model.encode(query_text).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=n_results
    )

    retrieved_context = "\n\n".join(results['documents'][0])

    return retrieved_context


def user_prompt(query_text):
    return f"""
Контекст из базы знаний:
{retrieve_chunks(query_text)}

Пользователь: 
{query_text}

Ответ:
"""

def user_query():
    return input("Введите запрос: ")

def main():
    client = get_client()

    query_text = user_query()

    response = client.chat.completions.create(
        model="google/gemma-3-27b-it:free",
        messages=[
            {
                "role": "system",
                "content": system_prompt()
            },
            {
                "role": "user",
                "content": user_prompt(query_text)
            }
        ],
        temperature=0.7,
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()
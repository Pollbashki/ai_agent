import chromadb
from sentence_transformers import SentenceTransformer
from data import documents # Импортируем наши документы

# 1. Инициализируем клиент ChromaDB.
# Мы будем использовать локальное хранилище, чтобы данные сохранялись между сессиями.
db = chromadb.PersistentClient(path="./term_memory/chroma_db")

# 2. Загружаем модель для преобразования текста в векторы.
# Эта модель будет работать на вашем CPU.
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# 3. Создаем или получаем существующую коллекцию.
# Коллекция в Chroma - это как таблица в SQL.
# Если коллекция с таким именем уже существует, Chroma просто подключится кней.

collection_name = "book_expert_memory"
collection = db.get_or_create_collection(collection_name)

# 4. Проверяем, нужно ли добавлять документы.
# Это предотвратит дублирование при каждом запуске скрипта.
if collection.count() == 0:
    print(f"Коллекция '{collection_name}' пуста. Начинаю наполнение...")

    # Готовим данные для ChromaDB
    doc_texts = [doc['text'] for doc in documents]
    metadatas = [doc['metadata'] for doc in documents]
    # Создаем уникальные ID для каждого документа
    ids = [f"doc_{i}" for i in range(len(documents))]

    # 5. Генерируем embeddings для всех текстов
    print("Генерирую embeddings...")
    embeddings = embedding_model.encode(doc_texts).tolist()
    print("Embeddings сгенерированы.")

    # 6. Добавляем все в коллекцию ChromaDB
    collection.add(
        embeddings=embeddings,
        documents=doc_texts,
        metadatas=metadatas,
        ids=ids
    )
    print(f"Коллекция '{collection_name}' успешно наполнена. Добавлено документов: {collection.count()}")
else:
    print(f"Коллекция '{collection_name}' уже существует. Документов в базе: {collection.count()}")

def search_memory(query_text: str, n_results: int = 2):
    """
    Поиск в памяти.
    :param query_text: Текст запроса.
    :param n_results: Количество результатов.
    :return: Список результатов.
    """

    print(f"/nИщу информацию по: '{query_text}'")
    #1. Превращаем текст запроса в вектор
    query_embedding = embedding_model.encode(query_text).tolist()
    #2. Выполняем поиск в коллекции ChromaDB
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=n_results
    )
    return results

# --- Тестируем поиск ---
user_query =  "Как агент может помнить информацию долго?"
search_results = search_memory(user_query)

print("\n--- Результаты поиска в памяти ---")
# Результаты содержат несколько списков, так как мы можем искать по пачке запросов.
# Мы ищем по одному, поэтому берем [0].
retrieved_docs = search_results['documents'][0]
retrieved_metadata = search_results['metadatas'][0]
distances = search_results["distances"][0]

for doc, metadata, distance in zip(retrieved_docs, retrieved_metadata, distances):
    print(f"Документ: {doc}")
    print(f"Метаданные: {metadata}")
    print(f"Расстояние: {distance}")
    print("-" * 30)
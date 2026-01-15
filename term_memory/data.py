"""
Расширенная версия data.py с поддержкой чанкинга (разбиения на фрагменты).
"""

import re
from typing import List, Dict, Any

# Основные документы (как в книге)
base_documents = [
    {
        "text": "Архитектура ИИ-агента обычно включает четыре ключевых компонента: "
                "Мозг (LLM), Память, Инструменты и Цикл Исполнения. "
                "Мозг, основанный на большой языковой модели, отвечает за рассуждения и планирование.",
        "metadata": {"source": "Глава 3", "topic": "Архитектура", "id": "chap3_arch"}
    },
    {
        "text": "Промпт-инжиниринг для агентов – это искусство создания точных инструкций. "
                "Техника Chain-of-Thought (CoT) заставляет модель проговаривать шаги рассуждения, "
                "что повышает качество сложных выводов.",
        "metadata": {"source": "Глава 4", "topic": "Промпт-инжиниринг", "id": "chap4_prompt"}
    },
    {
        "text": "Инструменты – это суперсила агента. Они позволяют ему взаимодействовать с внешним миром: "
                "искать в Google, работать с файлами, вызывать API. "
                "Безопасность инструментов – критически важный аспект, чтобы агент не нанес вред.",
        "metadata": {"source": "Глава 5", "topic": "Инструменты", "id": "chap5_tools"}
    },
    {
        "text": "Краткосрочная память агента ограничена контекстным окном LLM. "
                "Это быстрая, но летучая память, которая очищается с каждым новым сеансом. "
                "Ее размер измеряется в токенах и является узким местом для долгих диалогов.",
        "metadata": {"source": "Глава 6", "topic": "Память", "id": "chap6_memory"}
    },
    {
        "text": "Векторные базы данных, такие как ChromaDB или FAISS, используются для реализации "
                "долговременной памяти. Они хранят числовые представления текста (embeddings) "
                "и позволяют выполнять быстрый семантический поиск по ним.",
        "metadata": {"source": "Глава 7", "topic": "Память", "id": "chap7_memory"}
    },
    {
        "text": "Паттерн RAG (Retrieval-Augmented Generation) объединяет извлечение информации "
                "из векторной базы данных с генерацией ответов LLM. Это позволяет агенту "
                "отвечать на основе точных, проверенных данных из своей базы знаний.",
        "metadata": {"source": "Глава 7", "topic": "RAG", "id": "chap7_rag"}
    },
    {
        "text": "Безопасность ИИ-агентов включает несколько уровней: санкционирование инструментов, "
                "валидацию ввода, изоляцию (песочницы) и человеческий контроль. "
                "Никогда не используйте eval() с данными от LLM.",
        "metadata": {"source": "Глава 5", "topic": "Безопасность", "id": "chap5_security"}
    },
    {
        "text": "Мульти-агентные системы позволяют создавать команды ИИ-агентов с разными специализациями. "
                "Фреймворки вроде AutoGen и CrewAI упрощают создание таких систем.",
        "metadata": {"source": "Глава 10", "topic": "Мульти-агентные системы", "id": "chap10_multi"}
    }
]

def split_text_into_chunks(text: str, chunk_size: int = 200, overlap: int = 50) -> List[str]:
    """
    Разбивает текст на чанки (фрагменты) фиксированного размера с перекрытием.
    
    Args:
        text: Исходный текст
        chunk_size: Максимальный размер чанка в символах
        overlap: Перекрытие между соседними чанками
    
    Returns:
        Список текстовых чанков
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        # Определяем конец чанка
        end = start + chunk_size
        
        # Если чанк заканчивается в середине слова, ищем ближайший пробел
        if end < len(text) and text[end] != ' ':
            # Ищем ближайший пробел назад
            space_pos = text.rfind(' ', start, end)
            if space_pos != -1:
                end = space_pos
        
        # Добавляем чанк
        chunk = text[start:end].strip()
        if chunk:  # Пропускаем пустые чанки
            chunks.append(chunk)
        
        # Сдвигаем начало для следующего чанка с учетом перекрытия
        start = end - overlap if end - overlap > start else end
    
    return chunks

def create_chunked_documents(documents: List[Dict], chunk_size: int = 200) -> List[Dict]:
    """
    Создает документы, разбитые на чанки.
    
    Args:
        documents: Список оригинальных документов
        chunk_size: Размер чанков в символах
    
    Returns:
        Список документов-чанков с метаданными
    """
    chunked_docs = []
    
    for doc in documents:
        text = doc["text"]
        metadata = doc["metadata"].copy()
        
        # Разбиваем текст на чанки
        chunks = split_text_into_chunks(text, chunk_size=chunk_size)
        
        for i, chunk in enumerate(chunks):
            # Создаем уникальный ID для чанка
            chunk_id = f"{metadata['id']}_chunk{i}"
            
            # Создаем метаданные для чанка
            chunk_metadata = metadata.copy()
            chunk_metadata["chunk_id"] = chunk_id
            chunk_metadata["chunk_index"] = i
            chunk_metadata["total_chunks"] = len(chunks)
            chunk_metadata["original_id"] = metadata["id"]
            
            chunked_docs.append({
                "text": chunk,
                "metadata": chunk_metadata
            })
    
    return chunked_docs

def get_chunked_documents(chunk_size: int = 200) -> List[Dict]:
    """Возвращает документы, разбитые на чанки"""
    return create_chunked_documents(base_documents, chunk_size)

def get_documents_by_topic(topic: str, chunked: bool = False) -> List[Dict]:
    """Возвращает документы по теме"""
    if chunked:
        docs = get_chunked_documents()
    else:
        docs = base_documents
    
    return [doc for doc in docs if doc["metadata"]["topic"] == topic]

def export_to_json(filename: str = "knowledge_base.json"):
    """Экспортирует базу знаний в JSON файл"""
    import json
    
    data = {
        "documents": base_documents,
        "statistics": get_statistics(),
        "timestamp": "2025-01-01",
        "description": "База знаний для ИИ-агента из книги 'Создаем ИИ-агентов на Python'"
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ База знаний экспортирована в {filename}")

def get_statistics() -> Dict:
    """Возвращает статистику по базе знаний"""
    total_chars = sum(len(doc["text"]) for doc in base_documents)
    total_words = sum(len(doc["text"].split()) for doc in base_documents)
    
    return {
        "total_documents": len(base_documents),
        "total_characters": total_chars,
        "total_words": total_words,
        "topics": list(set(doc["metadata"]["topic"] for doc in base_documents)),
        "sources": list(set(doc["metadata"]["source"] for doc in base_documents)),
        "average_document_length": total_chars / len(base_documents)
    }

# Основные функции для импорта
documents = base_documents
chunked_documents = get_chunked_documents()

# Для тестирования
if __name__ == "__main__":
    print("=" * 80)
    print("📚 БАЗА ЗНАНИЙ ДЛЯ ИИ-АГЕНТА (Глава 7)")
    print("=" * 80)
    
    # Показываем оригинальные документы
    print("\n📄 ОРИГИНАЛЬНЫЕ ДОКУМЕНТЫ:")
    for i, doc in enumerate(base_documents, 1):
        print(f"{i}. [{doc['metadata']['source']}] {doc['metadata']['topic']}")
        print(f"   {doc['text'][:80]}...")
    
    # Показываем чанкированные документы
    print("\n🔪 РАЗБИТЫЕ НА ЧАНКИ:")
    chunked = get_chunked_documents(chunk_size=150)
    print(f"   Всего чанков: {len(chunked)}")
    
    # Пример чанков для первого документа
    first_doc_chunks = [c for c in chunked if c["metadata"]["original_id"] == "chap3_arch"]
    print(f"   Чанки для документа 'Архитектура': {len(first_doc_chunks)}")
    for i, chunk in enumerate(first_doc_chunks[:2], 1):  # Показываем первые 2 чанка
        print(f"   Чанк {i}: {chunk['text'][:70]}...")
    
    # Статистика
    stats = get_statistics()
    print("\n📊 СТАТИСТИКА:")
    print(f"   Документов: {stats['total_documents']}")
    print(f"   Символов: {stats['total_characters']}")
    print(f"   Слов: {stats['total_words']}")
    print(f"   Средняя длина: {stats['average_document_length']:.0f} символов")
    print(f"   Темы: {', '.join(stats['topics'])}")
    
    # Экспорт
    export_to_json()
    print(f"\n💾 Данные сохранены в knowledge_base.json")
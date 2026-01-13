import os
from serpapi import GoogleSearch

def google_search(query: str) -> str:
    """
    Выполняет поиск в Google по заданному запросу (query) с использованием SerpAPI
    и возвращает краткую сводку результатов.

    Эта функция предназначена для использования ИИ-агентом, чтобы получать
    актуальную информацию из интернета.

    Args:
        query (str): Поисковый запрос, который необходимо выполнить.

    Returns:
        str: Строка с обобщенными результатами поиска (например, основной ответ,
        если он есть, и заголовки нескольких первых ссылок) или сообщение об ошибке.
    """

    try:
        api_key=os.environ.get("SERPAPI_API_KEY")
        if not api_key:
            return "Ошибка: API-ключ SerpAPI не найден в переменных окружения."
        
        params = {
            "q": query,
            "api_key": api_key,
            "engine": "google",
            "gl": "ru", # Геолокация для получения результатов на русском
            "hl": "ru", # Язык интерфейса
        }

        search = GoogleSearch(params)
        results = search.get_dict()

        # Обрабатываем и упрощаем результат для LLM

        summary = []
        if "answer_box" in results and "answer" in results["answer_box"]:
            summary.append(f"Основной ответ: {results['answer_box']['answer']}")
        elif "answer_box" in results and "snippet" in results["answer_box"]:
            summary.append(f"Основной ответ: {results['answer_box']['snippet']}")

        if "organic_results" in results:
            summary.append("Основные результаты:")
            for i, result in enumerate(results["organic_results"][:3]): # Берем только первые 3 результата
                summary.append(f"{i+1}. {result['title']}: {result.get('snippet', 'Нет описания')}")
        
        # Добавляем проверку на пустой результат
        if not summary:
            return f"По вашему запросу '{query}' ничего не найдено."
        
        return "\n".join(summary)
    
    except Exception as e:
        print(f"Ошибка при выполнении поиска: {str(e)}")
        return "Ошибка при выполнении поиска. Попробуйте переформулировать запрос."
        
        
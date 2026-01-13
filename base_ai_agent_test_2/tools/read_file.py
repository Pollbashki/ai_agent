import os

def read_file(file_path: str) -> str:
    """
    Безопасно читает содержимое текстового файла по указанному пути (file_path).
    Эта функция предназначена для использования ИИ-агентом для чтения
    локальных файлов, предоставленных пользователем.
    В целях безопасности, она проверяет существование файла перед чтением
    и ограничена чтением только текстовых файлов.

    Args:
        file_path (str): Путь к файлу, который необходимо прочитать.
        Путь должен быть абсолютным или относительным от текущей рабочей директории.

    Returns (str): 
        Содержимое файла в виде строки, если чтение успешно.
        В противном случае - строка с сообщением об ошибке.
    """

    # ВАЖНАЯ ПРОВЕРКА БЕЗОПАСНОСТИ:
    # Здесь можно добавить логику, чтобы ограничить доступ агента
    # только определенной "песочницей" - разрешенной директорией.
    # Например, разрешить чтение только из './data_for_agent/'

    allowed_directory = os.path.abspath("./agent_workspace")

    requested_path = os.path.abspath(file_path)

    if not requested_path.startswith(allowed_directory):
        return f"Доступ запрещен: доступ к файлу '{file_path}' запрещен. Разрешено чтение только из директории '{allowed_directory}'."

    if not os.path.exists(file_path):
        return f"Ошибка: файл по пути '{file_path}' не найден. Попробуйте указать другой путь."

    if not os.path.isfile(file_path):
        return f"Ошибка: '{file_path}' не является файлом. Попробуйте указать другой путь."

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content =  f.read()

        max_chars = 4000
        if len(content) > max_chars:
            return content[:max_chars] + "\n... (файл был обрезан)"
        
        return content
    except UnicodeDecodeError:
        return f"Ошибка: не удалось декодировать файл '{file_path}' в UTF-8. Попробуйте указать другой путь."

    except Exception as e:
        return f"Ошибка при чтении файла '{file_path}': {str(e)}"
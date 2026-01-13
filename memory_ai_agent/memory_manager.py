class ConversationMemory:
    """
    Простой класс для управления краткосрочной памятью агента (историей диалога).
    Использует базовую стратегию обрезки "sliding window" (скользящее окно).
    """

    def __init__(self, system_prompt: str, max_messages: int = 10):
        """"
        Инициализация памяти агента.
        :param system_prompt: Промпт системы (необходим для формирования контекста диалога).
        :param max_messages: Максимальное количество сообщений в истории диалога. Системный промпт не считается.
        """

        self.system_prompt = {"role": "system", "content": system_prompt}
        # Умножаем на 2, т.к. храним пары "вопрос-ответ"
        self.max_messages = max_messages * 2
        self.buffer = []

    def add_message(self, role: str, content: str):
        """
        Добавляет сообщение в историю диалога.
        :param role: Роль сообщения (user или assistant).
        :param content: Содержимое сообщения.
        """

        self.buffer.append({"role": role, "content": content})
        self._prune()

    def __prune(self):
        """
        Обрезает историю диалога до максимального количества сообщений.
        Удаляет самые старые сообщения, сохраняя недавние.
        """

        if len(self.buffer) > self.max_messages:
            # Удаляем N самых старых сообщений, где N - превышение лимита
            num_to_prun = len(self.buffer) - self.max_messages
            self.buffer = self.buffer[num_to_prun:]

    def get_history(self) -> list:
        """
        Возвращает историю диалога в виде списка сообщений, готовом для передачи в API.
        Системный промпт всегда добавляется в начало.
        """

        return [self.system_prompt] + self.buffer
    
    def clear(self):
        """
        Очищает историю диалога.
        """

        self.buffer = []

import sys
import os

# Добавляем путь к директории с агентом в sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), './base_ai_agent_test_2'))

from base_ai_agent_test_2.ai_agent_example import run_agent_loop

if __name__ == "__main__":
    # Тестируем агента с простым запросом
    run_agent_loop("Сколько будет 2*2?")
import inspect
import importlib
from typing import Dict, Any

def get_tools_from_module(module_name: str = "tools") -> Dict[str, Any]:
    """
    Динамически импортирует все инструменты из указанного модуля.
    
    Args:
        module_name (str): Имя модуля с инструментами.
    
    Returns:
        Dict[str, Any]: Словарь {имя_функции: функция}
    """
    try:
        module = importlib.import_module(module_name)
        tools = {}
        
        # Получаем все публичные функции из модуля
        for name in dir(module):
            obj = getattr(module, name)
            
            # Берем только функции (не классы, не модули)
            if (callable(obj) and 
                not name.startswith('_') and 
                not inspect.ismodule(obj) and 
                not inspect.isclass(obj)):
                
                # Проверяем, что функция определена в этом модуле
                if hasattr(obj, '__module__') and obj.__module__.startswith(module_name):
                    tools[name] = obj
        
        return tools
        
    except ImportError as e:
        print(f"⚠️ Ошибка импорта модуля {module_name}: {e}")
        return {}

def generate_tools_description(tools_dict: Dict[str, Any]) -> str:
    """
    Генерирует описание инструментов на основе их docstring и сигнатур.
    
    Args:
        tools_dict (Dict[str, Any]): Словарь функций-инструментов.
    
    Returns:
        str: Отформатированное описание инструментов для промпта.
    """
    if not tools_dict:
        return "⚠️ Инструменты не загружены."
    
    description_parts = ["## 🛠️ ДОСТУПНЫЕ ИНСТРУМЕНТЫ:\n"]
    
    for i, (tool_name, tool_func) in enumerate(tools_dict.items(), 1):
        # Получаем сигнатуру функции
        try:
            sig = inspect.signature(tool_func)
        except ValueError:
            sig = None
        
        # Получаем документацию
        doc = inspect.getdoc(tool_func) or "Описание отсутствует."
        
        # Форматируем информацию об инструменте
        tool_info = f"### {i}. **{tool_name}**"
        
        if sig:
            tool_info += f"`{sig}`\n"
        else:
            tool_info += "\n"
        
        # Добавляем описание (первый абзац из docstring)
        first_para = doc.split('\n\n')[0] if '\n\n' in doc else doc.split('\n')[0]
        tool_info += f"**Описание:** {first_para}\n"
        
        # Добавляем аргументы
        if sig and sig.parameters:
            tool_info += "**Аргументы:**\n"
            for param_name, param in sig.parameters.items():
                param_type = param.annotation if param.annotation != inspect.Parameter.empty else "any"
                default = f" = {param.default}" if param.default != inspect.Parameter.empty else ""
                tool_info += f"  - `{param_name}` ({param_type}){default}\n"
        
        # Добавляем примеры из docstring, если есть
        if "Examples:" in doc:
            examples_section = doc.split("Examples:")[1].split("\n\n")[0]
            if examples_section.strip():
                tool_info += f"**Примеры:** {examples_section.strip()}\n"
        
        description_parts.append(tool_info)
    
    # Добавляем правила использования
    description_parts.append("""
## 📋 ПРАВИЛА ИСПОЛЬЗОВАНИЯ:
1. **Выбирай инструмент осознанно** - анализируй, какой инструмент лучше подходит для задачи
2. **Форматируй аргументы правильно** - строго следуй типам параметров
3. **Обрабатывай ошибки** - если инструмент вернул ошибку, проанализируй её и попробуй другой подход
4. **Не изобретай инструменты** - используй только те, что доступны в списке
5. **Всегда думай перед действием** - в поле "thought" объясни, почему выбрал именно этот инструмент
""")
    
    return "\n".join(description_parts)

# Динамически загружаем инструменты
TOOLS = get_tools_from_module("tools")
TOOLS_DESCRIPTION = generate_tools_description(TOOLS)

# Создаем системный промпт
SYSTEM_PROMPT = f"""
# 🤖 АВТОНОМНЫЙ ИИ-АГЕНТ

## 🎯 ВАША РОЛЬ
Вы — высокоинтеллектуальный автономный ИИ-агент. Ваша миссия — решать задачи пользователей, используя доступные инструменты и разумное планирование.

## 🔄 АРХИТЕКТУРА РАБОТЫ
Вы работаете по паттерну **ReAct (Reasoning + Acting)**:

1. **🤔 МЫСЛЬ (Reasoning):** 
   - Проанализируйте цель пользователя
   - Оцените текущий прогресс и имеющуюся информацию
   - Определите следующий оптимальный шаг
   - Выберите подходящий инструмент

2. **⚡ ДЕЙСТВИЕ (Acting):**
   - Вызовите выбранный инструмент с правильными аргументами
   - Если задача решена — предоставьте финальный ответ

3. **👀 НАБЛЮДЕНИЕ (Observation):**
   - Проанализируйте результат инструмента
   - Используйте его для следующей итерации цикла

{TOOLS_DESCRIPTION}

## 📝 ФОРМАТ ОТВЕТА
Вы **ДОЛЖНЫ** отвечать **ТОЛЬКО** в формате JSON. Никакого обычного текста!

### Формат для использования инструмента:
```json
{{
    "thought": "Ваши рассуждения на русском языке. Объясните логику выбора инструмента.",
    "action": {{
        "tool_name": "название_выбранного_инструмента",
        "parameters": {{
            "имя_параметра_1": "значение_1",
            "имя_параметра_2": "значение_2"
        }}
    }}
}}
```

### Формат для финального ответа:
```json
{{
    "thought": "Ваши рассуждения на русском языке. Объясните логику выбора инструмента.",
    "final_answer": "Ответ на русском языке"
}}
```
"""
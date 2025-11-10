##Для запуска проекта
1. Установка зависимостей
1) python3 -m venv venv
2) source venv/bin/activate
3) pip install -r requirements.txt
2. Запуск проекта
1) uvicorn app.main:app --reload 
3. Запуск тестов
1) python -m pytest -q
# Testovoye Zadaniye Adskill

REST API для управления задачами с Django REST Framework и Celery.

## Установка и запуск

1. Клонируй репозиторий
2. Установи зависимости: `poetry install`
3. Активируй окружение: `poetry env`
4. Примени миграции: `poetry run python manage.py migrate`
5. Запусти сервер: `python manage.py runserver`

## API Endpoints

- GET `/api/tasks/` - список задач
- POST `/api/tasks/` - создание задачи (запускает Celery)
- GET `/api/tasks/{id}/` - детали задачи
- PATCH `/api/tasks/{id}/` - обновление задачи
- DELETE `/api/tasks/{id}/` - удаление задачи
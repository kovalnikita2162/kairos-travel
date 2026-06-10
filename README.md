# Kairos Travel — Система бронирования туров

Веб-сервис туристического агентства, разработанный в рамках учебного проекта.

## Технологии

- **Backend:** Python 3.10+, Flask 3.0
- **База данных:** SQLite + SQLAlchemy ORM
- **Аутентификация:** Flask-Login, Werkzeug (хеширование паролей)
- **Формы и CSRF:** Flask-WTF, WTForms
- **Frontend:** Bootstrap 4, Jinja2

## Установка и запуск

```bash
# 1. Создать виртуальное окружение
python -m venv venv

# 2. Активировать (Windows)
venv\Scripts\activate

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Заполнить базу тестовыми данными
python seed.py

# 5. Запустить приложение
python run.py
```

Приложение будет доступно по адресу: http://127.0.0.1:5000

## Тестовые аккаунты

| Роль | Email | Пароль |
|------|-------|--------|
| Администратор | admin@kairos.ru | admin123 |
| Пользователь | tourist@example.com | password123 |

## Структура проекта

```
kairos_travel/
├── app/
│   ├── __init__.py        # Application Factory
│   ├── models.py          # Модели БД (User, Tour, Category, Booking, Review)
│   ├── forms.py           # Flask-WTF формы
│   ├── errors.py          # Обработчики ошибок 404/403/500
│   ├── routes/
│   │   ├── main.py        # Главные страницы (/, /about, /contacts, /faq)
│   │   ├── auth.py        # Аутентификация (/auth/...)
│   │   ├── tours.py       # Туры (/tours/...)
│   │   ├── admin.py       # Панель администратора (/admin/...)
│   │   └── api.py         # REST API (/api/...)
│   ├── templates/         # Jinja2-шаблоны
│   └── static/            # CSS, JS, изображения
├── config.py
├── run.py
├── seed.py                # Тестовые данные
└── requirements.txt
```

## API Endpoints

| Метод | URL | Описание |
|-------|-----|----------|
| GET | /api/tours | Список туров |
| GET | /api/tours/<id> | Детали тура |
| POST | /api/tours | Создать тур (admin) |
| PUT | /api/tours/<id> | Обновить тур (admin) |
| DELETE | /api/tours/<id> | Удалить тур (admin) |
| GET | /api/bookings | Мои бронирования |
| POST | /api/bookings | Создать бронирование |
| GET | /api/reviews/<tour_id> | Отзывы по туру |
| GET | /api/categories | Список категорий |

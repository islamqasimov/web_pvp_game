# 🎮 Герои и Монстры - Установка и запуск

## 📁 Структура проекта

```
hero_game/
├── manage.py
├── hero_game/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── game/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── views.py
    ├── urls.py
    └── templates/
        └── game/
            ├── base.html
            ├── index.html
            ├── choose.html
            ├── enemy.html
            ├── battle.html
            └── result.html
```

## 🚀 Установка

### 1. Создай Django проект

```bash
# Установи Django
pip install django

# Создай проект
django-admin startproject hero_game
cd hero_game

# Создай приложение
python manage.py startapp game
```

### 2. Настрой settings.py

В файле `hero_game/settings.py` добавь:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'game',  # ← Добавь это
]

# В конце файла добавь:
import os

STATIC_URL = '/static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
```

### 3. Настрой главный urls.py

В файле `hero_game/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('game.urls')),  # ← Добавь это
]
```

### 4. Скопируй файлы

1. **views.py** → в папку `game/`
2. **urls.py** (для игры) → в папку `game/`
3. Создай папку `game/templates/game/`
4. Все HTML файлы → в `game/templates/game/`

### 5. Создай базу данных

```bash
python manage.py migrate
```

### 6. Запусти сервер

```bash
python manage.py runserver
```

Открой браузер: **http://127.0.0.1:8000/**

---

## 🎯 Функционал

✅ **Выбор героя** - 4 персонажа с разными характеристиками
✅ **Выбор врага** - 3 монстра разной сложности
✅ **Динамичный бой** - без перезагрузки страницы
✅ **Спецатака** - мощная атака с кулдауном
✅ **Анимации** - удары, повреждения, конфетти
✅ **Журнал боя** - история всех действий
✅ **Результаты** - красивая страница победы/поражения

---

## 📝 Примечания

- Игра использует **Django Sessions** для хранения состояния
- Вся логика боя на **backend** (Django)
- Минимальный JS только для динамического обновления
- Адаптивный дизайн работает на мобильных устройствах

---

## 🐛 Возможные проблемы

**Проблема**: Не работает CSRF токен
**Решение**: Убедись, что в templates есть `{% csrf_token %}`

**Проблема**: Не загружаются стили
**Решение**: Проверь настройки STATIC_URL в settings.py

**Проблема**: 404 на страницах
**Решение**: Проверь правильность путей в urls.py
# Блогикум. Часть 3

Учебное приложение на Django 5.1.1 для публикации постов с изображениями, просмотра профилей и обсуждения записей.

## Локальный запуск

Из папки с requirements.txt создайте окружение на Python 3.12.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

В Windows PowerShell используйте `py -3.12 -m venv .venv` и `.\.venv\Scripts\Activate.ps1`.

```bash
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py loaddata db.json
python blogicum/manage.py runserver
```

Откройте http://127.0.0.1:8000/. Для пустой базы пропустите загрузку db.json. Создать категории и места можно в /admin/ после выполнения команды `python blogicum/manage.py createsuperuser`.

Для проверки проекта выполните `python -m pytest`. Загруженные изображения сохраняются в blogicum/media/, письма для сброса пароля в blogicum/sent_emails/. Часовой пояс — Москва. Настройки рассчитаны на локальную разработку.

Демонстрационные авторы не имеют доступа для входа. Для работы создайте свой аккаунт. Чтобы сессии сохранялись после перезапуска, задайте постоянное случайное значение переменной окружения DJANGO_SECRET_KEY. Без неё локальный сервер генерирует новый ключ при запуске.

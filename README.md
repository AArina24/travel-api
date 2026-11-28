# REST API туристического агентства

Учебный проект на Django REST Framework, SQLite и Simple JWT. Требуется Python 3.11 или новее.

## Запуск на Windows

Распакуйте архив и откройте PowerShell в папке `travel_api`.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

На Linux и macOS используйте `python3 -m venv .venv` и `.venv/bin/python`
вместо пути к интерпретатору Windows.

## Проверка через Swagger

1. Откройте [Swagger UI](http://127.0.0.1:8000/api/docs/).
2. Раскройте `POST /api/token/`, нажмите **Try it out** и отправьте JSON
   с полями `username` и `password` созданного пользователя.
3. Скопируйте значение `access` из ответа. Нажмите **Authorize**,
   вставьте сам токен без префикса `Bearer` и подтвердите.
4. Через `POST /api/destinations/` создайте направление
   `{"country":"Италия","city":"Рим"}`.
5. Через `POST /api/tours/` создайте тур. В поле `destination` подставьте
   ID направления из предыдущего ответа.
   `{"destination":1,"title":"Неделя в Риме","start_date":"2027-07-10","end_date":"2027-07-17","price":"699.00"}`
6. Через `POST /api/bookings/` создайте бронь
   `{"tour":1,"travelers":2}`, подставив ID тура.
   Проверьте чтение, изменение количества туристов и удаление брони по её ID.

## Ресурсы

| Список и создание | Чтение, обновление и удаление |
|---|---|
| `GET/POST /api/destinations/` | `GET/PUT/PATCH/DELETE /api/destinations/{id}/` |
| `GET/POST /api/tours/` | `GET/PUT/PATCH/DELETE /api/tours/{id}/` |
| `GET/POST /api/bookings/` | `GET/PUT/PATCH/DELETE /api/bookings/{id}/` |

Одно направление может включать несколько туров, у каждого тура может быть
несколько бронирований. Бронь также связана с учётной записью клиента.
Сервер назначает владельцем брони текущего пользователя. Клиенты читают каталог
и управляют своими бронями. Сотрудники с `is_staff=True` управляют каталогом и
видят все брони. Удаление направления с турами или тура с бронями возвращает
`409 Conflict`.

## Интеграция с фронтендом и мобильным клиентом

Передавайте заголовок `Authorization: Bearer <access>` в запросах к ресурсам
и `Content-Type: application/json` при отправке JSON. Access-токен действует
15 минут. Для получения нового отправьте `{"refresh":"<refresh>"}` на
`POST /api/token/refresh/`. Refresh-токен действует сутки.

Списки содержат до 10 записей на страницу и возвращают `count`, `next`,
`previous`, `results`. Для следующей страницы используйте URL из `next`
или параметр `?page=2`.

Для локального React/Vue разрешены порты 3000 и 5173 на localhost и 127.0.0.1.
Список origin можно задать через `CORS_ALLOWED_ORIGINS` (значения через запятую).
Для публичного развёртывания задайте `DJANGO_DEBUG=0`, уникальный
`DJANGO_SECRET_KEY` и `DJANGO_ALLOWED_HOSTS`. Обслуживайте API через HTTPS.

Проверка проекта на Windows

```powershell
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py spectacular --validate --file schema.yaml
```

# Сдвиг

Самостоятельный мини-сервис публикаций на Django. Лента с поиском, чтение, создание и редактирование статей. Данные хранятся в SQLite. В локальной учебной версии любой посетитель может менять публикации. Сервер рассчитан на запуск на своём компьютере.

## Запуск

На Windows распакуйте архив и запустите START.bat из папки с manage.py. Понадобятся Python 3.12–3.14 с pip и интернет для установки зависимостей. Если порт 8000 занят, остановите предыдущий сервер клавишами Ctrl+C.

Вариант для терминала PyCharm с активным окружением Python

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_articles
python manage.py runserver
```

Откройте http://127.0.0.1:8000/articles. Примеры добавляются только в пустую базу. После перезапуска ваши изменения сохраняются.

## Демонстрация

1. Откройте /articles. Попробуйте найти слово «город».
2. Нажмите «Новая статья» (/articles/create), заполните оба поля и нажмите «Опубликовать».
3. В карточке статьи нажмите «Редактировать» (/articles/1/edit для первой записи). Измените заголовок и сохраните. Идентификатор статьи останется прежним.
4. Вернитесь в ленту и откройте ссылку JSON API внизу.
5. Во втором терминале из папки с manage.py выполните `python demo_api.py`. Скрипт добавит одну статью, изменит её заголовок и прочитает результат.

## API

| Метод | Адрес | Результат |
|---|---|---|
| GET | /api/articles | Список |
| GET | /api/articles/1 | Одна статья |
| POST | /api/articles | Создание, код 201 |
| PUT | /api/articles/1 | Замена обоих полей |
| PATCH | /api/articles/1 | Изменение одного или обоих полей |

Тело запроса для POST и PUT

```json
{"title":"Городские заметки","content":"Текст публикации"}
```

Для записи сначала выполните GET к /api/articles. Сохраните cookie csrftoken и отправьте её вместе с заголовком X-CSRFToken с тем же значением. Формат тела — application/json. Пример реализован в demo_api.py. Некорректные данные возвращают 400, отсутствующая запись — 404.

## Код

- articles/models.py — модель Article и даты создания и обновления.
- articles/urls.py — маршруты HTML и API.
- articles/forms.py — проверка заголовка и текста.
- articles/views.py — вывод списка, чтение, сохранение и обработка JSON. При редактировании форма получает instance существующей статьи.
- articles/templates/articles/ и articles/static/articles/ — шаблоны и оформление.
- `python manage.py test` — 10 автоматических проверок.

## PostgreSQL по желанию

Создайте отдельную базу sdvig в pgAdmin. В PowerShell с активным окружением выполните команды в одном окне. Для другого пользователя или порта измените значения PGUSER и PGPORT.

```powershell
python -m pip install -r postgres.txt
$env:DB_ENGINE = "postgresql"
$env:PGDATABASE = "sdvig"
$env:PGUSER = "postgres"
$env:PGPORT = "5432"
$env:PGPASSWORD = (Get-Credential -UserName $env:PGUSER -Message "PostgreSQL").GetNetworkCredential().Password
python manage.py migrate
python manage.py seed_articles
python manage.py runserver
```

SQLite и PostgreSQL хранят данные независимо.

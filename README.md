# CityEvents Demo

Локальное приложение на Python 3.11+ для поиска событий в Москве, Санкт-Петербурге и Казани. В окне Flet можно отфильтровать каталог по городу, категории, датам, среднему чеку и рейтингу, почитать отзывы, сохранить избранное и создать демо-бронирование.

Кнопка «Тема» в верхней панели переключает светлое, тёмное и системное оформление. Выбор сохраняется на устройстве.

## Запуск в Windows

Скачайте `CityEvents-Windows-x64.exe` из [GitHub Releases](https://github.com/Goilder/CityEvents/releases/latest) и откройте файл. Готовая сборка содержит Python, Flet, локальный API, каталог и фотографии. Для запуска достаточно самого файла.

## Запуск из исходников

В PowerShell из папки проекта выполните:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe cityevents.py
```

Для первой установки требуется интернет. Если в Windows команда `python` ведёт в Microsoft Store, укажите установленный интерпретатор Python 3.11+ для первой команды, например `python3.11 -m venv .venv` или `py -3.11 -m venv .venv`.

На macOS и Linux создайте окружение через `python3 -m venv .venv` и используйте `.venv/bin/python` вместо `.\.venv\Scripts\python.exe`.

Команда `cityevents.py` запускает FastAPI на `127.0.0.1:8000` и открывает окно CityEvents. После установки поиск, каталог, отзывы и бронирование работают на одном компьютере без подключения к интернету. При закрытии окна API останавливается, а бронирования в памяти сбрасываются.

При открытии окна появляется заставка с картой и знаком CityEvents. Каталог загружается одновременно с анимацией. Нажмите Escape или щёлкните по заставке, чтобы перейти к афише сразу.

- [Swagger UI](http://127.0.0.1:8000/docs) доступен во время работы API. Стандартная страница FastAPI загружает ресурсы Swagger из CDN.
- [Документация API и примеры curl](cityevents_backend/README.md)
- [Отдельный запуск Flet и проверка состояний](cityevents_flet/README.md)
- [Источники и лицензии фотографий](PHOTO_CREDITS.md)

## Сборка EXE

Создайте окружение `.venv` с Python 3.11+ x64 на Windows и выполните из корня проекта

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
powershell -NoProfile -ExecutionPolicy Bypass -File .\build-windows.ps1
```

Файл сборки появится в `dist/CityEvents-Windows-x64.exe`.

## Проверки

Выполните из корня проекта в активированном окружении:

```text
python -m pip install -r requirements-dev.txt
python -m pytest
python -m black --check .
python -m ruff check .
python -m isort --check-only .
```

## Веб-демо

[Открыть афишу в браузере](https://cityevents-demo-goilder.iliypurtov.chatgpt.site). В демо доступны поиск, фильтры, карточки с отзывами, избранное и демонстрационное бронирование. Брони, избранное и тема сохраняются в текущем браузере.

Для локального запуска веб-версии выполните из корня проекта:

```text
python -m pip install -r web/requirements.txt
python web/build.py
python -m http.server 8080 --bind 127.0.0.1 --directory web/dist
```

Откройте [127.0.0.1:8080](http://127.0.0.1:8080/). Сборка использует JSON-каталог и фотографии из Python-версии.

# Внесение изменений

Используем Python 3.11 или 3.12. Из корня проекта:

```bash
python -m venv .venv
```

Windows PowerShell: `.\.venv\Scripts\Activate.ps1`.
Linux и macOS: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements-dev.txt
pre-commit install
pre-commit run --all-files
```

Ruff проверяет ошибки, импорты и форматирование. Настройки находятся в
`pyproject.toml`, версии инструментов закреплены в `requirements-dev.txt` и конфиге хуков.

```bash
ruff check .
ruff check . --fix
ruff format .
pytest
python task_03_antifraud/train_job.py --check-metrics
```

Если хук изменил файлы, проверь diff и снова выполни `git add` и `git commit`.
Не обходи проверки через `--no-verify`. CI повторяет проверки при push и pull request.

Работаем по GitHub Flow: ветка от main, небольшие коммиты, pull request, проверка CI,
слияние в main. Ветки: `feat/название`, `fix/название`, `docs/название`.
Коммиты: `feat: ...`, `fix: ...`, `docs: ...`, `chore: ...`.
В PR опиши изменение, причину и команды проверки.

Не добавляй .env, пароли, окружение и сырые каталоги MLflow в Git.
Меняй зависимости вместе с файлами requirements. Данные задания храним в data,
результаты для сдачи в reports. Выбирай модель по валидации, тест используй один раз.

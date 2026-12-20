# Машинное обучение: три задания

| Задание | Что проверять | Где находится |
| --- | --- | --- |
| 1. Подготовка репозитория | Ruff, pre-commit, правила работы, CI | [Описание](task_01_repository/README.md) |
| 2. Сервер MLflow | Docker Compose, PostgreSQL, S3, тест модели | [Описание](task_02_mlflow/README.md) |
| 3. Антифрод | Три запуска, выбор модели, финальный тест | [Описание](task_03_antifraud/README.md) |

## Установка

Python 3.11 или 3.12. Все команды, кроме отдельно оговоренных, выполняются из корня.

```bash
python -m venv .venv
```

Windows PowerShell: `.\.venv\Scripts\Activate.ps1`.
Linux и macOS: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements-dev.txt
pre-commit install
```

## Методология работы

Используется GitHub Flow: main содержит проверенную версию, изменения идут через
отдельные ветки и pull request. CI запускает те же проверки, что и pre-commit.
Правила и команды описаны в [contributing.md](contributing.md).

В экспериментах фиксируем seed=42, разделение данных и параметры.
Модель выбираем по валидации, тест используем только для итоговой оценки.
Исходные CSV из задания находятся в task_03_antifraud/data.
Пароли и служебные данные MLflow исключены из Git.

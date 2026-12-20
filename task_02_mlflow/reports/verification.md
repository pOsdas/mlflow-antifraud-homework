# Проверка задания 2

Проверено 20.12.2026 на Docker Desktop.
PostgreSQL, MinIO и MLflow имеют статус healthy. minio-setup завершился с кодом 0.
Бакет mlflow создан, модель записана и загружена обратно через MLflow.
Предсказания исходной и загруженной моделей совпали.

Эксперимент: mlflow-smoke-test. Запуск: iris-check.
Run ID: a1cbc7bdd8ac4e2c875908a4fd4e2bcf.
Accuracy на демонстрационных данных Iris: 0.9733333333333334.
Это проверка инфраструктуры, не оценка обобщающей способности модели.

Сеть Docker зависала при скачивании слоев и пакетов. Для этой проверки слои
загружены через Windows с проверкой SHA256, а образ MLflow собран из заранее
скачанных Linux wheels. Compose запускался с --no-build --pull never.
Обычная сборка из Dockerfile требует доступа Docker к Docker Hub и PyPI.
На этом компьютере готовый образ уже доступен:

```bash
docker compose up -d --no-build --pull never
```

Состояние контейнеров: [compose-status.txt](compose-status.txt).

![MLflow с завершенным запуском](mlflow-working.jpg)

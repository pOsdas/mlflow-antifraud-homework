# Задание 2. Сервер MLflow

Сервисы: PostgreSQL 17 хранит метаданные, MinIO хранит артефакты,
MLflow 3.4.0 принимает запуски и проксирует доступ к артефактам.
Одноразовый minio-setup создает бакет mlflow через boto3 и завершается с кодом 0.
Он не должен оставаться запущенным. MLflow стартует после готовности базы и бакета.

Из этой папки:

```bash
cp example.env .env
docker compose up -d --build
docker compose ps -a
docker compose logs mlflow minio-setup
```

В PowerShell вместо cp можно использовать `Copy-Item example.env .env`.
Для локальной учебной установки достаточно значений example.env.
При изменении пароля PostgreSQL используй буквы и цифры, иначе потребуется
URL-кодирование пароля в строке подключения.

- MLflow: http://localhost:5001
- MinIO Console: http://localhost:9001
- S3 API: http://localhost:9000

PostgreSQL доступен внутри сети Compose, публикация порта для MLflow не нужна.
Данные сохраняются в именованных томах. Остановка: `docker compose down`.

## Замена образа

Chainguard и Quay оказались недоступны при проверке. Используется публичное зеркало
`public.ecr.aws/y9w4h2u9/minio:RELEASE.2025-09-07T16-13-09Z`.
Это стороннее зеркало конкретного выпуска MinIO. Клиент mc не нужен:
бакет создается Python-скриптом из того же образа, что и сервер MLflow.

## Проверка модели

После установки Python-зависимостей из корня репозитория:

```bash
python task_02_mlflow/smoke_test.py
```

Скрипт обучает небольшую модель, записывает метрику и модель в эксперимент
`mlflow-smoke-test`, затем загружает модель с сервера и сверяет предсказания.

## Результат проверки

[Отчет и скриншот](reports/verification.md).

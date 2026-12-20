"""Практика по MLflow. Запустите python train_job.py --help для справки."""

import argparse
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SEED = 42
FEATURES = [f"f{i}" for i in range(1, 31)]
EXPERIMENT = "antifraud-review-2pct"


def review_metrics(y, scores, k):
    """Чем выше оценка, тем подозрительнее аккаунт. При равенстве важен порядок строк."""
    y, scores = np.asarray(y), np.asarray(scores)
    if y.ndim != 1 or y.shape != scores.shape or not 1 <= k <= len(y):
        raise ValueError("Проверьте длины массивов и число проверок")
    if not np.isfinite(scores).all() or set(np.unique(y)) != {0, 1}:
        raise ValueError("Нужны конечные оценки и оба класса 0 и 1")
    order = np.argsort(-scores, kind="stable")[:k]
    hits = int(y[order].sum())
    return {
        "hits": hits,
        "false_alarms": k - hits,
        "precision_at_k": hits / k,
        "recall_at_k": hits / int(y.sum()),
        "roc_auc": float(roc_auc_score(y, scores)),
    }


def check_metrics():
    result = review_metrics([0, 1, 0, 1, 1], [0.8, 0.9, 0.4, 0.7, 0.1], 3)
    expected = dict(hits=2, false_alarms=1, precision_at_k=2 / 3, recall_at_k=2 / 3, roc_auc=0.5)
    for key, value in expected.items():
        assert np.isclose(result[key], value), (key, result[key], value)
    ties = review_metrics([1, 0, 1, 0], [0.8, 0.8, 0.1, 0.1], 1)
    assert ties["hits"] == 1 and ties["precision_at_k"] == 1 and ties["recall_at_k"] == 0.5
    print("Проверки метрик пройдены.")


def log_curve(y, scores, k):
    """Сколько мошенников можно обнаружить, если менять число проверок?"""
    order = np.argsort(-np.asarray(scores), kind="stable")
    total = np.asarray(y)[order].cumsum()
    n = min(len(total), 2 * k)
    fig, ax = plt.subplots(figsize=(7.5, 4.3), layout="constrained")
    ax.step(np.arange(n + 1), np.r_[0, total[:n]], where="post", color="#006766", lw=2)
    ax.axvline(k, ls="--", color="#b7401b", label=f"Лимит проверок - {k}")
    ax.scatter([k], [total[k - 1]], color="#b7401b", zorder=3)
    ax.set(
        xlabel="Проверено аккаунтов",
        ylabel="Обнаружено мошенников",
        title="Результат ручной проверки",
        xlim=(0, n),
        ylim=(0, int(np.sum(y)) + 1),
    )
    ax.grid(axis="y", alpha=0.2)
    ax.legend(loc="lower right")
    mlflow.log_figure(fig, "review.png")
    plt.close(fig)


def train_one(train, val, samples):
    x_train, x_val, y_val = train[FEATURES], val[FEATURES], val["target"]
    k = len(val) // 50
    with mlflow.start_run(run_name=f"iforest-{samples}") as run:
        model = IsolationForest(n_estimators=100, max_samples=samples, random_state=SEED)
        model.fit(x_train)
        scores = -model.score_samples(x_val)
        metrics = review_metrics(y_val, scores, k)
        mlflow.log_params(
            {
                "model_type": "IsolationForest",
                "max_samples": samples,
                "n_estimators": 100,
                "random_state": SEED,
                "k": k,
            }
        )
        mlflow.log_metrics({f"val_{key}": value for key, value in metrics.items()})
        log_curve(y_val, scores, k)
        info = mlflow.sklearn.log_model(name="model", sk_model=model, input_example=x_val.head(3))
        mlflow.set_tag("model_uri", info.model_uri)
        print(f"max_samples={samples} | run_id={run.info.run_id} | {metrics}")


def evaluate(run_id, experiment_id):
    """Загрузить единственную выбранную модель и проверить ее без повторного обучения."""
    parent = mlflow.get_run(run_id)
    if (
        parent.info.experiment_id != experiment_id
        or parent.info.status != "FINISHED"
        or "model_uri" not in parent.data.tags
    ):
        raise ValueError("Нужен идентификатор успешного запуска обучения из этого эксперимента.")
    model = mlflow.sklearn.load_model(parent.data.tags["model_uri"])
    test = pd.read_csv(DATA / "test.csv")
    x_test, y_test = test[FEATURES], test["target"]
    k = len(test) // 50
    scores = -model.score_samples(x_test)
    metrics = review_metrics(y_test, scores, k)
    with mlflow.start_run(run_name="final-test"):
        mlflow.set_tag("source_run", run_id)
        mlflow.log_params({"max_samples": model.max_samples, "k": k})
        mlflow.log_metrics({f"test_{key}": value for key, value in metrics.items()})
        log_curve(y_test, scores, k)
        print(f"Тест | k={k} | {metrics}")


def main():
    parser = argparse.ArgumentParser(
        description="MLflow и ручная проверка подозрительных аккаунтов"
    )
    parser.add_argument(
        "--local", action="store_true", help="Хранить результаты в ./mlruns без Docker"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check", action="store_true", help="Прочитать train.csv без обращения к серверу"
    )
    mode.add_argument(
        "--check-metrics", action="store_true", help="Проверить метрики на маленьком примере"
    )
    mode.add_argument("--test", metavar="RUN_ID", help="Финальная оценка выбранной модели")
    args = parser.parse_args()
    if args.check_metrics:
        check_metrics()
        return
    if args.check:
        data = pd.read_csv(DATA / "train.csv")
        print("Обучающие данные", data.shape, "Число пропусков", data.isna().sum().sum())
        print(data.target.value_counts())
        return

    check_metrics()
    uri = (
        (ROOT / "mlruns").as_uri()
        if args.local
        else os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5001")
    )
    mlflow.set_tracking_uri(uri)
    experiment = mlflow.set_experiment(EXPERIMENT)
    if args.test:
        evaluate(args.test, experiment.experiment_id)
        return

    data = pd.read_csv(DATA / "train.csv")
    train, val = train_test_split(data, test_size=0.2, stratify=data["target"], random_state=SEED)
    print(f"Обучение - {len(train)}, валидация - {len(val)}, проверок - {len(val) // 50}")
    for samples in (64, 256, 1024):
        train_one(train, val, samples)


if __name__ == "__main__":
    main()

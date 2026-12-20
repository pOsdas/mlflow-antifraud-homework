import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression

mlflow.set_tracking_uri("http://localhost:5001")
mlflow.set_experiment("mlflow-smoke-test")
x, y = load_iris(return_X_y=True, as_frame=True)
model = LogisticRegression(max_iter=300, random_state=42).fit(x, y)
with mlflow.start_run(run_name="iris-check") as run:
    mlflow.log_param("model_type", "LogisticRegression")
    mlflow.log_metric("accuracy", model.score(x, y))
    info = mlflow.sklearn.log_model(model, name="model", input_example=x.head(3))
    loaded = mlflow.sklearn.load_model(info.model_uri)
    np.testing.assert_array_equal(model.predict(x), loaded.predict(pd.DataFrame(x)))
    print(f"Model upload and download passed: {run.info.run_id}")

import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestClassifier
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import pandas as pd
import joblib


mlflow.set_experiment("Fraud_Classification_Project")

mlflow.sklearn.autolog()

data = pd.read_csv("./data/creditcard.csv")

X = data.drop("Class", axis=1)
y = data["Class"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

smt = SMOTE(random_state=42)

X_train_resample, y_train_resample = smt.fit_resample(X_train, y_train)

with mlflow.start_run() as run:
    n_estimators = 100
    max_depth = 3
    
    model = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=42)
    model.fit(X_train_resample, y_train_resample)
    
    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    joblib.dump(model, "./models/model.pkl")
    
    mlflow.log_param("n_estimators", n_estimators)
    mlflow.log_param("max_depth", max_depth)
    mlflow.log_metric("accuracy", accuracy)
    
    mlflow.sklearn.log_model(model, artifact_path="random_forest_model")

    run_id = run.info.run_id
    print(f"Training complete. Run ID: {run_id}")
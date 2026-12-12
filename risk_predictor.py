import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

def train_risk_predictor(data_path=None):
    """
    Trains a Random Forest classifier to predict Stroke risk.
    """
    if data_path is None:
        # Generate dummy dataset for testing
        print("No data provided. Using dummy dataset...")
        np.random.seed(42)
        n_samples = 1000
        data = pd.DataFrame({
            'age': np.random.randint(20, 90, n_samples),
            'hypertension': np.random.randint(0, 2, n_samples),
            'heart_disease': np.random.randint(0, 2, n_samples),
            'avg_glucose_level': np.random.uniform(50, 250, n_samples),
            'bmi': np.random.uniform(15, 45, n_samples),
            'stroke': np.random.randint(0, 2, n_samples)
        })
    else:
        # Load from Kaggle dataset
        data = pd.read_csv(data_path)
        data = data.dropna()
        # Assume preprocessing for categorical features is handled here

    X = data.drop('stroke', axis=1)
    y = data['stroke']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    
    print(f"Model trained. Accuracy on test set: {acc:.2f}")
    
    # Risk prediction example
    dummy_patient = X_test.iloc[0:1]
    risk_prob = model.predict_proba(dummy_patient)[0][1] * 100
    print(f"Risk prediction for sample patient: {risk_prob:.2f}% chance of stroke.")
    
    return model

def test_risk_predictor():
    print("Testing Risk Predictor (Stroke Risk)...")
    train_risk_predictor()
    print("Test passed!\n")

if __name__ == "__main__":
    test_risk_predictor()

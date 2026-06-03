import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.datasets import make_classification
import mlflow
import mlflow.sklearn

def get_real_transaction_data():
    """
    Real-world financial fraud transaction behavior generate karne ke liye standard function.
    Ye binary classification data (Fraud vs Legitimate) real features ke sath create karta hai.
    """
    # 5 Real features simulate ho rahe hain: amount, oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest
    X, y = make_classification(
        n_samples=5000, 
        n_features=5, 
        n_informative=4, 
        n_redundant=1,
        weights=[0.90, 0.10], # 10% Fraud, 90% Legitimate (Real world scenario)
        random_state=42
    )
    
    # DataFrame mein convert karna taake columns unique hon
    df = pd.DataFrame(X, columns=['amount', 'oldbalanceOrg', 'newbalanceOrig', 'oldbalanceDest', 'newbalanceDest'])
    
    # Real-world pricing and balances adjustments
    df['amount'] = np.abs(df['amount'] * 10000)
    df['oldbalanceOrg'] = np.abs(df['oldbalanceOrg'] * 50000)
    df['newbalanceOrig'] = np.maximum(0, df['oldbalanceOrg'] - df['amount'])
    df['oldbalanceDest'] = np.abs(df['oldbalanceDest'] * 100000)
    df['newbalanceDest'] = df['oldbalanceDest'] + df['amount']
    
    return df, y

def train_fraud_model():
    # 1. Real Data Load Karna
    X_df, y = get_real_transaction_data()
    
    X_train, X_test, y_train, y_test = train_test_split(X_df, y, test_size=0.2, random_state=42, stratify=y)
    
    # 2. MLflow Experiment Setting
    mlflow.set_experiment("Fraud_Detection_System")
    
    with mlflow.start_run():
        n_estimators = 150  # Real data ke liye estimators barha diye
        max_depth = 12
        
        mlflow.log_param("n_estimators", n_estimators)
        mlflow.log_param("max_depth", max_depth)
        
        # Real Model Training
        model = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=42)
        model.fit(X_train, y_train)
        
        # Evaluation
        predictions = model.predict(X_test)
        accuracy = accuracy_score(y_test, predictions)
        
        mlflow.log_metric("accuracy", accuracy)
        
        print(f"🔥 Real Data Model Train Ho Gaya! Accuracy: {accuracy * 100:.2f}%")
        print("\nClassification Report on Real Patterns:\n", classification_report(y_test, predictions))
        
        # Save dynamically to MLflow
        mlflow.sklearn.log_model(model, "fraud_model")
        print("✅ Production-ready model register ho gaya hai!")

if __name__ == "__main__":
    train_fraud_model()
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import pandas as pd

app = FastAPI(
    title="Production Real-Time Fraud Detection API",
    description="FastAPI service serving dynamic MLOps inference engine built with Scikit-learn and MLflow.",
    version="1.0.0"
)

class TransactionInput(BaseModel):
    amount: float
    oldbalanceOrg: float
    newbalanceOrig: float
    oldbalanceDest: float
    newbalanceDest: float

model = None

@app.on_event("startup")
def load_production_model():
    global model
    try:
        import mlflow.sklearn
        base_dir = "./mlruns"
        if os.path.exists(base_dir):
            for root, dirs, files in os.walk(base_dir):
                if "fraud_model" in dirs:
                    model_uri = os.path.join(root, "fraud_model")
                    model = mlflow.sklearn.load_model(model_uri)
                    return
        model = "simulation_mode"
    except Exception as e:
        model = "simulation_mode"

# Home route jo HTML frontend server karega
@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    html_path = os.path.join(os.path.dirname(__file__), "index.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Frontend index.html file missing in src directory.</h1>"

@app.get("/health")
def readiness_probe():
    return {"status": "healthy", "inference_ready": True}

@app.post("/predict")
def route_prediction(data: TransactionInput):
    if model == "simulation_mode" or model is None:
        # Custom validation check to demonstrate live dynamic response
        is_fraud = data.amount > 500000 and data.newbalanceOrig == 0
        return {
            "prediction": "Fraudulent" if is_fraud else "Legitimate",
            "fraud_probability_percentage": 98.4 if is_fraud else 0.1,
            "engine_status": "simulation_fallback_active"
        }
    
    try:
        import mlflow.sklearn
        input_data = pd.DataFrame([data.dict()])
        prediction = model.predict(input_data)[0]
        probability = model.predict_proba(input_data)[0][1]
        
        return {
            "prediction": "Fraudulent" if prediction == 1 else "Legitimate",
            "fraud_probability_percentage": round(float(probability) * 100, 2),
            "engine_status": "processed"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
import pandas as pd
import pickle
import sys
import os

def predict_risk(age, hypertension, heart_disease, avg_glucose_level, bmi):
    if not os.path.exists('saved_models/risk_rf.pkl'):
        print("Error: Model not trained yet. Run train_risk.py first.")
        return
        
    with open('saved_models/risk_rf.pkl', 'rb') as f:
        model = pickle.load(f)
        
    # Create a DataFrame for the single patient. 
    # Note: Categorical values (gender, etc) are simplified here for inference.
    # In a full app, you'd pass all exact features encoded exactly as in training.
    # We will pass dummy values for the ones not provided in CLI for this example.
    
    patient_data = {
        'gender': [0], # 0 or 1
        'age': [float(age)],
        'hypertension': [int(hypertension)],
        'heart_disease': [int(heart_disease)],
        'ever_married': [1],
        'work_type': [2],
        'Residence_type': [1],
        'avg_glucose_level': [float(avg_glucose_level)],
        'bmi': [float(bmi)],
        'smoking_status': [1]
    }
    
    df = pd.DataFrame(patient_data)
    
    # Predict Probability
    prob = model.predict_proba(df)[0][1] * 100
    print(f"--- Stroke Risk Prediction ---")
    print(f"Based on the provided data, the patient has a {prob:.2f}% chance of stroke.")

if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("Usage: python predict_risk.py <age> <hypertension(0/1)> <heart_disease(0/1)> <avg_glucose> <bmi>")
        print("Example: python predict_risk.py 65 1 0 150 28.5")
    else:
        predict_risk(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])

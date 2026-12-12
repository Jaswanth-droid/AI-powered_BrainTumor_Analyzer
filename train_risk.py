import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import pickle
import os

def train():
    print("Starting Training for Risk Predictor...")
    data_path = 'data/stroke_data.csv'
    
    if not os.path.exists(data_path):
        print(f"Error: {data_path} not found.")
        return
        
    df = pd.read_csv(data_path)
    
    # Preprocessing
    df = df.dropna() # Drop missing values for simplicity
    df = df.drop(['id'], axis=1) # Drop ID
    
    # Encode categoricals
    le = LabelEncoder()
    categorical_cols = ['gender', 'ever_married', 'work_type', 'Residence_type', 'smoking_status']
    for col in categorical_cols:
        df[col] = le.fit_transform(df[col])
        
    X = df.drop('stroke', axis=1)
    y = df['stroke']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Use class_weight to handle imbalanced dataset
    model = RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=42)
    model.fit(X_train, y_train)
    
    acc = model.score(X_test, y_test)
    print(f"Training complete! Test Accuracy: {acc:.4f}")
    
    os.makedirs('saved_models', exist_ok=True)
    with open('saved_models/risk_rf.pkl', 'wb') as f:
        pickle.dump(model, f)
    print("Model saved to saved_models/risk_rf.pkl")

if __name__ == "__main__":
    train()

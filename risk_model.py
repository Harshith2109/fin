import os
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

MODEL_PATH = os.path.join(os.path.dirname(__file__), "risk_model.joblib")

def generate_synthetic_data(num_samples=1200, random_seed=42):
    """
    Generates a synthetic historical dataset of loan applications.
    
    Features:
    - requested_loan_amount: Loan principal requested ($10,000 to $500,000)
    - monthly_gross_income: Borrower's monthly gross income ($2,000 to $25,000)
    - existing_monthly_debt: Borrower's existing monthly debt payments ($100 to $8,000)
    - dti: Debt-to-Income ratio (existing_monthly_debt / monthly_gross_income)
    
    Target:
    - default_risk: 0 (Approved / Low Risk), 1 (Denied / High Risk)
    """
    np.random.seed(random_seed)
    
    # Generate continuous variables
    monthly_gross_income = np.random.uniform(2500, 20000, num_samples)
    
    # Existing debt is typically correlated with income, let's model it with some variance
    debt_ratio = np.random.beta(a=2, b=5, size=num_samples)  # skews towards lower ratios (mean ~2/7 = 0.28)
    existing_monthly_debt = monthly_gross_income * debt_ratio
    
    # Requested loan amount: higher income earners tend to request larger loans
    loan_multiplier = np.random.uniform(5, 15, num_samples)
    requested_loan_amount = monthly_gross_income * loan_multiplier
    # Round figures for realism
    requested_loan_amount = np.round(requested_loan_amount / 1000) * 1000
    existing_monthly_debt = np.round(existing_monthly_debt / 10) * 10
    monthly_gross_income = np.round(monthly_gross_income / 10) * 10
    
    # Calculate DTI
    dti = existing_monthly_debt / monthly_gross_income
    
    df = pd.DataFrame({
        "requested_loan_amount": requested_loan_amount,
        "monthly_gross_income": monthly_gross_income,
        "existing_monthly_debt": existing_monthly_debt,
        "dti": dti
    })
    
    # Rule-based labelling with some noise
    # We define Default Risk (1) if:
    # 1. DTI > 0.45 (standard high-debt limit)
    # 2. Loan-to-Income annual ratio > 6.0
    # 3. Income is low (< $3500) AND DTI > 0.35
    # Otherwise risk is low (0).
    
    risk_condition = (
        (df["dti"] > 0.45) |
        (df["requested_loan_amount"] / (df["monthly_gross_income"] * 12) > 6.0) |
        ((df["monthly_gross_income"] < 3500) & (df["dti"] > 0.35))
    )
    
    default_risk = np.where(risk_condition, 1, 0)
    
    # Add noise: flip 6% of the labels randomly to simulate ML dataset variance
    noise_indices = np.random.choice(num_samples, int(num_samples * 0.06), replace=False)
    default_risk[noise_indices] = 1 - default_risk[noise_indices]
    
    df["default_risk"] = default_risk
    return df

def train_and_save_model():
    """
    Trains a Random Forest classifier on synthetic historical data and saves the model.
    """
    print("Generating synthetic dataset for risk model training...")
    df = generate_synthetic_data()
    
    # Separate features and target
    features = ["requested_loan_amount", "monthly_gross_income", "existing_monthly_debt", "dti"]
    X = df[features]
    y = df["default_risk"]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Train Ensemble Classifier
    print("Training Random Forest Classifier...")
    model = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save the model
    joblib.dump(model, MODEL_PATH)
    print(f"Model saved successfully to {MODEL_PATH}")
    return model

def get_risk_model():
    """
    Loads the trained model, or trains it if it does not exist.
    """
    if not os.path.exists(MODEL_PATH):
        print("Model file not found. Initializing auto-training...")
        return train_and_save_model()
    return joblib.load(MODEL_PATH)

def predict_risk(requested_loan_amount, monthly_gross_income, existing_monthly_debt):
    """
    Evaluates loan default risk based on input financial parameters.
    
    Parameters:
    - requested_loan_amount (float)
    - monthly_gross_income (float)
    - existing_monthly_debt (float)
    
    Returns:
    - dict: risk assessment results containing risk status, probabilities, and explanations.
    """
    # Defensive inputs: prevent division by zero
    if monthly_gross_income <= 0:
        monthly_gross_income = 1.0
        
    dti = existing_monthly_debt / monthly_gross_income
    
    # Load Model
    model = get_risk_model()
    
    # Format input
    input_data = pd.DataFrame([{
        "requested_loan_amount": float(requested_loan_amount),
        "monthly_gross_income": float(monthly_gross_income),
        "existing_monthly_debt": float(existing_monthly_debt),
        "dti": float(dti)
    }])
    
    # Predict
    prob = model.predict_proba(input_data)[0][1]
    prediction = int(model.predict(input_data)[0])
    
    # Risk categorization
    if prob < 0.35:
        risk_level = "Low"
        status = "Approved"
        scorecard_color = "Green"
        message = "Applicant presents low default risk. Financial profile meets standard lending guidelines."
    elif prob < 0.65:
        risk_level = "Medium"
        status = "Requires Manual Review"
        scorecard_color = "Yellow"
        message = "Applicant exhibits borderline metrics (elevated DTI or high loan-to-income ratio). Manual underwriting recommended."
    else:
        risk_level = "High"
        status = "Denied"
        scorecard_color = "Red"
        message = "Applicant exhibits high default risk due to excessive DTI ratio or loan size relative to income."
        
    return {
        "requested_loan_amount": requested_loan_amount,
        "monthly_gross_income": monthly_gross_income,
        "existing_monthly_debt": existing_monthly_debt,
        "dti": dti,
        "default_risk_probability": prob,
        "prediction_class": prediction,
        "risk_level": risk_level,
        "status": status,
        "color": scorecard_color,
        "message": message
    }

if __name__ == "__main__":
    # If run directly, train the model
    train_and_save_model()

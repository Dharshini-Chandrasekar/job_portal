
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import joblib

# Load dataset
data = pd.read_csv("salary_data.csv")

# Features and target
X = data[['experience', 'skills', 'location']]
y = data['salary']

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = LinearRegression() 
model.fit(X_train, y_train)

# Save model
joblib.dump(model, "salary_predictor.pkl")

print("Model trained successfully!")
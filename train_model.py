import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import joblib

# 1. Load dataset
df = pd.read_excel("Freshness_Fruit_Dataset.xlsx")  # replace with your actual CSV filename

# 2. Select features and label
X = df[["Temp", "Humid (%)", "Light (Fux)", "CO2 (ppm)", "ethanol",
        "days_passed", "remaining_days", "weight", "color_score"]]
y = df["label"]

# 3. Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 4. Build pipeline (scaler + classifier)
pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("clf", RandomForestClassifier(n_estimators=200, random_state=42))
])

# 5. Train
pipeline.fit(X_train, y_train)

# 6. Evaluate
print("Accuracy:", pipeline.score(X_test, y_test))

# 7. Save model
joblib.dump(pipeline, "freshness_model.pkl")
print("Model saved as freshness_model.pkl")

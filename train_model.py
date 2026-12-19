import os
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE_DIR, "dataset", "carbon_data.csv")
MODEL = os.path.join(BASE_DIR, "model", "carbon_model.pkl")

features = ["electricity_kwh","gas_therms","vehicle_km",
            "public_transport_km","flight_hours","meat_meals","shopping_items"]

df = pd.read_csv(DATA)
X, y = df[features], df["carbon_kg"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestRegressor(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

pred = model.predict(X_test)
print("MAE:", round(mean_absolute_error(y_test, pred), 2))
print("R2 :", round(r2_score(y_test, pred), 3))

os.makedirs(os.path.dirname(MODEL), exist_ok=True)
joblib.dump(model, MODEL)
print("Saved:", MODEL)

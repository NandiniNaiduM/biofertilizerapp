
from pathlib import Path
import json
import random
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib

BASE = Path(__file__).parent
(BASE / "dataset").mkdir(exist_ok=True)
(BASE / "model").mkdir(exist_ok=True)

random.seed(42)
crops = ["Cereal", "Pulse/Legume", "Oilseed", "Vegetable", "Fruit", "Sugar crop", "Plantation crop", "Other"]

def make_label(ph, ec, oc, n, p, k, zn, fe, rain, temp, crop_cat):
    rec = []
    if n < 250:
        rec.append("Rhizobium" if crop_cat == "Pulse/Legume" else "Azotobacter/Azospirillum")
    if p < 22 or ph > 7.8 or ph < 6.0:
        rec.append("PSB")
    if k < 150:
        rec.append("KMB")
    if zn < 0.6 or ph > 7.8:
        rec.append("ZSB")
    if fe < 4.5 or ph > 8.0:
        rec.append("Siderophore PGPR")
    if oc < 0.5:
        rec.append("Decomposer+PGPR")
    if ec > 1.5:
        rec.append("Stress Tolerant PGPR")
    if rain < 5:
        rec.append("Moisture Support PGPR")
    if temp > 36:
        rec.append("Heat-Tolerant PGPR")
    return "+".join(rec[:4]) if rec else "General PGPR+Mycorrhiza Maintenance"

rows = []
for _ in range(4000):
    crop_cat = random.choice(crops)
    ph = round(random.uniform(5.2, 8.8), 2)
    ec = round(random.uniform(0.15, 2.5), 2)
    oc = round(random.uniform(0.25, 1.0), 2)
    n = random.randint(140, 380)
    p = random.randint(8, 70)
    k = random.randint(90, 330)
    zn = round(random.uniform(0.25, 1.6), 2)
    fe = round(random.uniform(2.8, 11.0), 2)
    rain = round(random.uniform(0, 90), 1)
    temp = round(random.uniform(20, 42), 1)
    label = make_label(ph, ec, oc, n, p, k, zn, fe, rain, temp, crop_cat)
    rows.append([crop_cat, ph, ec, oc, n, p, k, zn, fe, rain, temp, label])

df = pd.DataFrame(rows, columns=["crop_category", "ph", "ec", "organic_carbon", "nitrogen", "phosphorus", "potassium", "zinc", "iron", "rainfall", "temperature", "recommendation"])
df.to_csv(BASE / "dataset" / "synthetic_syncom_training_data.csv", index=False)

x = pd.get_dummies(df.drop(columns=["recommendation"]), columns=["crop_category"])
feature_columns = list(x.columns)
encoder = LabelEncoder()
y = encoder.fit_transform(df["recommendation"])

model = RandomForestClassifier(n_estimators=220, random_state=42, class_weight="balanced", min_samples_leaf=2)
model.fit(x, y)

joblib.dump(model, BASE / "model" / "syncom_model.pkl")
joblib.dump(encoder, BASE / "model" / "label_encoder.pkl")
(BASE / "model" / "feature_columns.json").write_text(json.dumps(feature_columns, indent=2), encoding="utf-8")

print("Training complete.")
print("Saved model/syncom_model.pkl")
print("Saved model/label_encoder.pkl")
print("Saved model/feature_columns.json")

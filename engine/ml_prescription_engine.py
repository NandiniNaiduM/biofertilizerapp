
from pathlib import Path
import json
import joblib
import pandas as pd

from engine.api_client import get_site_data

MODEL_PATH = Path("model/syncom_model.pkl")
ENCODER_PATH = Path("model/label_encoder.pkl")
FEATURES_PATH = Path("model/feature_columns.json")


@staticmethod
def _noop():
    return None


def _load_model():
    model = joblib.load(MODEL_PATH)
    encoder = joblib.load(ENCODER_PATH)
    feature_columns = json.loads(FEATURES_PATH.read_text(encoding="utf-8"))
    return model, encoder, feature_columns


def _ph_status(ph):
    if ph < 5.5:
        return "Strongly acidic"
    if ph < 6.5:
        return "Slightly acidic"
    if ph <= 7.5:
        return "Neutral to normal"
    if ph <= 8.5:
        return "Slightly alkaline"
    return "Strongly alkaline"


def _salinity_status(ec):
    if ec < 1.0:
        return "Normal"
    if ec < 2.0:
        return "Slight salinity risk"
    if ec < 4.0:
        return "Moderate salinity risk"
    return "High salinity risk"


def _oc_status(oc):
    if oc < 0.5:
        return "Low"
    if oc <= 0.75:
        return "Medium"
    return "High"


def _status(value, low, high):
    if value < low:
        return "Low"
    if value > high:
        return "High"
    return "Adequate"


def _nutrient_table(data):
    ranges = {
        "Nitrogen": (data["nitrogen"], 280, 560, "kg/ha"),
        "Phosphorus": (data["phosphorus"], 22, 56, "kg/ha"),
        "Potassium": (data["potassium"], 110, 280, "kg/ha"),
        "Sulphur": (data["sulphur"], 10, 20, "ppm"),
        "Zinc": (data["zinc"], 0.6, 1.2, "ppm"),
        "Iron": (data["iron"], 4.5, 10, "ppm"),
        "Boron": (data["boron"], 0.5, 1.0, "ppm"),
        "Copper": (data["copper"], 0.2, 1.0, "ppm"),
        "Manganese": (data["manganese"], 2.0, 5.0, "ppm"),
    }
    rows = []
    for nutrient, (value, low, high, unit) in ranges.items():
        rows.append({
            "Nutrient": nutrient,
            "Value": value,
            "Unit": unit,
            "Status": _status(value, low, high),
            "Low threshold": low,
            "High threshold": high,
        })
    return rows


DEFICIENCY_INFO = {
    "Nitrogen": ("Yellowing of older leaves, pale crop, slow vegetative growth", "Low biomass, weak canopy development, lower yield potential"),
    "Phosphorus": ("Poor root growth, purple leaves, delayed maturity, weak seedlings", "Weak root system, poor establishment, poor flowering and fruiting"),
    "Potassium": ("Leaf edge burning, weak stems, poor stress tolerance", "Poor fruit quality, reduced disease resistance, lodging risk"),
    "Sulphur": ("Yellowing of younger leaves, weak protein formation", "Lower quality and reduced nitrogen-use efficiency"),
    "Zinc": ("Small leaves, interveinal chlorosis, stunted growth", "Poor enzyme activity, weak crop growth, poor grain/fruit setting"),
    "Iron": ("Interveinal chlorosis of young leaves", "Reduced chlorophyll formation and poor photosynthesis"),
    "Boron": ("Poor flowering, fruit cracking, hollow stem, poor pollen viability", "Poor fruit set, poor seed set, quality loss"),
    "Copper": ("Dieback, pale young leaves, weak reproductive growth", "Poor lignification and weak disease resistance"),
    "Manganese": ("Interveinal chlorosis with small necrotic spots", "Poor photosynthesis and weak metabolism"),
}


def _deficiencies(nutrient_rows, data):
    items = []
    symptoms = data.get("symptoms", [])
    for row in nutrient_rows:
        if row["Status"] == "Low":
            nutrient = row["Nutrient"]
            symptom, impact = DEFICIENCY_INFO[nutrient]
            severity = "High" if nutrient in ["Nitrogen", "Phosphorus", "Potassium", "Zinc", "Boron"] else "Medium"
            if nutrient == "Nitrogen" and "Yellow leaves" in symptoms:
                severity = "High"
            if nutrient == "Phosphorus" and ("Poor root growth" in symptoms or "Purple leaves" in symptoms):
                severity = "High"
            if nutrient == "Potassium" and "Leaf edge burning" in symptoms:
                severity = "High"
            if nutrient == "Boron" and ("Low flowering" in symptoms or "Poor fruiting" in symptoms):
                severity = "High"
            items.append({
                "nutrient": nutrient,
                "severity": severity,
                "reason": f"{nutrient} is below the general critical threshold. Entered value: {row['Value']} {row['Unit']}.",
                "symptoms": symptom,
                "impact": impact,
            })

    ph = data["ph"]
    if ph > 7.8 and not any(d["nutrient"] in ["Zinc", "Iron"] for d in items):
        items.append({
            "nutrient": "Zinc/Iron availability risk",
            "severity": "Medium",
            "reason": "Soil pH is alkaline, which can reduce zinc and iron availability even when values are not very low.",
            "symptoms": "Interveinal chlorosis, small leaves and stunted growth",
            "impact": "Lower chlorophyll formation and weak nutrient-use efficiency.",
        })
    if ph < 6.0 and not any(d["nutrient"] == "Phosphorus" for d in items):
        items.append({
            "nutrient": "Phosphorus availability risk",
            "severity": "Medium",
            "reason": "Acidic soil can reduce phosphorus availability and microbial performance.",
            "symptoms": "Poor root growth and weak establishment",
            "impact": "Weak early crop growth and delayed maturity.",
        })
    return items


def _prediction(data, site):
    model, encoder, feature_columns = _load_model()
    row = pd.DataFrame([{
        "crop_category": data["crop_category"],
        "ph": data["ph"],
        "ec": data["ec"],
        "organic_carbon": data["organic_carbon"],
        "nitrogen": data["nitrogen"],
        "phosphorus": data["phosphorus"],
        "potassium": data["potassium"],
        "zinc": data["zinc"],
        "iron": data["iron"],
        "rainfall": site["rainfall"],
        "temperature": site["temperature"],
    }])
    x = pd.get_dummies(row, columns=["crop_category"])
    x = x.reindex(columns=feature_columns, fill_value=0)
    pred = model.predict(x)[0]
    recommendation = encoder.inverse_transform([pred])[0]
    probabilities = []
    confidence = None
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(x)[0]
        classes = encoder.inverse_transform(model.classes_)
        probabilities = sorted(
            [{"recommendation": str(cls), "probability": round(float(prob) * 100, 2)} for cls, prob in zip(classes, probs)],
            key=lambda item: item["probability"],
            reverse=True,
        )[:5]
        confidence = probabilities[0]["probability"] if probabilities else None
    return recommendation, confidence, probabilities


def _microbe_card(name, score, why, targets, application, dose, benefit, caution):
    return {
        "name": name,
        "score": score,
        "why": why,
        "targets": targets,
        "application": application,
        "dose": dose,
        "benefit": benefit,
        "caution": caution,
    }


def _recommendation_cards(label, data, site, confidence):
    cards = []
    parts = label.split("+")
    for part in parts:
        if part in ["Azotobacter/Azospirillum", "Rhizobium"]:
            cards.append(_microbe_card(
                part + " SynCom",
                confidence or 80,
                "The ML model prioritized biological nitrogen support based on nitrogen status, crop type and site conditions.",
                "Low nitrogen, yellowing, weak vegetative growth",
                "Seed treatment, root dip, or soil application with compost/FYM.",
                "Use product label dose. For soil application, mix with well-decomposed compost/FYM.",
                "Supports nitrogen availability, root growth and early crop vigor.",
                "Avoid pesticide tank mixing and apply in moist soil."
            ))
        elif part == "PSB":
            cards.append(_microbe_card(
                "Phosphate Solubilizing Bacteria/Fungi SynCom",
                confidence or 78,
                "The ML model detected phosphorus limitation or pH-driven phosphorus fixation risk.",
                "Low phosphorus, poor root growth, purple leaves, weak flowering",
                "Seed treatment, root dip, or root-zone soil application.",
                "Use product label dose with compost/FYM as carrier.",
                "Improves phosphorus availability, root growth and establishment.",
                "Avoid direct mixing with strong chemicals or fresh pesticide solution."
            ))
        elif part == "KMB":
            cards.append(_microbe_card(
                "Potassium Mobilizing Bacteria SynCom",
                confidence or 75,
                "The ML model identified potassium support as useful for stress tolerance and crop quality.",
                "Low potassium, leaf edge burning, poor stress tolerance",
                "Root-zone soil application with compost/FYM.",
                "Use product label dose.",
                "Improves potassium availability, crop strength and fruit quality.",
                "Severe potassium deficiency may still require mineral correction."
            ))
        elif part == "ZSB":
            cards.append(_microbe_card(
                "Zinc Solubilizing Bacteria SynCom",
                confidence or 75,
                "The ML model detected zinc limitation or alkaline pH that can restrict zinc availability.",
                "Zinc deficiency, small leaves, stunting, chlorosis",
                "Soil application with compost/FYM or compatible liquid formulation.",
                "Use product label dose.",
                "Improves zinc uptake, enzyme activity and crop growth.",
                "Severe zinc deficiency may still need soil-test-based zinc correction."
            ))
        elif part == "Siderophore PGPR":
            cards.append(_microbe_card(
                "Siderophore-Producing PGPR SynCom",
                confidence or 72,
                "The model detected iron availability risk, commonly intensified by alkaline pH.",
                "Iron chlorosis, yellow young leaves, alkaline soil stress",
                "Root-zone soil application or compatible liquid formulation.",
                "Use product label dose.",
                "Supports iron availability and chlorophyll formation.",
                "Very alkaline soils may require additional agronomic correction."
            ))
        elif part == "Decomposer":
            cards.append(_microbe_card(
                "Decomposer + PGPR Soil Health SynCom",
                confidence or 70,
                "The model detected low organic carbon or weak soil biological activity risk.",
                "Low organic carbon, weak microbial activity, poor nutrient cycling",
                "Mix with well-decomposed compost/FYM and apply to moist soil.",
                "Use product label dose with compost/FYM carrier.",
                "Improves microbial survival, nutrient cycling and soil health.",
                "Do not apply in very dry soil."
            ))
        elif part == "Stress Tolerant PGPR":
            cards.append(_microbe_card(
                "Stress-Tolerant PGPR SynCom",
                confidence or 68,
                "The model detected salinity/EC stress risk that can reduce microbial and crop performance.",
                "Salinity stress, weak root activity, poor establishment",
                "Apply in moist root-zone with organic carrier.",
                "Use product label dose.",
                "Supports root resilience under stress.",
                "Improve drainage and irrigation quality where possible."
            ))
        elif part == "Moisture Support PGPR":
            cards.append(_microbe_card(
                "Moisture-Support PGPR + Mycorrhiza",
                confidence or 68,
                "The weather API shows low upcoming rainfall, so microbial activation depends on moisture management.",
                "Dry-week stress, poor microbial activation, weak root uptake",
                "Apply after light irrigation or with drip irrigation.",
                "Use product label dose.",
                "Improves root-zone activity when moisture is maintained.",
                "Do not apply in dry soil without irrigation."
            ))
        elif part == "Heat-Tolerant PGPR":
            cards.append(_microbe_card(
                "Heat-Tolerant PGPR SynCom",
                confidence or 65,
                "The weather API shows high temperature stress that may reduce microbial survival.",
                "Heat stress, weak crop vigor, microbial survival risk",
                "Apply during evening or early morning.",
                "Use product label dose.",
                "Supports root activity under higher temperature periods.",
                "Avoid hot afternoon application."
            ))

    if not cards:
        cards.append(_microbe_card(
            "General PGPR + Mycorrhiza Maintenance SynCom",
            confidence or 65,
            "The ML model did not detect a dominant deficiency, so a maintenance consortium is recommended.",
            "General soil health, root growth, nutrient-use efficiency",
            "Seed treatment or root-zone soil application with compost/FYM.",
            "Use product label dose.",
            "Maintains beneficial rhizosphere activity and root uptake.",
            "Do not replace soil-test-based nutrient management entirely."
        ))
    return cards


def _application_plan(data, site):
    plan = []
    if data["crop_stage"] in ["Seedling", "Vegetative"]:
        plan.append("Use seed treatment or seedling root dip for early-stage establishment.")
    else:
        plan.append("Use root-zone soil application or drip-compatible liquid formulation; avoid root disturbance.")

    if data["organic_carbon"] < 0.5 or data["organic_manure"] in ["Yes", "Planned"]:
        plan.append("Mix microbial product with well-decomposed compost/FYM as carrier to improve survival.")

    if site["rainfall"] < 5:
        plan.append("Irrigate lightly after application because the 7-day rainfall forecast is low.")
    elif site["rainfall"] > 35:
        plan.append("Avoid application immediately before heavy rainfall to reduce wash-off/leaching.")
    else:
        plan.append("Upcoming moisture conditions are suitable for microbial activation.")

    plan.append("Apply during morning/evening and avoid strong sunlight or pesticide tank mixing.")
    return " ".join(plan)


def analyze_farm_input(data):
    site = get_site_data(data.get("location") or "")
    nutrient_rows = _nutrient_table(data)
    deficiencies = _deficiencies(nutrient_rows, data)
    recommendation_label, confidence, probabilities = _prediction(data, site)

    low_count = sum(1 for row in nutrient_rows if row["Status"] == "Low")
    if data["ec"] >= 2.0 or low_count >= 4:
        overall_risk = "High"
    elif data["ec"] >= 1.0 or low_count >= 2:
        overall_risk = "Medium"
    else:
        overall_risk = "Low"

    cautions = [

        "Use biofertilizers before expiry and store away from heat/direct sunlight.",
        "Do not mix live microbial inoculants directly with fungicides, bactericides or strong pesticide solutions.",
    ]

    if data["ph"] < 5.5:
        cautions.append("Strong acidity may reduce microbial performance; consider local liming advice.")
    if data["ph"] > 8.5:
        cautions.append("Strong alkalinity can reduce micronutrient availability; improve organic matter and reclamation.")
    if data["ec"] >= 2.0:
        cautions.append("Salinity can reduce microbial survival; improve drainage and irrigation quality.")
    if site["rainfall"] < 5:
        cautions.append("Low rainfall forecast: irrigate after application to activate microbes.")
    if site["temperature"] > 36:
        cautions.append("High temperature forecast: apply in morning/evening to protect microbes.")

    return {
        "soil_condition": {
            "ph_status": _ph_status(data["ph"]),
            "salinity_status": _salinity_status(data["ec"]),
            "organic_carbon_status": _oc_status(data["organic_carbon"]),
            "soil_type": data["soil_type"],
        },
        "nutrient_table": nutrient_rows,
        "deficiencies": deficiencies,
        "recommendations": _recommendation_cards(recommendation_label, data, site, confidence),
        "application_plan": _application_plan(data, site),
        "overall_risk": overall_risk,
        "cautions": cautions,
        "ml_prediction": {
            "label": recommendation_label,
            "confidence": confidence,
            "probabilities": probabilities,
        },
        "site_api": site,
    }


def generate_text_report(data, result):
    site = result.get("site_api", {})
    ml = result.get("ml_prediction", {})
    lines = []
    lines.append("AI-Based SynCom Biofertilizer Prescription Report")
    lines.append("=" * 58)
    lines.append("")
    lines.append("Location and API Context")
    lines.append("-" * 25)
    lines.append(f"Input location: {data.get('location')}")
    lines.append(f"Resolved location: {site.get('location_name')}")
    lines.append(f"Latitude: {site.get('latitude')}")
    lines.append(f"Longitude: {site.get('longitude')}")
    lines.append(f"7-day rainfall forecast: {site.get('rainfall')} mm")
    lines.append(f"Average max temperature: {site.get('temperature')} C")
    lines.append(f"SoilGrids estimated pH: {site.get('api_soil_ph')}")

    lines.append("")
    lines.append("Crop and Farm")
    lines.append("-" * 25)
    for key in ["crop", "crop_category", "crop_stage", "season", "soil_type", "irrigation", "farm_area", "area_unit", "previous_crop", "organic_manure"]:
        lines.append(f"{key.replace('_',' ').title()}: {data.get(key)}")

    lines.append("")
    lines.append("Soil Condition")
    lines.append("-" * 25)
    for k, v in result["soil_condition"].items():
        lines.append(f"{k.replace('_',' ').title()}: {v}")
    lines.append(f"Overall Risk: {result['overall_risk']}")

    lines.append("")
    lines.append("Nutrient Status")
    lines.append("-" * 25)
    for row in result["nutrient_table"]:
        lines.append(f"{row['Nutrient']}: {row['Value']} {row['Unit']} - {row['Status']}")

    lines.append("")
    lines.append("ML Prediction")
    lines.append("-" * 25)
    lines.append(f"Predicted SynCom label: {ml.get('label')}")
    lines.append(f"Confidence: {ml.get('confidence')}%")

    lines.append("")
    lines.append("Deficiency Analysis")
    lines.append("-" * 25)
    if result["deficiencies"]:
        for d in result["deficiencies"]:
            lines.append(f"{d['nutrient']} deficiency - {d['severity']}")
            lines.append(f"Reason: {d['reason']}")
            lines.append(f"Possible symptoms: {d['symptoms']}")
            lines.append(f"Impact: {d['impact']}")
            lines.append("")
    else:
        lines.append("No major deficiency detected.")

    lines.append("")
    lines.append("Recommended SynCom Stack")
    lines.append("-" * 25)
    for rec in result["recommendations"]:
        lines.append(f"{rec['name']} | Score: {rec.get('score')}")
        lines.append(f"Why: {rec['why']}")
        lines.append(f"Targets: {rec['targets']}")
        lines.append(f"Application: {rec['application']}")
        lines.append(f"Dose: {rec['dose']}")
        lines.append(f"Benefit: {rec['benefit']}")
        lines.append(f"Caution: {rec['caution']}")
        lines.append("")

    lines.append("Application Plan")
    lines.append("-" * 25)
    lines.append(result["application_plan"])

    lines.append("")
    lines.append("Cautions")
    lines.append("-" * 25)
    for caution in result["cautions"]:
        lines.append(f"- {caution}")

    return "\n".join(lines)

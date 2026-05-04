
def status_low_medium_high(value, low, high):
    if value < low:
        return "Low"
    if value > high:
        return "High"
    return "Adequate"

def ph_status(ph):
    if ph < 5.5: return "Strongly acidic"
    if ph < 6.5: return "Slightly acidic"
    if ph <= 7.5: return "Neutral to normal"
    if ph <= 8.5: return "Slightly alkaline"
    return "Strongly alkaline"

def salinity_status(ec):
    if ec < 1.0: return "Normal"
    if ec < 2.0: return "Slight salinity risk"
    if ec < 4.0: return "Moderate salinity risk"
    return "High salinity risk"

def organic_carbon_status(oc):
    if oc < 0.5: return "Low"
    if oc <= 0.75: return "Medium"
    return "High"

def nutrient_status(data):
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
            "Status": status_low_medium_high(value, low, high),
            "Critical low threshold": low,
            "High threshold": high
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

def detect_deficiencies(rows, symptoms):
    deficiencies = []
    for row in rows:
        if row["Status"] == "Low":
            nutrient = row["Nutrient"]
            symptom, impact = DEFICIENCY_INFO[nutrient]
            severity = "High" if nutrient in ["Nitrogen", "Phosphorus", "Potassium", "Zinc", "Boron"] else "Medium"
            if nutrient == "Nitrogen" and "Yellow leaves" in symptoms: severity = "High"
            if nutrient == "Phosphorus" and ("Poor root growth" in symptoms or "Purple leaves" in symptoms): severity = "High"
            if nutrient == "Potassium" and "Leaf edge burning" in symptoms: severity = "High"
            if nutrient == "Boron" and ("Low flowering" in symptoms or "Poor fruiting" in symptoms): severity = "High"
            deficiencies.append({
                "nutrient": nutrient,
                "severity": severity,
                "reason": f"{nutrient} is below the general critical threshold. Entered value: {row['Value']} {row['Unit']}.",
                "symptoms": symptom,
                "impact": impact
            })
    return deficiencies

def crop_specific_nitrogen_fixer(crop_category):
    if crop_category == "Pulse/Legume":
        return {
            "name": "Rhizobium Nitrogen-Fixing SynCom",
            "why": "Legume crops form nodules with Rhizobium, which supports biological nitrogen fixation.",
            "targets": "Nitrogen deficiency, weak nodulation, poor vegetative growth",
            "application": "Seed treatment before sowing or root dipping for transplanted legumes.",
            "dose": "Use label dose; apply as seed treatment before sowing.",
            "benefit": "Improves biological nitrogen fixation and reduces synthetic nitrogen dependency.",
            "caution": "Use crop-specific Rhizobium strain. Avoid direct mixing with fungicides."
        }
    if crop_category in ["Cereal", "Sugar crop"]:
        name = "Azospirillum + Azotobacter SynCom"
    else:
        name = "Azotobacter Nitrogen-Fixing SynCom"
    return {
        "name": name,
        "why": "Nitrogen is low. These microbes support associative/free-living nitrogen fixation and root growth.",
        "targets": "Low nitrogen, yellowing, weak vegetative growth",
        "application": "Seed treatment, seedling root dip, soil application with compost/FYM, or compatible drip formulation.",
        "dose": "Use label dose; mix with well-decomposed compost/FYM for soil application.",
        "benefit": "Supports nitrogen availability, root growth, and early crop vigor.",
        "caution": "Best performance needs moisture, organic matter, and no harsh pesticide tank mix."
    }

def build_recommendations(data, deficiencies):
    names = [d["nutrient"] for d in deficiencies]
    recs = []
    if "Nitrogen" in names:
        recs.append(crop_specific_nitrogen_fixer(data["crop_category"]))
    if "Phosphorus" in names or data["ph"] > 7.5 or data["ph"] < 6.0:
        recs.append({"name":"Phosphate Solubilizing Bacteria/Fungi SynCom","why":"Phosphorus is low or fixed due to pH. PSB/PSF convert unavailable phosphorus into plant-available forms.","targets":"Low phosphorus, poor root growth, purple leaves, weak flowering","application":"Seed treatment, root dipping, or root-zone soil application with compost.","dose":"Use label dose; compost/FYM improves establishment.","benefit":"Improves phosphorus availability, root growth, flowering, and establishment.","caution":"Do not mix with highly alkaline chemicals or fresh pesticide solution."})
    if "Potassium" in names:
        recs.append({"name":"Potassium Mobilizing Bacteria SynCom","why":"Potassium is low. K-mobilizers help release fixed potassium from soil minerals.","targets":"Low potassium, leaf edge burning, poor stress tolerance","application":"Root-zone soil application with compost/FYM or compatible drip formulation.","dose":"Use label dose; repeat only if product label recommends.","benefit":"Improves potassium availability, stress tolerance, and fruit quality.","caution":"May not fully replace potassium fertilizer in severe deficiency."})
    if "Zinc" in names:
        recs.append({"name":"Zinc Solubilizing Bacteria SynCom","why":"Zinc is below critical level. Zinc solubilizers improve zinc availability in the rhizosphere.","targets":"Zinc deficiency, small leaves, stunting, chlorosis","application":"Soil application with compost/FYM or drip application if supported.","dose":"Use label dose with organic matter carrier.","benefit":"Improves zinc uptake, enzyme activity, and crop growth.","caution":"Severe zinc deficiency may still need soil-test-based zinc sulphate correction."})
    if "Iron" in names or data["ph"] > 7.8:
        recs.append({"name":"Siderophore-Producing PGPR SynCom","why":"Iron availability is low or restricted in alkaline soil; siderophore-producing microbes support iron acquisition.","targets":"Iron chlorosis, yellow young leaves, alkaline soil stress","application":"Root-zone soil application or compatible liquid formulation.","dose":"Use label dose.","benefit":"Supports iron availability and chlorophyll formation.","caution":"Very alkaline soils may need additional agronomic correction."})
    if "Boron" in names:
        recs.append({"name":"Mycorrhiza + PGPR Uptake Support Package","why":"Boron is low and flowering/fruiting may be affected. Microbial root support improves exploration, while mineral boron must be handled carefully.","targets":"Poor flowering, poor fruit set, fruit cracking","application":"Soil application with compost/FYM; follow local boron correction advice.","dose":"Use label dose for microbial product. Boron mineral dose must be soil-test based.","benefit":"Improves root activity and nutrient uptake around flowering/fruiting.","caution":"Boron has a narrow safe range. Do not overdose."})
    if data["organic_carbon"] < 0.5 or "Improve soil health" in data["goal"]:
        recs.append({"name":"Decomposer + PGPR Soil Health SynCom","why":"Organic carbon is low or soil health is a goal. Decomposer microbes and PGPR improve rhizosphere activity.","targets":"Low organic carbon, poor soil biology, weak root-zone activity","application":"Mix with well-decomposed compost/FYM and apply to moist soil.","dose":"Use label dose with compost/FYM carrier.","benefit":"Improves microbial activity, nutrient cycling, and long-term soil health.","caution":"Avoid very dry soil; maintain moisture after application."})
    if "Root rot signs" in data["symptoms"] or "Improve disease resistance" in data["goal"]:
        recs.append({"name":"Trichoderma + Bacillus Biocontrol SynCom","why":"Root rot/disease pressure is suspected. Trichoderma and Bacillus can support pathogen suppression and root health.","targets":"Root rot signs, weak seedlings, disease-prone soil","application":"Seed treatment, nursery media treatment, root dip, or soil application.","dose":"Use label dose.","benefit":"Supports root protection and healthier establishment.","caution":"Preventive/supportive, not a guaranteed cure for severe disease."})
    if not recs:
        recs.append({"name":"General PGPR + Mycorrhiza Maintenance SynCom","why":"No major deficiency detected. A maintenance consortium supports root growth and nutrient-use efficiency.","targets":"General soil health, root growth, nutrient-use efficiency","application":"Seed treatment or soil application with compost/FYM.","dose":"Use label dose.","benefit":"Maintains beneficial rhizosphere activity.","caution":"Do not replace soil-test-based nutrient management entirely."})
    unique, seen = [], set()
    for r in recs:
        if r["name"] not in seen:
            unique.append(r); seen.add(r["name"])
    return unique

def build_application_plan(data, recommendations):
    parts = []
    if data["crop_stage"] in ["Seedling", "Vegetative"]:
        parts.append("Use seed treatment or seedling root dip for early-stage establishment.")
    if data["crop_stage"] in ["Flowering", "Fruiting"]:
        parts.append("Use root-zone soil application or drip-compatible liquid formulation; avoid root disturbance.")
    if data["organic_manure"] in ["Yes", "Planned"]:
        parts.append("Mix microbial product with well-decomposed compost/FYM as carrier.")
    else:
        parts.append("Add compost/FYM to improve microbial survival, especially when organic carbon is low.")
    if data["irrigation"] == "Drip irrigation":
        parts.append("Use only drip-compatible liquid formulations and flush the drip system after application.")
    parts.append("Apply in moist soil during morning/evening. Avoid strong sunlight, pesticide tank-mix, and waterlogging.")
    return " ".join(parts)

def analyze_farm_input(data):
    rows = nutrient_status(data)
    deficiencies = detect_deficiencies(rows, data["symptoms"])
    low_count = sum(1 for r in rows if r["Status"] == "Low")
    if data["ec"] >= 2.0 or low_count >= 4: risk = "High"
    elif data["ec"] >= 1.0 or low_count >= 2: risk = "Medium"
    else: risk = "Low"
    cautions = [
        "Use biofertilizers before expiry and store away from heat/direct sunlight.",
        "Do not mix live microbial inoculants directly with chemical fungicides or strong pesticide solutions.",
        "Maintain soil moisture after application.",
        "For severe deficiency, biofertilizer alone may not be enough; use soil-test-based nutrient correction."
    ]
    if data["ph"] < 5.5: cautions.append("Strong acidity may reduce microbial performance; consider local lime recommendation.")
    if data["ph"] > 8.5: cautions.append("Strong alkalinity can reduce micronutrient availability; improve organic matter and reclamation.")
    if data["ec"] >= 2.0: cautions.append("Salinity can reduce microbial survival; improve drainage and water quality.")
    return {
        "soil_condition": {"ph_status": ph_status(data["ph"]), "salinity_status": salinity_status(data["ec"]), "organic_carbon_status": organic_carbon_status(data["organic_carbon"]), "soil_type": data["soil_type"]},
        "nutrient_table": rows,
        "deficiencies": deficiencies,
        "recommendations": build_recommendations(data, deficiencies),
        "application_plan": build_application_plan(data, []),
        "overall_risk": risk,
        "cautions": cautions,
    }

def generate_text_report(data, result):
    lines = ["AI-Based SynCom Biofertilizer Prescription Report", "="*55, ""]
    lines.append("Farm & Crop Details")
    lines.append("-"*25)
    for key in ["crop","crop_category","crop_stage","season","location","soil_type","irrigation","farm_area","area_unit","previous_crop","organic_manure"]:
        lines.append(f"{key.replace('_',' ').title()}: {data.get(key)}")
    lines += ["", "Soil Condition", "-"*25]
    for k,v in result["soil_condition"].items():
        lines.append(f"{k.replace('_',' ').title()}: {v}")
    lines.append(f"Overall Risk: {result['overall_risk']}")
    lines += ["", "Nutrient Status", "-"*25]
    for row in result["nutrient_table"]:
        lines.append(f"{row['Nutrient']}: {row['Value']} {row['Unit']} - {row['Status']}")
    lines += ["", "Deficiency Analysis", "-"*25]
    if result["deficiencies"]:
        for d in result["deficiencies"]:
            lines += [f"{d['nutrient']} deficiency - {d['severity']}", f"Reason: {d['reason']}", f"Symptoms: {d['symptoms']}", f"Impact: {d['impact']}", ""]
    else:
        lines.append("No major deficiency detected.")
    lines += ["", "Recommended SynCom Biofertilizer", "-"*25]
    for rec in result["recommendations"]:
        lines += [rec["name"], f"Why: {rec['why']}", f"Targets: {rec['targets']}", f"Application: {rec['application']}", f"Dose: {rec['dose']}", f"Benefit: {rec['benefit']}", f"Caution: {rec['caution']}", ""]
    lines += ["Application Plan", "-"*25, result["application_plan"], "", "General Cautions", "-"*25]
    lines += [f"- {c}" for c in result["cautions"]]
    return "\n".join(lines)

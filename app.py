
from datetime import datetime
import streamlit as st
from engine.ml_prescription_engine import analyze_farm_input, generate_text_report

st.set_page_config(
    page_title="SynCom AI Prescription Engine",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
div[data-testid="stMetricValue"] {
    font-size: 20px !important;
    line-height: 1.15 !important;
    white-space: normal !important;
    overflow-wrap: anywhere !important;
}
div[data-testid="stMetricLabel"] {
    white-space: normal !important;
}
</style>
""", unsafe_allow_html=True)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800;900&family=DM+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3, h4, h5, h6,
.hero h1, .section-title {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at top left, rgba(217, 119, 6, 0.14), transparent 38%),
        radial-gradient(ellipse at bottom right, rgba(120, 53, 15, 0.18), transparent 36%),
        linear-gradient(150deg, #0f0a04 0%, #1a1005 40%, #100c04 100%);
    color: #fef3c7;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(28, 17, 4, 0.98), rgba(18, 10, 2, 0.98));
    border-right: 1px solid rgba(251, 191, 36, 0.18);
}

[data-testid="stHeader"] {
    background: rgba(0, 0, 0, 0);
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1320px;
}

.hero {
    padding: 34px 38px;
    border-radius: 28px;
    background:
        linear-gradient(135deg, rgba(217, 119, 6, 0.22), rgba(180, 83, 9, 0.14)),
        rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(251, 191, 36, 0.28);
    box-shadow: 0 24px 80px rgba(0, 0, 0, 0.35);
    margin-bottom: 24px;
}

.hero h1 {
    font-family: 'Poppins', sans-serif;
    font-size: 48px;
    line-height: 1.05;
    margin-bottom: 10px;
    font-weight: 900;
    letter-spacing: -1.5px;
    color: #fef3c7;
}

.hero p {
    color: #fde68a;
    font-size: 17px;
    max-width: 860px;
    margin-bottom: 0;
}

.pill-row {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 22px;
}

.pill {
    padding: 8px 14px;
    border-radius: 999px;
    background: rgba(251, 191, 36, 0.12);
    border: 1px solid rgba(251, 191, 36, 0.28);
    color: #fef3c7;
    font-size: 13px;
    font-weight: 600;
    font-family: 'DM Sans', sans-serif;
}

.glass-card {
    padding: 22px;
    border-radius: 22px;
    background: rgba(255, 255, 255, 0.045);
    border: 1px solid rgba(251, 191, 36, 0.16);
    box-shadow: 0 16px 50px rgba(0, 0, 0, 0.28);
    margin-bottom: 16px;
}

.result-card {
    padding: 20px;
    border-radius: 20px;
    background: linear-gradient(135deg, rgba(180, 83, 9, 0.18), rgba(146, 64, 14, 0.12));
    border: 1px solid rgba(251, 191, 36, 0.2);
    min-height: 140px;
}

.metric-label {
    color: #fcd34d;
    font-size: 13px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: .08em;
    font-family: 'DM Sans', sans-serif;
}

.metric-value {
    color: #fef9ee;
    font-size: 26px;
    font-weight: 800;
    margin-top: 6px;
    font-family: 'Poppins', sans-serif;
}

.badge-high, .badge-medium, .badge-low, .badge-good {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 800;
    margin-left: 8px;
    font-family: 'DM Sans', sans-serif;
}

.badge-high { background: rgba(239, 68, 68, 0.20); color: #fecaca; border: 1px solid rgba(248, 113, 113, 0.35); }
.badge-medium { background: rgba(245, 158, 11, 0.22); color: #fde68a; border: 1px solid rgba(251, 191, 36, 0.40); }
.badge-low, .badge-good { background: rgba(217, 119, 6, 0.22); color: #fef3c7; border: 1px solid rgba(251, 191, 36, 0.40); }

.section-title {
    font-family: 'Poppins', sans-serif;
    font-size: 25px;
    font-weight: 800;
    margin: 30px 0 14px 0;
    color: #fef3c7;
}

.small-muted {
    color: #fcd34d;
    font-size: 14px;
    font-family: 'DM Sans', sans-serif;
}

div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.045);
    border: 1px solid rgba(251,191,36,0.18);
    padding: 16px;
    border-radius: 18px;
}

.stButton > button {
    width: 100%;
    border-radius: 16px;
    min-height: 52px;
    background: linear-gradient(135deg, #d97706, #b45309);
    color: #fffbeb;
    border: 0;
    font-weight: 800;
    font-size: 16px;
    font-family: 'Poppins', sans-serif;
    box-shadow: 0 12px 32px rgba(217, 119, 6, 0.32);
}

.stDownloadButton > button {
    border-radius: 14px;
    min-height: 46px;
    background: rgba(251, 191, 36, 0.12);
    color: #fef3c7;
    border: 1px solid rgba(251, 191, 36, 0.28);
    font-weight: 700;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stDataFrame"] {
    border-radius: 18px;
    overflow: hidden;
}

hr {
    border-color: rgba(251,191,36,0.13);
}

/* Soil Health Gauge styles */
.gauge-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 22px 16px 16px;
    border-radius: 22px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(251,191,36,0.18);
    box-shadow: 0 12px 40px rgba(0,0,0,0.24);
    margin-bottom: 20px;
}

.gauge-title {
    font-family: 'Poppins', sans-serif;
    font-size: 17px;
    font-weight: 700;
    color: #fef3c7;
    margin-bottom: 10px;
    letter-spacing: -0.3px;
}

.gauge-score {
    font-family: 'Poppins', sans-serif;
    font-size: 42px;
    font-weight: 900;
    margin-top: 4px;
}

.gauge-label {
    font-family: 'DM Sans', sans-serif;
    font-size: 13px;
    font-weight: 600;
    color: #fcd34d;
    margin-top: 4px;
    text-transform: uppercase;
    letter-spacing: .08em;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🌾 SynCom AI Prescription Engine</h1>
    <p>Premium decision-support dashboard for site-specific biofertilizer recommendation, soil condition scoring, nutrient deficiency analysis, and application planning.</p>
    <div class="pill-row">
        <span class="pill">Soil Diagnostics</span>
        <span class="pill">NPK + Micronutrients</span>
        <span class="pill">SynCom Recommendation</span>
        <span class="pill">Deficiency Reasoning</span>
        <span class="pill">Report Export</span>
        <span class="pill">🧪 Soil Health Score</span>
    </div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🌾 Farm Profile")
    crop = st.text_input("Crop name", value="Tomato")
    crop_category = st.selectbox("Crop category", ["Cereal", "Pulse/Legume", "Oilseed", "Vegetable", "Fruit", "Sugar crop", "Plantation crop", "Other"], index=3)
    crop_stage = st.selectbox("Crop stage", ["Seedling", "Vegetative", "Flowering", "Fruiting", "Harvest/late stage"])
    season = st.selectbox("Season", ["Kharif", "Rabi", "Zaid", "Perennial/Other"])
    location = st.text_input("Location / district")
    soil_type = st.selectbox("Soil type", ["Sandy", "Loamy", "Clay", "Black cotton soil", "Red soil", "Alluvial", "Laterite", "Unknown"])
    irrigation = st.selectbox("Irrigation type", ["Rainfed", "Flood irrigation", "Drip irrigation", "Sprinkler", "Other"])
    farm_area = st.number_input("Farm area", min_value=0.01, value=1.0, step=0.1)
    area_unit = st.selectbox("Area unit", ["acre", "hectare"])
    previous_crop = st.text_input("Previous crop")
    organic_manure = st.selectbox("Organic manure/compost used?", ["No", "Yes", "Planned"])

tab1, tab2, tab3 = st.tabs(["🧪 Soil Test", "🌱 Crop Symptoms", "📊 Prescription"])

with tab1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### Soil chemistry inputs")
    c1, c2, c3 = st.columns(3)
    with c1:
        ph = st.number_input("pH", 0.0, 14.0, 7.2, 0.1)
        ec = st.number_input("EC (dS/m)", min_value=0.0, value=0.4, step=0.1)
        organic_carbon = st.number_input("Organic Carbon (%)", min_value=0.0, value=0.45, step=0.05)
    with c2:
        nitrogen = st.number_input("Available Nitrogen N (kg/ha)", min_value=0.0, value=220.0, step=5.0)
        phosphorus = st.number_input("Available Phosphorus P (kg/ha)", min_value=0.0, value=18.0, step=1.0)
        potassium = st.number_input("Available Potassium K (kg/ha)", min_value=0.0, value=180.0, step=5.0)
    with c3:
        sulphur = st.number_input("Sulphur S (ppm)", min_value=0.0, value=8.0, step=0.5)
        zinc = st.number_input("Zinc Zn (ppm)", min_value=0.0, value=0.45, step=0.05)
        iron = st.number_input("Iron Fe (ppm)", min_value=0.0, value=4.0, step=0.1)
    c4, c5, c6 = st.columns(3)
    with c4:
        boron = st.number_input("Boron B (ppm)", min_value=0.0, value=0.4, step=0.05)
    with c5:
        copper = st.number_input("Copper Cu (ppm)", min_value=0.0, value=0.3, step=0.05)
    with c6:
        manganese = st.number_input("Manganese Mn (ppm)", min_value=0.0, value=2.0, step=0.1)
    st.markdown('</div>', unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### Crop observation inputs")
    symptoms = st.multiselect(
        "Observed symptoms",
        ["Yellow leaves", "Purple leaves", "Poor root growth", "Stunted growth", "Leaf edge burning", "Low flowering", "Poor fruiting", "Weak seedlings", "Root rot signs", "Patchy crop growth", "No visible symptoms"],
        default=["Yellow leaves", "Poor root growth"]
    )
    goal = st.multiselect(
        "Management goal",
        ["Improve yield", "Improve root growth", "Improve nutrient availability", "Improve soil health", "Reduce chemical fertilizer dependency", "Recover weak crop", "Improve disease resistance"],
        default=["Improve nutrient availability", "Improve soil health"]
    )
    st.markdown('</div>', unsafe_allow_html=True)


# ── NEW FEATURE: Soil Health Score Gauge ────────────────────────────────────
def compute_soil_health_score(ph, ec, organic_carbon, nitrogen, phosphorus, potassium,
                               sulphur, zinc, iron, boron, copper, manganese):
    """Score 0-100. Higher = healthier soil. Based on agronomic threshold rules."""
    score = 0
    # pH (optimal 6.0-7.5 → 20 pts)
    if 6.0 <= ph <= 7.5:
        score += 20
    elif 5.5 <= ph < 6.0 or 7.5 < ph <= 8.0:
        score += 12
    elif 5.0 <= ph < 5.5 or 8.0 < ph <= 8.5:
        score += 5
    # EC (< 0.8 → 10 pts)
    if ec < 0.8:
        score += 10
    elif ec < 1.5:
        score += 5
    # Organic Carbon (> 0.75 → 15 pts)
    if organic_carbon >= 0.75:
        score += 15
    elif organic_carbon >= 0.5:
        score += 8
    elif organic_carbon >= 0.3:
        score += 3
    # N: >280 → 10, >180 → 6, else 2
    score += 10 if nitrogen > 280 else (6 if nitrogen > 180 else 2)
    # P: >25 → 10, >15 → 6, else 2
    score += 10 if phosphorus > 25 else (6 if phosphorus > 15 else 2)
    # K: >200 → 10, >120 → 6, else 2
    score += 10 if potassium > 200 else (6 if potassium > 120 else 2)
    # Micronutrients – up to 25 pts total
    score += 5 if sulphur >= 10 else (2 if sulphur >= 5 else 0)
    score += 5 if zinc >= 0.6 else (2 if zinc >= 0.35 else 0)
    score += 5 if iron >= 4.5 else (2 if iron >= 2.5 else 0)
    score += 5 if boron >= 0.5 else (2 if boron >= 0.3 else 0)
    score += 5 if copper >= 0.4 else (2 if copper >= 0.2 else 0)
    return min(score, 100)

def gauge_color(score):
    if score >= 75:
        return "#4ade80", "Excellent"
    elif score >= 55:
        return "#fbbf24", "Moderate"
    elif score >= 35:
        return "#f97316", "Poor"
    else:
        return "#ef4444", "Critical"

_score = compute_soil_health_score(ph, ec, organic_carbon, nitrogen, phosphorus, potassium,
                                    sulphur, zinc, iron, boron, copper, manganese)
_color, _label = gauge_color(_score)

# Gauge arc SVG (semicircle)
_angle = (_score / 100) * 180  # 0-180 degrees
import math
_rad = math.radians(180 - _angle)
_cx, _cy, _r = 110, 95, 80
_ex = _cx + _r * math.cos(_rad)
_ey = _cy - _r * math.sin(_rad)
_large = 1 if _angle > 180 else 0

st.markdown(f"""
<div class="gauge-container">
  <div class="gauge-title">🧪 Soil Health Score</div>
  <svg viewBox="0 0 220 115" width="240" xmlns="http://www.w3.org/2000/svg">
    <!-- Background arc -->
    <path d="M 30 95 A 80 80 0 0 1 190 95"
          fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="16" stroke-linecap="round"/>
    <!-- Colored score arc -->
    <path d="M 30 95 A 80 80 0 {_large} 1 {_ex:.2f} {_ey:.2f}"
          fill="none" stroke="{_color}" stroke-width="16" stroke-linecap="round"
          style="filter: drop-shadow(0 0 6px {_color}88);"/>
    <!-- Tick marks -->
    {"".join([
        f'<line x1="{_cx + (_r-8)*math.cos(math.radians(180 - i*36)):.1f}" '
        f'y1="{_cy - (_r-8)*math.sin(math.radians(180 - i*36)):.1f}" '
        f'x2="{_cx + (_r+2)*math.cos(math.radians(180 - i*36)):.1f}" '
        f'y2="{_cy - (_r+2)*math.sin(math.radians(180 - i*36)):.1f}" '
        f'stroke="rgba(255,255,255,0.18)" stroke-width="1.5"/>'
        for i in range(1, 5)
    ])}
    <!-- Score labels -->
    <text x="22" y="112" fill="rgba(255,255,255,0.4)" font-size="9" font-family="DM Sans,sans-serif">0</text>
    <text x="103" y="15" fill="rgba(255,255,255,0.4)" font-size="9" font-family="DM Sans,sans-serif" text-anchor="middle">50</text>
    <text x="192" y="112" fill="rgba(255,255,255,0.4)" font-size="9" font-family="DM Sans,sans-serif" text-anchor="end">100</text>
    <!-- Center score -->
    <text x="110" y="88" fill="{_color}" font-size="28" font-weight="900"
          font-family="Poppins,sans-serif" text-anchor="middle">{_score}</text>
    <text x="110" y="108" fill="rgba(255,255,255,0.5)" font-size="9"
          font-family="DM Sans,sans-serif" text-anchor="middle">/ 100</text>
  </svg>
  <div class="gauge-label" style="color:{_color};">{_label}</div>
  <div style="font-family:'DM Sans',sans-serif; font-size:12px; color:rgba(255,255,255,0.4); margin-top:6px;">Updates live as you adjust soil inputs</div>
</div>
""", unsafe_allow_html=True)
# ────────────────────────────────────────────────────────────────────────────

data = {
    "crop": crop, "crop_category": crop_category, "crop_stage": crop_stage, "season": season,
    "location": location, "soil_type": soil_type, "irrigation": irrigation, "farm_area": farm_area,
    "area_unit": area_unit, "previous_crop": previous_crop, "organic_manure": organic_manure,
    "ph": ph, "ec": ec, "organic_carbon": organic_carbon,
    "nitrogen": nitrogen, "phosphorus": phosphorus, "potassium": potassium,
    "sulphur": sulphur, "zinc": zinc, "iron": iron, "boron": boron, "copper": copper, "manganese": manganese,
    "symptoms": symptoms, "goal": goal,
}

with tab3:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### Generate farm-specific prescription")
    st.markdown('<p class="small-muted">The engine analyzes soil-test values, symptoms, crop type, live site API data, and a trained ML model before generating the SynCom recommendation.</p>', unsafe_allow_html=True)
    run = st.button("Generate Premium Prescription", type="primary")
    st.markdown('</div>', unsafe_allow_html=True)

    if run:
        result = analyze_farm_input(data)

        site_api = result.get("site_api", {})
        ml_prediction = result.get("ml_prediction", {})

        st.markdown('<div class="section-title">Live API + ML Context</div>', unsafe_allow_html=True)
        a1, a2, a3, a4 = st.columns(4)
        a1.metric("Resolved Location", site_api.get("location_name", "N/A"))
        a2.metric("7-day Rainfall", f"{site_api.get('rainfall', 'N/A')} mm")
        a3.metric("Avg Max Temp", f"{site_api.get('temperature', 'N/A')} °C")

        soil_ph = site_api.get("api_soil_ph")
        if soil_ph is not None:
            st.info(f"SoilGrids estimated pH near this location: {soil_ph}. Your entered pH is used for the final ML prescription.")

        st.markdown('<div class="section-title">Executive Soil Summary</div>', unsafe_allow_html=True)
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("pH", result["soil_condition"]["ph_status"])
        s2.metric("EC / Salinity", result["soil_condition"]["salinity_status"])
        s3.metric("Organic Carbon", result["soil_condition"]["organic_carbon_status"])
        s4.metric("Risk Level", result["overall_risk"])

        st.markdown('<div class="section-title">Nutrient Intelligence</div>', unsafe_allow_html=True)
        st.dataframe(result["nutrient_table"], use_container_width=True, hide_index=True)

        st.markdown('<div class="section-title">Detected Deficiencies</div>', unsafe_allow_html=True)
        if result["deficiencies"]:
            for item in result["deficiencies"]:
                badge = "badge-high" if item["severity"] == "High" else "badge-medium"
                st.markdown(f"""
                <div class="glass-card">
                    <h3>{item['nutrient']} Deficiency <span class="{badge}">{item['severity']}</span></h3>
                    <p><b>Why detected:</b> {item['reason']}</p>
                    <p><b>Likely field symptoms:</b> {item['symptoms']}</p>
                    <p><b>Crop impact:</b> {item['impact']}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<div class="glass-card"><h3>No major deficiency detected <span class="badge-good">GOOD</span></h3><p>Entered values and API context do not show a major nutrient deficiency.</p></div>', unsafe_allow_html=True)

        st.markdown('<div class="section-title">Recommended SynCom Stack</div>', unsafe_allow_html=True)
        for i, rec in enumerate(result["recommendations"], start=1):
            st.markdown(f"""
            <div class="glass-card">
                <h3>{i}. {rec['name']} <span class="badge-good">AI Score {rec.get('score', 'N/A')}</span></h3>
                <p><b>Why this is used:</b> {rec['why']}</p>
                <p><b>Deficiency / target:</b> {rec['targets']}</p>
                <p><b>Application:</b> {rec['application']}</p>
                <p><b>General dose:</b> {rec['dose']}</p>
                <p><b>Expected benefit:</b> {rec['benefit']}</p>
                <p><b>Caution:</b> {rec['caution']}</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<div class="section-title">Application Plan</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="glass-card"><p>{result["application_plan"]}</p></div>', unsafe_allow_html=True)

        st.markdown('<div class="section-title">Safety & Agronomy Cautions</div>', unsafe_allow_html=True)
        for caution in result["cautions"]:
            st.warning(caution)

        report = generate_text_report(data, result)
        st.download_button(
            "Download Premium Prescription Report",
            data=report,
            file_name=f"syncom_premium_prescription_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain"
        )


st.markdown(
    """
    <div style="
        position: fixed;
        bottom: 5px;
        left: 0;
        width: 100%;
        text-align: center;
        font-size: 9px;
        color: rgba(251,191,36,0.22);
        z-index: 9999;
        pointer-events: none;
    ">
        AI-based recommendation. Validate with agronomist for field use.
    </div>
    """,
    unsafe_allow_html=True
)
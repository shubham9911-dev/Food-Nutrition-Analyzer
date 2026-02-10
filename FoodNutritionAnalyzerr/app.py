import streamlit as st
import numpy as np
import pickle
import os
import re
import cv2
import pytesseract
from PIL import Image

from utils.model_wrapper import FoodHealthModel

# ---------------- STREAMLIT CONFIG ----------------
st.set_page_config(
    page_title="Food Nutrition Analyzer",
    layout="centered"
)

st.title("🥗 Food Nutrition Analyzer")
st.write("Upload a food label image or enter nutrition values manually.")

# ---------------- LOAD MODEL ----------------
@st.cache_resource
def load_model():
    model_path = os.path.join("model", "food_health_model.pkl")
    with open(model_path, "rb") as f:
        return pickle.load(f)

model = load_model()

# ---------------- WHO / FSSAI LIMITS ----------------
WHO_LIMITS = {
    "sugars_100g": 10,
    "saturated-fat_100g": 5,
    "sodium_100g": 0.4,   # 400 mg
    "fiber_100g": 3
}

# ---------------- OCR FUNCTION ----------------
def extract_text_from_image(uploaded_file):
    image = Image.open(uploaded_file).convert("RGB")
    img = np.array(image)

    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    gray = cv2.bilateralFilter(gray, 11, 17, 17)

    thresh = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31, 2
    )

    text = pytesseract.image_to_string(
        thresh,
        config="--oem 3 --psm 6"
    )
    return text

# ---------------- PARSE NUTRIENTS ----------------
def parse_nutrients(text):
    text = text.lower()

    def grab(pattern):
        m = re.search(pattern, text)
        return float(m.group(1)) if m else 0.0

    nutrients = {
        "energy-kcal_100g": grab(r"energy.*?([\d]+\.?\d*)"),
        "fat_100g": grab(r"(?:total fat|fat).*?([\d]+\.?\d*)"),
        "saturated-fat_100g": grab(r"saturated.*?([\d]+\.?\d*)"),
        "carbohydrates-total_100g": grab(r"carbohydrate.*?([\d]+\.?\d*)"),
        "sugars_100g": grab(r"(?:total sugars|added sugars|sugars).*?([\d]+\.?\d*)"),
        "fiber_100g": grab(r"(?:fiber|fibre).*?([\d]+\.?\d*)"),
        "proteins_100g": grab(r"protein.*?([\d]+\.?\d*)"),
        "salt_100g": grab(r"salt.*?([\d]+\.?\d*)"),
        "sodium_100g": grab(r"sodium.*?([\d]+\.?\d*)") / 1000,
        "additives_n": 0,
        "nova_group": 3
    }

    # OCR sanity limits
    nutrients["fiber_100g"] = min(nutrients["fiber_100g"], 50)
    nutrients["proteins_100g"] = min(nutrients["proteins_100g"], 80)
    nutrients["sugars_100g"] = min(nutrients["sugars_100g"], 100)
    nutrients["fat_100g"] = min(nutrients["fat_100g"], 100)

    return nutrients

# ---------------- HEALTH EXPLANATION ----------------
def explain_health(n):
    good, bad = [], []

    if n["sugars_100g"] > WHO_LIMITS["sugars_100g"]:
        bad.append(f"High sugar ({n['sugars_100g']} g)")
    else:
        good.append("Low sugar")

    if n["saturated-fat_100g"] > WHO_LIMITS["saturated-fat_100g"]:
        bad.append(f"High saturated fat ({n['saturated-fat_100g']} g)")

    if n["fiber_100g"] < WHO_LIMITS["fiber_100g"]:
        bad.append(f"Low fiber ({n['fiber_100g']} g)")
    else:
        good.append("Good fiber content")

    if n["sodium_100g"] > WHO_LIMITS["sodium_100g"]:
        bad.append(f"High sodium ({n['sodium_100g']*1000:.0f} mg)")

    return good, bad

# ---------------- TRAFFIC LIGHT INDICATOR ----------------
def traffic_light(value, limit, reverse=False):
    if reverse:
        return "🟢" if value >= limit else "🔴"
    return "🔴" if value > limit else "🟢"

# ---------------- INGREDIENT RISK ----------------
RISK_INGREDIENTS = [
    "palm oil",
    "hydrogenated",
    "high fructose",
    "aspartame",
    "sucralose",
    "ins"
]

def detect_risky_ingredients(text):
    found = []
    for r in RISK_INGREDIENTS:
        if r in text.lower():
            found.append(r.upper())
    return found

# ---------------- IMAGE UPLOAD ----------------
st.subheader("📸 Image Upload")
uploaded_image = st.file_uploader(
    "Upload Nutrition Label Image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_image:
    st.image(uploaded_image, caption="Uploaded Image", width=300)

    text = extract_text_from_image(uploaded_image)

    st.subheader("📝 OCR Extracted Text")
    st.text(text)

    nutrients = parse_nutrients(text)

    st.subheader("🥗 Parsed Nutrients (per 100g)")
    st.json(nutrients)

    # ---- Traffic Light Indicators ----
    st.subheader("🚦 Nutrient Risk Indicators")
    st.write("Sugar:", traffic_light(nutrients["sugars_100g"], 10))
    st.write("Saturated Fat:", traffic_light(nutrients["saturated-fat_100g"], 5))
    st.write("Sodium:", traffic_light(nutrients["sodium_100g"], 0.4))
    st.write("Fiber:", traffic_light(nutrients["fiber_100g"], 3, reverse=True))

    # ---- ML Prediction ----
    label, confidence = model.predict(nutrients)

    st.subheader("✅ Final Prediction")
    st.success(label)
    st.info(f"Healthy Confidence: {confidence*100:.2f}%")

    # ---- Health Explanation ----
    good, bad = explain_health(nutrients)

    st.subheader("📊 Health Explanation")

    if bad:
        st.error("❌ Unhealthy because:")
        for b in bad:
            st.write("•", b)

    if good:
        st.success("✅ Healthy aspects:")
        for g in good:
            st.write("•", g)

    # ---- Ingredient Risk ----
    risky = detect_risky_ingredients(text)
    if risky:
        st.warning("⚠ Risky Ingredients Detected:")
        for r in risky:
            st.write("•", r)

# ---------------- MANUAL INPUT ----------------
st.subheader("🧪 Manual Nutrition Test (per 100g)")

manual_food = {}
for f in model.features:
    manual_food[f] = st.number_input(
        f.replace("_", " "),
        min_value=0.0,
        value=0.0
    )

if st.button("Analyze Manual Input"):
    label, confidence = model.predict(manual_food)

    st.subheader("✅ Result")
    st.success(label)
    st.info(f"Healthy Confidence: {confidence*100:.2f}%")

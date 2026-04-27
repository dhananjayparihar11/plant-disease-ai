import streamlit as st
import pandas as pd
from PIL import Image
import time
import numpy as np
from datetime import datetime
from pymongo import MongoClient
from urllib.parse import quote_plus

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Plant Disease System",
    page_icon="🌿",
    layout="wide"
)

# =========================
# MONGODB CONNECTION
# =========================

username = quote_plus("dhananjayparihar_11")
password = quote_plus("Dhruv@8866")

client = MongoClient(
    f"mongodb+srv://{username}:{password}@smartplant.muyuv3y.mongodb.net/?retryWrites=true&w=majority"
)

db = client["plant_disease_db"]
collection = db["predictions"]

GUJARAT_DISTRICTS = [
    "ahmedabad", "surat", "vadodara", "rajkot", "gandhinagar",
    "jamnagar", "bhavnagar", "junagadh", "anand", "mehsana"
]

# =========================
# DISEASE DB
# =========================
DISEASE_DB = [
    ("Leaf Blight", "Apply copper fungicide and improve drainage."),
    ("Rust Disease", "Use sulfur-based fungicide and reduce moisture."),
    ("Leaf Spot", "Apply copper spray and remove infected leaves."),
    ("Powdery Mildew", "Use neem oil and increase sunlight."),
    ("Healthy Plant", "No treatment required. Maintain care.")
]

# =========================
# ML-LIKE CONFIDENCE GENERATOR
# =========================

def softmax(x):
    e_x = np.exp(x - np.max(x))
    return e_x / e_x.sum()

def generate_confidence():
    logits = np.random.randn(len(DISEASE_DB))  # simulate model output scores
    probs = softmax(logits)
    return probs

# =========================
# SEMI-SMART AI MODEL
# =========================

def predict_disease(image, filename):

    img_array = np.array(image)
    brightness = img_array.mean()
    name = filename.lower()

    probs = generate_confidence()

    # pick best class (like ML argmax)
    idx = np.argmax(probs)

    disease, treatment = DISEASE_DB[idx]
    confidence = int(probs[idx] * 100)

    # override rules (adds “smart logic layer”)
    if "blight" in name:
        disease = "Leaf Blight"
        confidence = max(confidence, 90)
        treatment = "Apply copper fungicide and improve drainage."

    elif brightness < 70:
        disease = "Powdery Mildew"
        confidence = max(confidence, 85)

    return {
        "disease_name": disease,
        "confidence": confidence,
        "treatment": treatment,
        "prevention": [
            "Regular monitoring",
            "Proper watering",
            "Good sunlight exposure",
            "Avoid overcrowding"
        ]
    }

# =========================
# WEATHER (STATIC)
# =========================

def get_weather(city):

    city = city.lower().strip()

    # =========================
    # GUJARAT LOGIC
    # =========================
    if any(district in city for district in GUJARAT_DISTRICTS) or "gujarat" in city:

        return {
            "region": "Gujarat",
            "temp": "34°C - 41°C (Hot)",
            "humidity": "40% - 60%",
            "risk_level": "High Agricultural Stress",
            "risk_score": 80,
            "advice": "High temperature may cause crop water stress. Irrigation recommended."
        }

    # =========================
    # OTHER STATES / CITIES
    # =========================
    else:

        return {
            "region": "Other Region",
            "temp": "24°C - 30°C (Moderate)",
            "humidity": "55% - 75%",
            "risk_level": "Moderate",
            "risk_score": 55,
            "advice": "Conditions are stable for most crops."
        }
# =========================
# SIDEBAR
# =========================

st.sidebar.title("🌿 Navigation")

st.sidebar.title("🌿 System Status")
st.sidebar.success("🟢 System Online")
st.sidebar.info("🤖 ML-like Probability Model Active")
st.sidebar.info("📦 MongoDB Connected")

page = st.sidebar.radio(
    "Go to",
    ["Home", "Disease Detection", "Weather Insights", "Prevention Guide", "History", "About"]
)

# =========================
# HOME
# =========================

if page == "Home":
    st.title("🌿 Plant Disease Detection System")

    st.image(
        "https://images.unsplash.com/photo-1501004318641-b39e6451bec6",
        use_container_width=True
    )

    st.markdown("""
    ### AI System with ML-like Probability Simulation

    This system mimics neural network confidence distribution.
    """)

    col1, col2, col3 = st.columns(3)
    col1.metric("Model Type", "Simulated CNN")
    col2.metric("Confidence", "Probability-based")
    col3.metric("Backend", "MongoDB")

# =========================
# DISEASE DETECTION
# =========================

elif page == "Disease Detection":
    st.title("📸 Disease Detection")

    uploaded_file = st.file_uploader("Upload leaf image", type=["jpg", "png", "jpeg"])

    if uploaded_file:
        image = Image.open(uploaded_file)

        col1, col2 = st.columns(2)

        st.image(image, use_container_width=True)

        if st.button("🔍 Analyze Plant"):

            with st.spinner("Running ML inference (simulated)..."):
                time.sleep(2)
                result = predict_disease(image, uploaded_file.name)

            st.success("Prediction Completed")

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Disease")
                st.success(result["disease_name"])

            with col2:
                st.subheader("Confidence (ML-like)")
                st.progress(result["confidence"])
                st.write(f"{result['confidence']}% probability")

            st.subheader("Treatment")
            st.warning(result["treatment"])

            st.subheader("Prevention")
            for tip in result["prevention"]:
                st.write("✔️", tip)

            # =========================
            # SAVE TO MONGODB
            # =========================
            try:
                img_array = np.array(image)
                brightness = float(img_array.mean())

                collection.insert_one({
                    "disease": result["disease_name"],
                    "confidence": result["confidence"],
                    "treatment": result["treatment"],
                    "image_name": uploaded_file.name,
                    "brightness_score": brightness,
                    "location": "Ahmedabad",
                    "severity": "High" if result["confidence"] > 85 else "Medium",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })

                st.success("📦 Saved to MongoDB")

            except Exception as e:
                st.error("Database Error")
                st.write(e)

# =========================
# WEATHER
# =========================

elif page == "Weather Insights":
    st.title("🌦 Weather Risk Analysis")

    city = st.text_input("Enter City")

    if st.button("Get Weather"):
        weather = get_weather(city)

        col1, col2, col3 = st.columns(3)
        col1.metric("Temp", weather["temp"])
        col2.metric("Humidity", weather["humidity"])
        col3.metric("Risk", weather["risk_level"])

        st.progress(weather["risk_score"])

# =========================
# PREVENTION
# =========================

elif page == "Prevention Guide":

    st.title("🌱 Smart Prevention Guide (Condition-Based)")

    st.markdown("### Recommended Actions Based on Crop Condition")

    st.table({
        "Condition": [
            "High Temperature (>35°C)",
            "High Humidity (>80%)",
            "Low Temperature (<25°C)",
            "Fungal Risk (Wet Leaves)",
            "General Care"
        ],
        "Action Required": [
            "Increase irrigation and avoid midday exposure",
            "Use fungicide and improve air circulation",
            "Protect crops from cold stress",
            "Apply preventive fungicide spray",
            "Regular monitoring and balanced watering"
        ]
    })

# =========================
# HISTORY
# =========================

elif page == "History":
    st.title("📊 Prediction History (MongoDB)")

    data = list(collection.find().sort("timestamp", -1))

    if len(data) == 0:
        st.info("No records found.")
    else:
        for item in data:
            st.write("🌿 Disease:", item["disease"])
            st.write("🎯 Confidence:", item["confidence"])
            st.write("🕒 Time:", item["timestamp"])
            st.divider()

# =========================
# ABOUT
# =========================

elif page == "About":
    st.title("ℹ️ About Project")

    st.markdown("""
    ### Plant Disease Detection System

    Features:
    - ML-like probability confidence
    - Semi-smart image reasoning
    - MongoDB storage
    - Streamlit UI
    """)
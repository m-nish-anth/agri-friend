import streamlit as st

TEXT = {
    "English": {
        "title": "🧮 Storage Cost Calculator",
        "subtitle": "Estimate the financial overhead of storing your harvest. Adjust rates to save them across your session.",
        "crop": "Select Crop",
        "type": "Storage Type",
        "qty": "Quantity (KG)",
        "dur": "Storage Duration (Months)",
        "rate": "Custom Storage Profile Rate (₹/KG/Mo)",
        "total": "Total Estimated Storage Cost"
    },
    "ಕನ್ನಡ": {
        "title": "🧮 ಶೇಖರಣಾ ವೆಚ್ಚ ಕ್ಯಾಲ್ಕುಲೇಟರ್",
        "subtitle": "ನಿಮ್ಮ ಫಸಲನ್ನು ಸಂಗ್ರಹಿಸುವ ಆರ್ಥಿಕ ವೆಚ್ಚವನ್ನು ಅಂದಾಜು ಮಾಡಿ. ದರಗಳನ್ನು ಹೊಂದಿಸಿ, ಇತರೆ ಪುಟಗಳಿಗೂ ಅನ್ವಯಿಸಿ.",
        "crop": "ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "type": "ಶೇಖರಣಾ ಪ್ರಕಾರ",
        "qty": "ಪ್ರಮಾಣ (ಕೆಜಿ)",
        "dur": "ಶೇಖರಣಾ ಅವಧಿ (ತಿಂಗಳುಗಳು)",
        "rate": "ಕಸ್ಟಮ್ ಶೇಖರಣಾ ದರ (₹/KG/Mo)",
        "total": "ಒಟ್ಟು ಅಂದಾಜು ಶೇಖರಣಾ ವೆಚ್ಚ"
    }
}

lang = st.session_state.get("lang", "English")
t = TEXT.get(lang, TEXT["English"])

st.markdown(f"## {t['title']}")
st.markdown(t["subtitle"])

st.markdown("<div class='card'>", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    selected_crop = st.selectbox(t["crop"], ["Paddy", "Tomato", "Onion", "Ragi", "Coffee", "Mango", "Sugarcane", "Maize", "Arecanut", "Cotton", "Turmeric", "Banana", "Chilli"])
with col2:
    storage_type = st.selectbox(t["type"], ["Standard Warehouse", "Cold Storage", "Traditional Silo"])

# Map crop and storage type to a default rate
default_rates = {
    "Cold Storage": 2.50,
    "Standard Warehouse": 1.00,
    "Traditional Silo": 0.40
}
default_rate = default_rates.get(storage_type, 1.00)

col3, col4 = st.columns(2)
with col3:
    quantity_kg = st.number_input(t["qty"], min_value=1.0, value=100.0, step=10.0)
with col4:
    months = st.number_input(t["dur"], min_value=0.5, value=1.0, step=0.5)

# Price meter
rate = st.slider(t["rate"], min_value=0.1, max_value=10.0, value=default_rate, step=0.1)

# Save the explicitly chosen custom rate to the session so Market Advisor can use it
st.session_state[f"custom_storage_rate_{selected_crop}"] = rate

total_cost = quantity_kg * rate * months

st.markdown("---")
col_m1, col_m2 = st.columns(2)

with col_m1:
    st.metric("Rate / ದರ", f"₹{rate:.2f} / KG / Mo")
with col_m2:
    st.metric(t["total"], f"₹{total_cost:,.2f}")

st.markdown("</div>", unsafe_allow_html=True)

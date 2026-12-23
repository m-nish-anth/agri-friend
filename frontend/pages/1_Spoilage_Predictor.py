import streamlit as st
import requests
from datetime import datetime

TEXT = {
    "English": {
        "title": "🍂 Spoilage Risk Predictor",
        "subtitle": "Predict crop degradation based on harvest timeline and localized weather profiles.",
        "params": "Harvest Parameters",
        "crop": "Select Crop",
        "dist": "Select District",
        "harvest_dt": "Harvest Date",
        "is_today": "Harvest day is today",
        "current_dt": "Current Date",
        "btn_predict": "Predict Shelf Life",
        "fetch": "Generating post-harvest analysis...",
        "analysis_header": "AI Post-Harvest Assessment",
        "shelf_lbl": "Estimated Remaining Shelf Life (Days)",
        "storage_lbl": "Recommended Storage",
        "tips_lbl": "Spoilage Avoidance Tips",
        "cond_lbl": "Condition Analysis"
    },
    "ಕನ್ನಡ": {
        "title": "🍂 ಕೊಳೆಯುವಿಕೆಯ ಅಪಾಯದ ಮುನ್ಸೂಚಕ",
        "subtitle": "ಸುಗ್ಗಿಯ ಸಮಯಸೂಚಿ ಮತ್ತು ಸ್ಥಳೀಯ ಹವಾಮಾನ ಪ್ರೊಫೈಲ್‌ಗಳ ಆಧಾರದ ಮೇಲೆ ಬೆಳೆ ಅವನತಿಯನ್ನು ಊಹಿಸಿ.",
        "params": "ಸುಗ್ಗಿಯ ನಿಯತಾಂಕಗಳು",
        "crop": "ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "dist": "ಜಿಲ್ಲೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "harvest_dt": "ಸುಗ್ಗಿಯ ದಿನಾಂಕ",
        "is_today": "ಸುಗ್ಗಿ ದಿನ ಇಂದೇ ಆಗಿದೆ",
        "current_dt": "ಪ್ರಸ್ತುತ ದಿನಾಂಕ",
        "btn_predict": "ಶೆಲ್ಫ್ ಲೈಫ್ ಊಹಿಸಿ",
        "fetch": "ಸುಗ್ಗಿಯ ನಂತರದ ವಿಶ್ಲೇಷಣೆಯನ್ನು ರಚಿಸಲಾಗುತ್ತಿದೆ...",
        "analysis_header": "AI ಸುಗ್ಗಿಯ ನಂತರದ ಮೌಲ್ಯಮಾಪನ",
        "shelf_lbl": "ಅಂದಾಜು ಉಳಿದ ಶೆಲ್ಫ್ ಲೈಫ್ (ದಿನಗಳು)",
        "storage_lbl": "ಶಿಫಾರಸು ಮಾಡಿದ ಶೇಖರಣೆ",
        "tips_lbl": "ಕೊಳೆಯುವಿಕೆ ತಡೆಗಟ್ಟುವ ಸಲಹೆಗಳು",
        "cond_lbl": "ಸ್ಥಿತಿಯ ವಿಶ್ಲೇಷಣೆ"
    }
}

lang = st.session_state.get("lang", "English")
t = TEXT.get(lang, TEXT["English"])

st.markdown(f"## {t['title']}")
st.markdown(t["subtitle"])

st.markdown(f"### {t['params']}")
col1, col2 = st.columns(2)
with col1:
    selected_crop = st.selectbox(t["crop"], ["Mango", "Tomato", "Onion", "Paddy", "Ragi", "Coffee", "Sugarcane", "Maize", "Arecanut", "Cotton", "Turmeric", "Banana", "Chilli"])
with col2:
    selected_district = st.selectbox(t["dist"], ["Mandya", "Kolar", "Kodagu", "Bangalore", "Mysore", "Belagavi", "Hubballi-Dharwad", "Shivamogga", "Hassan", "Ballari", "Kalaburagi", "Tumakuru"])

# Dynamically retrieve custom storage cost securely connected to the user's session
custom_cost = st.session_state.get(f"custom_storage_rate_{selected_crop}")
if custom_cost is not None:
    st.caption(f"*(Using globally synced custom storage rate: ₹{custom_cost:.2f}/kg/mo)*")

col3, col4 = st.columns(2)
with col3:
    harvest_date = st.date_input(t["harvest_dt"], value=datetime.today())
    is_today = st.checkbox(t["is_today"], value=True)
with col4:
    if is_today:
        # Force current date to mirror harvest date if checkbox is active
        current_date = st.date_input(t["current_dt"], value=harvest_date, disabled=True)
    else:
        current_date = st.date_input(t["current_dt"], value=datetime.today())

if st.button(t.get("btn_predict", "Predict Shelf Life"), use_container_width=True):
    with st.spinner(t["fetch"]):
        spoilage_data = None
        try:
            payload = {
                "crop": selected_crop,
                "district": selected_district,
                "harvest_date": harvest_date.strftime("%Y-%m-%d"),
                "current_date": current_date.strftime("%Y-%m-%d"),
                "lang": lang
            }
            if custom_cost is not None:
                payload["custom_storage_cost"] = float(custom_cost)
                
            res = requests.post("http://localhost:8000/api/spoilage", json=payload, timeout=180)
            
            if res.status_code != 200:
                st.error(f"Backend API Error {res.status_code}: {res.text}")
                st.stop()
            
            raw_data = res.json().get("data", {})
            if isinstance(raw_data, str):
                import json
                try:
                    spoilage_data = json.loads(raw_data)
                except Exception as json_err:
                    st.error(f"Failed to parse JSON string: {json_err}")
                    spoilage_data = {}
            elif isinstance(raw_data, dict):
                spoilage_data = raw_data
            else:
                spoilage_data = {}
                
        except Exception as e:
            st.error(str(e))
            st.stop()

    if spoilage_data:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown(f"### {t['analysis_header']}")
        
        st.metric(t["shelf_lbl"], spoilage_data.get("estimated_shelf_life_days", 0))
        st.markdown("---")
        
        rec_storage = str(spoilage_data.get('recommended_storage_type', '') or 'N/A')
        spoil_tips = str(spoilage_data.get('spoilage_avoidance_tips', '') or 'N/A')
        cond_analysis = str(spoilage_data.get('condition_analysis', '') or 'N/A')

        if len(rec_storage) > 0:
            st.info(f"**{t['storage_lbl']}**\n\n{rec_storage}")
        if len(spoil_tips) > 0:
            st.success(f"**{t['tips_lbl']}**\n\n{spoil_tips}")
        if len(cond_analysis) > 0:
            st.info(f"**{t['cond_lbl']}**\n\n{cond_analysis}")
        
        st.markdown("</div>", unsafe_allow_html=True)

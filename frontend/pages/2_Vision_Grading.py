import streamlit as st
import requests
import base64

TEXT = {
    "English": {
        "title": "📷 AI Quality & Produce Grading",
        "subtitle": "Upload a photo of your crop to analyze its quality.",
        "upload_label": "Upload Crop Image",
        "btn_analyze": "Analyze Produce Quality",
        "processing": "Processing image with AI Vision Model...",
        "status_lbl": "Produce Status",
        "conf_lbl": "Confidence Score",
        "crop_sel": "Select Crop",
        "dist_sel": "Select District"
    },
    "ಕನ್ನಡ": {
        "title": "📷 AI ಗುಣಮಟ್ಟ ಮತ್ತು ಬೆಳೆ ವರ್ಗೀಕರಣ",
        "subtitle": "ನಿಮ್ಮ ಬೆಳೆಯ ಗುಣಮಟ್ಟವನ್ನು ವಿಶ್ಲೇಷಿಸಲು ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
        "upload_label": "ಬೆಳೆಯ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
        "btn_analyze": "ಗುಣಮಟ್ಟವನ್ನು ವಿಶ್ಲೇಷಿಸಿ",
        "processing": "AI ಮೂಲಕ ಚಿತ್ರವನ್ನು ಪ್ರಕ್ರಿಯೆಗೊಳಿಸಲಾಗುತ್ತಿದೆ...",
        "status_lbl": "ಬೆಳೆಯ ಸ್ಥಿತಿ",
        "conf_lbl": "ವಿಶ್ವಾಸಾರ್ಹತೆಯ ಅಂಕ",
        "crop_sel": "ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "dist_sel": "ಜಿಲ್ಲೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ"
    }
}

lang = st.session_state.get("lang", "English")
t = TEXT.get(lang, TEXT["English"])

st.markdown(f"## {t['title']}")
st.markdown(t["subtitle"])

col_a, col_b = st.columns(2)
with col_a:
    crop = st.selectbox(t["crop_sel"], ["Paddy", "Tomato", "Onion", "Ragi", "Coffee", "Mango", "Sugarcane", "Maize", "Arecanut", "Cotton", "Turmeric", "Banana", "Chilli"])
with col_b:
    district = st.selectbox(t["dist_sel"], ["Mandya", "Bangalore", "Mysore", "Kolar", "Kodagu", "Belagavi", "Hubballi-Dharwad", "Shivamogga", "Hassan", "Ballari", "Kalaburagi", "Tumakuru"])

uploaded_file = st.file_uploader(t["upload_label"], type=["png", "jpg", "jpeg"])

if uploaded_file is not None:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image(uploaded_file, use_container_width=True)
        
st.markdown("---")

if st.button(t["btn_analyze"], use_container_width=True):
    with st.spinner(t["processing"]):
        try:
            if uploaded_file is not None:
                base64_image = base64.b64encode(uploaded_file.getvalue()).decode('utf-8')
            else:
                base64_image = "test"
                
            payload = {
                "crop": crop,
                "district": district,
                "image_bytes": base64_image
            }
            
            url = "http://localhost:8000/api/vision-grade"
            response = requests.post(url, json=payload, timeout=180)
                
            if response.status_code == 200:
                data = response.json().get("data", {})
                status = str(data.get("status", "Unknown")).capitalize()
                confidence = data.get("confidence_score", 0.0)
                confidence_pct = f"{float(confidence):.1f}%" if confidence else "0.0%"
                disease_notes = str(data.get("disease_notes", "N/A"))
                
                bg_color = "#f1f3f5"
                text_color = "#333333"
                if status.lower() == "fresh":
                    bg_color = "#d4edda"
                    text_color = "#155724"
                elif status.lower() == "borderline":
                    bg_color = "#fff3cd"
                    text_color = "#856404"
                elif status.lower() == "spoiled":
                    bg_color = "#f8d7da"
                    text_color = "#721c24"
                    
                st.markdown("<div class='card'>", unsafe_allow_html=True)
                metric_col1, metric_col2 = st.columns(2)
                with metric_col1:
                    st.markdown(f"**{t['status_lbl']}**")
                    st.markdown(f"<div style='background-color: {bg_color}; color: {text_color}; padding: 20px; border-radius: 8px; font-weight: bold; font-size: 24px; text-align: center; margin-bottom: 20px;'>{status}</div>", unsafe_allow_html=True)
                with metric_col2:
                    st.markdown(f"**{t['conf_lbl']}**")
                    st.markdown(f"<div style='background-color: #f1f3f5; color: #333; padding: 20px; border-radius: 8px; font-weight: bold; font-size: 24px; text-align: center; margin-bottom: 20px;'>{confidence_pct}</div>", unsafe_allow_html=True)
                
                st.info(f"**Disease & Defect Notes:**\n\n{disease_notes}")
                st.markdown("</div>", unsafe_allow_html=True)
            elif response.status_code == 500:
                try:
                    error_detail = response.json().get('detail', str(response.text))
                except Exception:
                    error_detail = str(response.text)
                st.error("Backend Server Error (500):")
                st.code(error_detail, language='text')
            else:
                st.error(f"Backend Server Error ({response.status_code}): {response.text}")
        except requests.exceptions.Timeout:
            st.error("Backend processing timed out.")
        except Exception as e:
            st.error(f"Unexpected Frontend Error: {str(e)}")

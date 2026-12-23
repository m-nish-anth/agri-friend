import streamlit as st
import requests

TEXT = {
    "English": {
        "title": "📈 Market Advisor",
        "subtitle": "Determine whether to STORE or SELL your crop based on B2B / B2C price projections and localized logistics.",
        "params": "Market Configuration",
        "crop": "Select Crop",
        "dist": "Select District",
        "qty": "Quantity (kg)",
        "dur": "Storage Duration (Days)",
        "btn": "Analyze Market Logic",
        "fetch": "Calculating arbitrage and logistics...",
        "header": "AI Market Decision",
        "b2b": "Current B2B (Wholesale) Rate",
        "b2c": "Current B2C (Retail) Rate",
        "est": "Estimated Future Price",
        "peak": "Target Peak Month",
        "route_lbl": "Optimal Trading Route",
        "fin_lbl": "Financial Justification",
        "log_lbl": "Logistics & Supply Chain Advice"
    },
    "ಕನ್ನಡ": {
        "title": "📈 ಮಾರುಕಟ್ಟೆ ಸಲಹೆಗಾರ",
        "subtitle": "B2B / B2C ಬೆಲೆ ಮುನ್ಸೂಚನೆಗಳು ಮತ್ತು ಸ್ಥಳೀಯ ಲಾಜಿಸ್ಟಿಕ್ಸ್ ಆಧಾರದ ಮೇಲೆ ನಿಮ್ಮ ಬೆಳೆಯನ್ನು ಸಂಗ್ರಹಿಸಬೇಕೆ ಅಥವಾ ಮಾರಾಟ ಮಾಡಬೇಕೆ ಎಂದು ನಿರ್ಧರಿಸಿ.",
        "params": "ಮಾರುಕಟ್ಟೆ ಸಂರಚನೆ",
        "crop": "ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "dist": "ಜಿಲ್ಲೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "qty": "ಪ್ರಮಾಣ (ಕೆಜಿ)",
        "dur": "ಶೇಖರಣಾ ಅವಧಿ (ದಿನಗಳು)",
        "btn": "ಮಾರುಕಟ್ಟೆ ತರ್ಕವನ್ನು ವಿಶ್ಲೇಷಿಸಿ",
        "fetch": "ಮಾರುಕಟ್ಟೆ ಲಾಭ ಮತ್ತು ಲಾಜಿಸ್ಟಿಕ್ಸ್ ಲೆಕ್ಕಾಚಾರ ಮಾಡಲಾಗುತ್ತಿದೆ...",
        "header": "AI ಮಾರುಕಟ್ಟೆ ನಿರ್ಧಾರ",
        "b2b": "ಪ್ರಸ್ತುತ B2B (ಸಗಟು) ದರ",
        "b2c": "ಪ್ರಸ್ತುತ B2C (ಚಿಲ್ಲರೆ) ದರ",
        "est": "ಅಂದಾಜು ಭವಿಷ್ಯದ ಬೆಲೆ",
        "peak": "ಗುರಿ ಗರಿಷ್ಠ ತಿಂಗಳು",
        "route_lbl": "ಸೂಕ್ತ ವ್ಯಾಪಾರ ಮಾರ್ಗ",
        "fin_lbl": "ಹಣಕಾಸು ಸಮರ್ಥನೆ",
        "log_lbl": "ಲಾಜಿಸ್ಟಿಕ್ಸ್ ಮತ್ತು ಪೂರೈಕೆ ಸರಪಳಿ ಸಲಹೆ"
    }
}

lang = st.session_state.get("lang", "English")
t = TEXT.get(lang, TEXT["English"])

st.markdown(f"## {t['title']}")
st.markdown(t["subtitle"])
st.markdown("---")

st.markdown(f"### {t['params']}")

col1, col2 = st.columns(2)
with col1:
    selected_crop = st.selectbox(t["crop"], ["Mango", "Tomato", "Onion", "Paddy", "Ragi", "Coffee", "Sugarcane", "Maize", "Arecanut", "Cotton", "Turmeric", "Banana", "Chilli"])
with col2:
    selected_district = st.selectbox(t["dist"], ["Mandya", "Kolar", "Kodagu", "Bangalore", "Mysore", "Belagavi", "Hubballi-Dharwad", "Shivamogga", "Hassan", "Ballari", "Kalaburagi", "Tumakuru"])

col3, col4 = st.columns(2)
with col3:
    qty = st.number_input(t["qty"], min_value=1.0, value=100.0, step=10.0)
with col4:
    days = st.number_input(t["dur"], min_value=1, value=30, step=1)

# Display Custom Storage Integration
custom_cost = st.session_state.get(f"custom_storage_rate_{selected_crop}")
if custom_cost is not None:
    st.caption(f"*(Active Storage Contract Synced: ₹{custom_cost:.2f}/kg/mo)*")

if st.button(t["btn"], use_container_width=True):
    with st.spinner(t["fetch"]):
        market_data = None
        try:
            payload = {
                "crop": selected_crop,
                "district": selected_district,
                "quantity_kg": float(qty),
                "days": int(days),
                "lang": lang
            }
            if custom_cost is not None:
                payload["custom_storage_cost"] = float(custom_cost)
                
            res = requests.post("http://localhost:8000/api/market", json=payload, timeout=180)
            
            if res.status_code != 200:
                st.error(f"Backend API Error {res.status_code}: {res.text}")
                st.stop()
                
            raw_data = res.json().get("data", {})
            if isinstance(raw_data, str):
                import json
                try:
                    market_data = json.loads(raw_data)
                except Exception as json_err:
                    st.error(f"Failed to parse JSON string: {json_err}")
                    market_data = {}
            elif isinstance(raw_data, dict):
                market_data = raw_data
            else:
                market_data = {}
                
        except Exception as e:
            st.error(f"Network / Execution Error: {str(e)}")
            st.stop()

    if market_data:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown(f"### {t['header']}")
        
        # Decision Banner
        decision = market_data.get("final_decision", "UNKNOWN")
        if decision == "STORE":
            st.success(f"**{decision}**", icon="✅")
        elif decision == "SELL":
            st.error(f"**{decision}**", icon="🚨")
        else:
            st.warning(f"**{decision}**")
            
        st.markdown("---")
        
        # Financial Metrics
        mc1, mc2, mc3 = st.columns(3)
        mc1.metric(t["b2b"], f"₹{market_data.get('current_mandi_b2b', 0):.2f}/kg")
        mc2.metric(t["b2c"], f"₹{market_data.get('current_retail_b2c', 0):.2f}/kg")
        mc3.metric(t["est"], f"₹{market_data.get('estimated_future_price', 0):.2f}/kg", delta=market_data.get("target_peak_month", ""))

        st.markdown("<br>", unsafe_allow_html=True)
        
        # Markdown Analysis Cards
        optimal_route = str(market_data.get('optimal_route', '') or 'N/A')
        financial_just = str(market_data.get('financial_justification', '') or 'N/A')
        logistics_adv = str(market_data.get('logistics_advice', '') or 'N/A')

        if len(optimal_route) > 0:
            st.info(f"**{t['route_lbl']}**\n\n{optimal_route}")
        if len(financial_just) > 0:
            st.success(f"**{t['fin_lbl']}**\n\n{financial_just}")
        if len(logistics_adv) > 0:
            st.warning(f"**{t['log_lbl']}**\n\n{logistics_adv}")

        st.markdown("</div>", unsafe_allow_html=True)

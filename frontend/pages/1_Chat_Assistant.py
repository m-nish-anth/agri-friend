import streamlit as st
import requests

TEXT = {
    "English": {
        "title": "🌾 Multi-Agent Farm Assistant",
        "subtitle": "Specialized agents handle **Spoilage**, **Market**, and **Cost** queries. Ask a question below!",
        "placeholder": "Ask about mandi prices, spoilage risk, or storage costs...",
        "thinking": "Agents are thinking..."
    },
    "ಕನ್ನಡ": {
        "title": "🌾 ಬಹು-ಏಜೆಂಟ್ ಕೃಷಿ ಸಹಾಯಕ",
        "subtitle": "ವಿಶೇಷ ಏಜೆಂಟ್‌ಗಳು **ಕೊಳೆಯುವಿಕೆ**, **ಮಾರುಕಟ್ಟೆ**, ಮತ್ತು **ವೆಚ್ಚದ** ಪ್ರಶ್ನೆಗಳನ್ನು ನಿರ್ವಹಿಸುತ್ತವೆ. ಕೆಳಗೆ ಪ್ರಶ್ನೆಯನ್ನು ಕೇಳಿ!",
        "placeholder": "ಮಂಡಿ ಬೆಲೆಗಳು, ಕೊಳೆಯುವಿಕೆಯ ಅಪಾಯ ಅಥವಾ ಸಂಗ್ರಹಣೆ ವೆಚ್ಚಗಳ ಬಗ್ಗೆ ಕೇಳಿ...",
        "thinking": "ಏಜೆಂಟ್‌ಗಳು ಯೋಚಿಸುತ್ತಿದ್ದಾರೆ..."
    }
}

lang = st.session_state.get("lang", "English")
t = TEXT.get(lang, TEXT["English"])

st.markdown(f"## {t['title']}")
st.markdown(f"##### {t['subtitle']}")

AGENT_EMOJIS = {
    "SpoilageRiskAgent": "🩺",
    "VisionQualityAgent": "📷",
    "CostBenefitAgent": "💰",
    "MarketAndLogisticsAgent": "📈",
    "Agri AI": "🧑‍🌾"
}

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    role = msg["role"]
    content = msg["content"]
    agent_name = msg.get("agent_name", "Agri AI")
    
    if role == "user":
        with st.chat_message("user", avatar="🧑‍🌾"):
            st.markdown(f"<div style='background-color: #f1f3f5; padding: 10px; border-radius: 10px; color: #333;'>{content}</div>", unsafe_allow_html=True)
    else:
        avatar_emoji = AGENT_EMOJIS.get(agent_name, "🧑‍🌾")
        with st.chat_message("assistant", avatar=avatar_emoji):
            st.markdown(f"<div style='background-color: #e8f5e9; padding: 10px; border-radius: 10px; color: #1b4332;'><strong>{agent_name}</strong><br>{content}</div>", unsafe_allow_html=True)

user_input = st.chat_input(t["placeholder"])

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="🧑‍🌾"):
        st.markdown(f"<div style='background-color: #f1f3f5; padding: 10px; border-radius: 10px; color: #333;'>{user_input}</div>", unsafe_allow_html=True)
        
    with st.spinner(t["thinking"]):
        try:
            payload = {
                "query": user_input,
                "task_data": {
                    "quantity_kg": 100.0,
                    "price_per_kg": 25.0,
                    "storage_cost_per_kg": 0.5,
                    "days": 10,
                    "spoilage_risk_percent": 15.0,
                    "temp": 32.0,
                    "humidity": 85.0
                }
            }
            response = requests.post("http://localhost:8000/chat", json=payload, timeout=180)
            if response.status_code == 200:
                data = response.json()
                final_response = data.get("final_response", "No response.")
                agent_data = data.get("agent_data") or {}
                agent_name = agent_data.get("agent", "Agri AI")
                internal_data = agent_data.get("data")
                if internal_data:
                    data_str = "\\n".join(f"- **{k}**: {v}" for k, v in internal_data.items())
                    final_response += f"\n\n**Agent Insights:**\n{data_str}"
            else:
                final_response = f"Error from backend: HTTP {response.status_code}"
                agent_name = "Agri AI"
        except Exception as e:
            final_response = f"Connection error. Detail: {e}"
            agent_name = "Agri AI"
            
    st.session_state.messages.append({
        "role": "assistant", 
        "content": final_response,
        "agent_name": agent_name
    })
    st.rerun()

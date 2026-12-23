import streamlit as st

st.set_page_config(
    page_title="Agri-PHL",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "lang" not in st.session_state:
    st.session_state.lang = "English"

custom_css = """
<style>
.stApp { background-color: #f8f9fa; }
[data-testid="stSidebar"] { background-color: #1b4332; border-right: none; }
[data-testid="stSidebar"] * { color: #ffffff !important; }
[data-testid="stSidebar"] div[data-baseweb="radio"] div { color: #ffffff !important; }
.card { background-color: #ffffff; border-radius: 12px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05); padding: 20px; margin-bottom: 20px; color: #333333; }
.stButton>button { background-color: #2d6a4f !important; color: #ffffff !important; border: none !important; border-radius: 8px !important; padding: 0.5rem 1rem !important; font-weight: 600 !important; transition: all 0.3s ease; }
.stButton>button:hover { background-color: #40916c !important; box-shadow: 0 4px 8px rgba(0,0,0,0.15) !important; }
[data-testid="stMetricValue"] { color: #2d6a4f !important; font-weight: 700 !important; }
a { text-decoration: none; }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

with st.sidebar:
    current_lang = st.session_state.lang
    lang_index = 0 if current_lang == "English" else 1
    
    chosen_lang = st.radio("Language / ಭಾಷೆ", ["English", "ಕನ್ನಡ"], index=lang_index, horizontal=True)
    if chosen_lang != st.session_state.lang:
        st.session_state.lang = chosen_lang
        st.rerun()

st.markdown("<div class='card'><h2>Welcome to Agri-PHL 🌾</h2><p>Select a module from the sidebar to get started.</p></div>", unsafe_allow_html=True)

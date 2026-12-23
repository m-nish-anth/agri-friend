import streamlit as st
import requests
import json
import re

st.set_page_config(page_title="Consensus Validator", page_icon="🤖", layout="wide")

st.title("🤖 Multi-LLM Consensus Validator")
st.markdown("This engine cross-verifies Spoilage and Market metrics across distinct model pipelines to eliminate analytical drift.")

task_type = st.selectbox("Task Type", ["Market Analysis", "Spoilage Prediction"])

col1, col2 = st.columns(2)
with col1:
    crop = st.text_input("Crop", value="Paddy")
with col2:
    district = st.text_input("District", value="Mandya")

query = st.text_area("User Query or Specific Conditions", value="What is the current market price and should I sell or store?")

if st.button("Run Consensus Validation", use_container_width=True):
    with st.spinner("Executing 3-Tier Multi-LLM Verification Pipeline..."):
        try:
            intent = "MARKET" if task_type == "Market Analysis" else "SPOILAGE"
            payload = {
                "intent": intent,
                "query": query.strip(),
                "crop": crop.strip(),
                "district": district.strip(),
                "lang": "English"
            }
            
            response = requests.post("http://localhost:8000/api/validate-consensus", json=payload, timeout=180)
            
            if response.status_code == 200:
                data = response.json()
                gemini_raw = data.get("gemini_raw", "No response.")
                github_raw = data.get("github_raw", "No response.")
                arbiter_json = data.get("arbiter_json", "{}")
                
                st.markdown("---")
                c1, c2 = st.columns(2)
                with c1:
                    st.subheader("Gemini Baseline")
                    st.info(gemini_raw)
                with c2:
                    st.subheader("GitHub Baseline")
                    st.info(github_raw)
                    
                st.markdown("---")
                st.subheader("🏆 Consolidated Verdict (Groq Arbiter Lineage)")
                
                # Attempt to parse and beautifully render the JSON block
                try:
                    match = re.search(r'\{.*\}', arbiter_json, re.DOTALL)
                    clean_json = match.group(0) if match else arbiter_json
                    
                    parsed = json.loads(clean_json)
                    md_lines = []
                    for k, v in parsed.items():
                        md_lines.append(f"- **{str(k).capitalize().replace('_', ' ')}**: {v}")
                    st.info("\n".join(md_lines))
                except Exception:
                    st.info(arbiter_json)
                    
            elif response.status_code == 500:
                error_detail = response.json().get('detail', str(response.text))
                st.error("Backend Server Error (500):")
                st.code(error_detail, language='text')
            else:
                st.error(f"Error {response.status_code}: {response.text}")
                
        except requests.exceptions.Timeout:
            st.error("Backend processing timed out.")
        except Exception as e:
            st.error(f"Unexpected Frontend Error: {str(e)}")

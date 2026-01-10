import os
import requests
import streamlit as st

API_BASE = os.getenv("VITE_API_URL", "http://localhost:8000")

st.set_page_config(page_title="OmicsDB Explorer")
st.title("OmicsDB — Gene Search Explorer")

query = st.text_input("Gene or protein name (e.g. BRCA1)")
if st.button("Search") and query:
    try:
        resp = requests.get(f"{API_BASE}/alphagenome/fetch", params={"query": query}, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        st.subheader("Raw response")
        st.json(data)
    except Exception as e:
        st.error(f"Error fetching data: {e}")

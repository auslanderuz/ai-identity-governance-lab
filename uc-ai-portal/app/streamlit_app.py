import os
import requests
import streamlit as st
import pandas as pd

UC_BASE_URL = os.getenv("UC_BASE_URL", "http://host.docker.internal:8085")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

st.set_page_config(page_title="Unity Catalog AI Portal", layout="wide")

st.title("Unity Catalog AI Governance Portal")
st.caption("Local Ollama-powered governance assistant for ICAM, Unity Catalog, and SailPoint/AAP readiness.")

def get_json(path):
    try:
        r = requests.get(f"{UC_BASE_URL}{path}", timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"error": str(e), "path": path}

def ask_ollama(prompt):
    try:
        r = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=90
        )
        r.raise_for_status()
        return r.json().get("response", "")
    except Exception as e:
        return f"Ollama unavailable or model not loaded: {e}"

st.sidebar.header("Connections")
st.sidebar.write(f"Unity Catalog: `{UC_BASE_URL}`")
st.sidebar.write(f"Ollama model: `{OLLAMA_MODEL}`")

st.header("Catalog Explorer")

catalogs = get_json("/api/2.1/unity-catalog/catalogs")
st.json(catalogs)

selected_catalog = st.text_input("Catalog name", value="advana")
selected_schema = st.text_input("Schema name", value="curated")
selected_table = st.text_input("Table name", value="claims")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("List Schemas"):
        st.json(get_json(f"/api/2.1/unity-catalog/schemas?catalog_name={selected_catalog}"))

with col2:
    if st.button("List Tables"):
        st.json(get_json(f"/api/2.1/unity-catalog/tables?catalog_name={selected_catalog}&schema_name={selected_schema}"))

with col3:
    if st.button("Get Table"):
        full_name = f"{selected_catalog}.{selected_schema}.{selected_table}"
        st.json(get_json(f"/api/2.1/unity-catalog/tables/{full_name}"))

st.header("AI Governance Assistant")

asset_context = st.text_area(
    "Asset context",
    value=f"""
Catalog: {selected_catalog}
Schema: {selected_schema}
Table/Data Asset: {selected_table}
Likely domain: WDP / ADVANA / ICAM
Possible sensitivity: PII, mission data, audit data
Identity source: Keycloak / Entra-style OIDC groups
Governance target: Unity Catalog + SailPoint/AAP
"""
)

task = st.selectbox(
    "AI task",
    [
        "Generate data asset description",
        "Recommend Unity Catalog tags",
        "Identify access-control risks",
        "Map to SailPoint role catalog",
        "Generate AAP-ready metadata",
        "Create TPM risk summary"
    ]
)

if st.button("Run Ollama Analysis"):
    prompt = f"""
You are an ICAM, Unity Catalog, and SailPoint/AAP data governance advisor.

Task: {task}

Analyze this Unity Catalog asset context:

{asset_context}

Return concise, practical recommendations suitable for a TPM preparing WDP-style ICAM/AAP migration.
"""
    st.write(ask_ollama(prompt))

st.header("Suggested Governance Workflow")

st.markdown("""
1. Discover catalog assets.
2. Identify missing descriptions and owners.
3. Classify sensitivity: public, internal, restricted, PII.
4. Map identity groups to Unity Catalog privileges.
5. Generate SailPoint/AAP role metadata.
6. Review privileged and restricted-data access.
7. Export recommendations for governance board review.
""")

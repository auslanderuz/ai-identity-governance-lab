import requests
import pandas as pd
import streamlit as st
import plotly.express as px

API = "http://role-discovery-api:8010"

st.set_page_config(page_title="Role Discovery", layout="wide")

st.title("Role Discovery")
st.caption("WDP-style ICAM role inventory, rationalization, and SailPoint-ready catalog generation")

summary = requests.get(f"{API}/roles/summary").json()
roles = pd.DataFrame(requests.get(f"{API}/roles").json())
high_risk = pd.DataFrame(requests.get(f"{API}/roles/high-risk").json())
dupes = pd.DataFrame(requests.get(f"{API}/roles/duplicates").json())
missing = pd.DataFrame(requests.get(f"{API}/roles/missing-descriptions").json())
nonstandard = pd.DataFrame(requests.get(f"{API}/roles/non-standard").json())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Roles", summary["total_roles"])
c2.metric("High-Risk Roles", summary["high_risk_count"])
c3.metric("Missing Descriptions", summary["missing_descriptions"])
c4.metric("Non-Standard Roles", summary["non_standard"])

st.subheader("Roles by Source System")
source_df = pd.DataFrame(
    [{"source_system": k, "count": v} for k, v in summary["by_source_system"].items()]
)
st.plotly_chart(px.bar(source_df, x="source_system", y="count"), use_container_width=True)

st.subheader("Normalized Role Inventory")
st.dataframe(roles, use_container_width=True)

st.subheader("High-Risk Roles")
st.dataframe(high_risk, use_container_width=True)

st.subheader("Duplicate Role Candidates")
st.dataframe(dupes, use_container_width=True)

st.subheader("Missing Descriptions")
st.dataframe(missing, use_container_width=True)

st.subheader("Non-Standard Roles")
st.dataframe(nonstandard, use_container_width=True)

st.subheader("AI Cleanup Recommendations")
if st.button("Run AI Cleanup Analysis"):
    result = requests.get(f"{API}/roles/ai/cleanup").json()
    st.write(result["analysis"])

st.subheader("AI Suggested Role Descriptions")
if st.button("Generate Missing Descriptions"):
    result = requests.get(f"{API}/roles/ai/descriptions").json()
    st.write(result["analysis"])

st.subheader("AI Non-Standard Role Classification")
if st.button("Classify Non-Standard Roles"):
    result = requests.get(f"{API}/roles/ai/non-standard").json()
    st.write(result["analysis"])

st.subheader("AI AAP-Ready Metadata")
if st.button("Generate AAP Metadata"):
    result = requests.get(f"{API}/roles/ai/aap-metadata").json()
    st.write(result["analysis"])

st.subheader("Exports")
st.markdown(f"[Download CSV]({API}/roles/export/csv)")
st.markdown(f"[Download JSON]({API}/roles/export/json)")
st.markdown(f"[Download SailPoint Role Catalog Export]({API}/roles/export/sailpoint)")

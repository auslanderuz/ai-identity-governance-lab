import requests
import pandas as pd
import streamlit as st

API = "http://lifecycle-sim-api:8020"

st.set_page_config(page_title="Identity Lifecycle", layout="wide")

st.title("Identity Lifecycle")
st.caption("midPoint-style IGA lifecycle simulator: joiner, mover, leaver, Keycloak sync, and Unity Catalog access mapping.")

def get_users():
    return pd.DataFrame(requests.get(f"{API}/lifecycle/users").json())

def get_role_map():
    return requests.get(f"{API}/lifecycle/role-map").json()

tab1, tab2, tab3, tab4 = st.tabs(["Users", "Joiner", "Mover/Leaver", "Sync"])

with tab1:
    st.subheader("Lifecycle Users")
    users = get_users()
    st.dataframe(users, use_container_width=True)

    st.subheader("Business Role to Access Mapping")
    st.json(get_role_map())

with tab2:
    st.subheader("Create Joiner")
    employee_id = st.text_input("Employee ID", "E2001")
    username = st.text_input("Username", "dana.steward")
    email = st.text_input("Email", "dana.steward@example.mil")
    display_name = st.text_input("Display Name", "Dana Steward")
    department = st.text_input("Department", "Data Governance")
    business_role = st.selectbox("Business Role", list(get_role_map().keys()))

    if st.button("Create Joiner"):
        payload = {
            "employee_id": employee_id,
            "username": username,
            "email": email,
            "display_name": display_name,
            "department": department,
            "business_role": business_role
        }
        r = requests.post(f"{API}/lifecycle/joiner", json=payload)
        st.json(r.json())

with tab3:
    st.subheader("Mover")
    users = get_users()
    selected_user = st.selectbox("User", users["username"].tolist())
    new_role = st.selectbox("New Business Role", list(get_role_map().keys()))
    new_department = st.text_input("New Department", "Mission Analytics")

    if st.button("Process Mover"):
        payload = {
            "username": selected_user,
            "new_business_role": new_role,
            "new_department": new_department
        }
        r = requests.post(f"{API}/lifecycle/mover", json=payload)
        st.json(r.json())

    st.subheader("Leaver")
    leaver_user = st.selectbox("Leaver User", users["username"].tolist(), key="leaver_user")

    if st.button("Process Leaver"):
        payload = {"username": leaver_user}
        r = requests.post(f"{API}/lifecycle/leaver", json=payload)
        st.json(r.json())

with tab4:
    st.subheader("Sync Lifecycle Users to Keycloak")

    st.write("This pushes users, attributes, and mapped groups to Keycloak using the Keycloak Admin API.")

    if st.button("Sync to Keycloak"):
        r = requests.post(f"{API}/lifecycle/sync-keycloak")
        st.json(r.json())

import os
import requests

KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "http://keycloak:8080")
REALM = os.getenv("KEYCLOAK_REALM", "DISA-ICAM")
ADMIN_USER = os.getenv("KEYCLOAK_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("KEYCLOAK_ADMIN_PASSWORD", "adminpass")

def get_admin_token():
    url = f"{KEYCLOAK_URL}/realms/master/protocol/openid-connect/token"

    data = {
        "client_id": "admin-cli",
        "username": ADMIN_USER,
        "password": ADMIN_PASSWORD,
        "grant_type": "password"
    }

    r = requests.post(url, data=data, timeout=15)
    r.raise_for_status()
    return r.json()["access_token"]

def headers():
    return {
        "Authorization": f"Bearer {get_admin_token()}",
        "Content-Type": "application/json"
    }

def ensure_group(group_name):
    h = headers()

    r = requests.get(
        f"{KEYCLOAK_URL}/admin/realms/{REALM}/groups",
        headers=h,
        timeout=15
    )
    r.raise_for_status()

    groups = r.json()
    for group in groups:
        if group.get("name") == group_name:
            return group["id"]

    r = requests.post(
        f"{KEYCLOAK_URL}/admin/realms/{REALM}/groups",
        headers=h,
        json={"name": group_name},
        timeout=15
    )
    r.raise_for_status()

    r = requests.get(
        f"{KEYCLOAK_URL}/admin/realms/{REALM}/groups",
        headers=h,
        timeout=15
    )
    r.raise_for_status()

    for group in r.json():
        if group.get("name") == group_name:
            return group["id"]

    raise RuntimeError(f"Could not create/find group {group_name}")

def find_user_id(username):
    h = headers()

    r = requests.get(
        f"{KEYCLOAK_URL}/admin/realms/{REALM}/users",
        headers=h,
        params={"username": username},
        timeout=15
    )
    r.raise_for_status()

    users = r.json()
    if users:
        return users[0]["id"]

    return None

def create_or_update_user(user):
    h = headers()
    user_id = find_user_id(user["username"])

    payload = {
        "username": user["username"],
        "email": user["email"],
        "firstName": user["display_name"].split(" ")[0],
        "lastName": " ".join(user["display_name"].split(" ")[1:]) or user["display_name"],
        "enabled": user["status"] == "ACTIVE",
        "emailVerified": True,
        "attributes": {
            "employee_id": user.get("employee_id", ""),
            "department": user.get("department", ""),
            "business_role": user.get("business_role", ""),
            "lifecycle_state": user.get("lifecycle_state", "")
        }
    }

    if not user_id:
        r = requests.post(
            f"{KEYCLOAK_URL}/admin/realms/{REALM}/users",
            headers=h,
            json=payload,
            timeout=15
        )
        r.raise_for_status()
        user_id = find_user_id(user["username"])

        password_payload = {
            "type": "password",
            "value": "Password123!",
            "temporary": False
        }

        r = requests.put(
            f"{KEYCLOAK_URL}/admin/realms/{REALM}/users/{user_id}/reset-password",
            headers=h,
            json=password_payload,
            timeout=15
        )
        r.raise_for_status()
    else:
        r = requests.put(
            f"{KEYCLOAK_URL}/admin/realms/{REALM}/users/{user_id}",
            headers=h,
            json=payload,
            timeout=15
        )
        r.raise_for_status()

    return user_id

def assign_groups(user_id, groups):
    h = headers()

    for group_name in groups:
        group_id = ensure_group(group_name)

        r = requests.put(
            f"{KEYCLOAK_URL}/admin/realms/{REALM}/users/{user_id}/groups/{group_id}",
            headers=h,
            timeout=15
        )
        r.raise_for_status()

def sync_user(user):
    user_id = create_or_update_user(user)

    if user.get("status") == "ACTIVE":
        assign_groups(user_id, user.get("keycloak_groups", []))

    return {
        "username": user["username"],
        "keycloak_user_id": user_id,
        "status": user["status"],
        "groups_synced": user.get("keycloak_groups", [])
    }

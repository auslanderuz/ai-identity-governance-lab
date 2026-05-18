import json
from pathlib import Path
from datetime import datetime

DATA_FILE = Path("/app/data/lifecycle_users.json")
DATA_FILE.parent.mkdir(exist_ok=True)

ROLE_MAP = {
    "Data Engineer": {
        "keycloak_groups": ["UC-Data-Engineers", "UC-Mission-Users"],
        "uc_access": ["advana.curated:SELECT", "advana.curated:MODIFY"]
    },
    "Audit Reader": {
        "keycloak_groups": ["UC-Audit-Readers"],
        "uc_access": ["audit.security:SELECT", "disa_icam.security:SELECT"]
    },
    "Mission User": {
        "keycloak_groups": ["UC-Mission-Users"],
        "uc_access": ["advana.curated:SELECT"]
    },
    "Contractor": {
        "keycloak_groups": ["UC-Contractors"],
        "uc_access": ["advana.curated:SELECT_LIMITED"]
    },
    "Data Steward": {
        "keycloak_groups": ["UC-Data-Stewards", "UC-Mission-Users"],
        "uc_access": ["advana.curated:SELECT", "advana.curated:MODIFY", "advana.mission:MODIFY"]
    },
    "Admin": {
        "keycloak_groups": ["UC-Admins"],
        "uc_access": ["*:ALL_PRIVILEGES"]
    }
}

DEFAULT_USERS = [
    {
        "employee_id": "E1001",
        "username": "alice.admin",
        "email": "alice.admin@example.mil",
        "display_name": "Alice Admin",
        "department": "Platform",
        "business_role": "Admin",
        "status": "ACTIVE",
        "lifecycle_state": "joiner",
        "last_action": "seeded"
    },
    {
        "employee_id": "E1002",
        "username": "bob.analyst",
        "email": "bob.analyst@example.mil",
        "display_name": "Bob Analyst",
        "department": "Mission Analytics",
        "business_role": "Mission User",
        "status": "ACTIVE",
        "lifecycle_state": "joiner",
        "last_action": "seeded"
    },
    {
        "employee_id": "E1003",
        "username": "charlie.contractor",
        "email": "charlie.contractor@example.mil",
        "display_name": "Charlie Contractor",
        "department": "External Support",
        "business_role": "Contractor",
        "status": "ACTIVE",
        "lifecycle_state": "joiner",
        "last_action": "seeded"
    }
]

def now():
    return datetime.utcnow().isoformat() + "Z"

def load_users():
    if not DATA_FILE.exists():
        save_users(DEFAULT_USERS)
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(DATA_FILE, "w") as f:
        json.dump(users, f, indent=2)

def enrich_user(user):
    mapping = ROLE_MAP.get(user.get("business_role"), {})
    user["keycloak_groups"] = mapping.get("keycloak_groups", [])
    user["unity_catalog_access"] = mapping.get("uc_access", [])
    return user

def list_users():
    return [enrich_user(u) for u in load_users()]

def get_role_map():
    return ROLE_MAP

def joiner(user):
    users = load_users()
    user["status"] = "ACTIVE"
    user["lifecycle_state"] = "joiner"
    user["last_action"] = f"joiner created at {now()}"
    users.append(user)
    save_users(users)
    return enrich_user(user)

def mover(username, new_business_role, new_department=None):
    users = load_users()
    for user in users:
        if user["username"] == username:
            user["business_role"] = new_business_role
            if new_department:
                user["department"] = new_department
            user["lifecycle_state"] = "mover"
            user["last_action"] = f"mover updated at {now()}"
            save_users(users)
            return enrich_user(user)
    raise ValueError("User not found")

def leaver(username):
    users = load_users()
    for user in users:
        if user["username"] == username:
            user["status"] = "DISABLED"
            user["lifecycle_state"] = "leaver"
            user["business_role"] = "Removed"
            user["last_action"] = f"leaver disabled at {now()}"
            save_users(users)
            return user
    raise ValueError("User not found")

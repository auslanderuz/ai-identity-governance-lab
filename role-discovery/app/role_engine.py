import re
import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = "/app/data/roles.db"
EXPORT_DIR = Path("/app/exports")
EXPORT_DIR.mkdir(exist_ok=True)

PROGRAMS = ["ADVANA", "ICAM", "LOGISTICS", "MEDDATA", "FINOPS"]
USE_CASES = ["CLAIMS", "READINESS", "AUDIT", "PII", "SUPPLY", "MLFEATURES"]
ENVS = ["n", "r", "s"]
PERSONAS = ["consumer", "contributor", "tester", "dataengineer", "builder", "leadbuilder", "admin"]
SOURCES = ["AD", "Databricks", "Qlik", "Tableau", "Collibra", "Postgres", "AppLocalRBAC", "Immuta"]

def generate_mock_roles():
    rows = []
    i = 1

    for source in SOURCES:
        for program in PROGRAMS:
            for use_case in USE_CASES:
                for env in ENVS:
                    for persona in PERSONAS:
                        app = source.lower().replace(" ", "_")

                        prefix = {
                            "AD": "WDP",
                            "Databricks": "DBX",
                            "Qlik": "QLIK",
                            "Tableau": "TAB",
                            "Immuta": "IMMUTA"
                        }.get(source, "APP")

                        role = f"{prefix}_{program}_{use_case}_{env}_{persona}"

                        privileged = persona in ["admin", "leadbuilder"]
                        pii = use_case in ["PII", "CLAIMS"]
                        service_principal = i % 37 == 0
                        missing_description = i % 11 == 0
                        missing_owner = i % 17 == 0

                        rows.append({
                            "role": role,
                            "source_system": source,
                            "application": app,
                            "raw_description": "" if missing_description else f"{persona} access for {program} {use_case} in {env}",
                            "owner": "" if missing_owner else f"{program.lower()}-owner@example.mil",
                            "is_service_principal": service_principal,
                            "is_privileged": privileged,
                            "is_pii_restricted": pii,
                            "last_used_days": 999 if env == "s" and i % 5 == 0 else i % 180
                        })

                        i += 1

    messy = [
        ("superuser_old_do_not_delete", "AppLocalRBAC"),
        ("qlik temp access john", "Qlik"),
        ("DBX_ADMIN_ALL_WORKSPACES", "Databricks"),
        ("Tableau-Finance-Extract-Publisher", "Tableau"),
        ("immuta pii unrestricted", "Immuta"),
        ("svc_wdp_pipeline_owner", "AD"),
        ("legacy_collibra_full_control", "Collibra"),
        ("postgres_readwrite_everything", "Postgres"),
    ]

    for name, source in messy:
        rows.append({
            "role": name,
            "source_system": source,
            "application": source.lower(),
            "raw_description": "",
            "owner": "",
            "is_service_principal": "svc" in name.lower(),
            "is_privileged": any(x in name.lower() for x in ["admin", "superuser", "full_control", "owner"]),
            "is_pii_restricted": "pii" in name.lower(),
            "last_used_days": 400
        })

    return rows

def normalize_role(row):
    role = row["role"]
    parts = re.split(r"[_\-\s]+", role)

    program = None
    use_case = None
    environment = None
    persona = None

    for p in parts:
        if p.upper() in PROGRAMS:
            program = p.upper()
        if p.upper() in USE_CASES:
            use_case = p.upper()
        if p.lower() in ENVS:
            environment = p.lower()
        if p.lower() in PERSONAS:
            persona = p.lower()

    is_standard = bool(program and use_case and environment and persona)
    access_type = "PRIVILEGED" if row["is_privileged"] else "AUTHORIZED"

    risk = 0
    if access_type == "PRIVILEGED":
        risk += 30
    if row["is_pii_restricted"]:
        risk += 25
    if row["is_service_principal"]:
        risk += 20
    if not row["raw_description"]:
        risk += 10
    if not row["owner"]:
        risk += 10
    if not is_standard:
        risk += 15
    if row["last_used_days"] > 365:
        risk += 10

    return {
        "role": role,
        "source_system": row["source_system"],
        "application": row["application"],
        "program": program or "",
        "use_case": use_case or "",
        "environment": environment or "",
        "persona": persona or "",
        "access_type": access_type,
        "description": row["raw_description"],
        "owner": row["owner"],
        "risk_score": min(risk, 100),
        "is_standard": is_standard,
        "is_service_principal": bool(row["is_service_principal"]),
        "is_pii_restricted": bool(row["is_pii_restricted"]),
        "last_used_days": int(row["last_used_days"])
    }

def init_db():
    conn = sqlite3.connect(DB_PATH)
    rows = [normalize_role(r) for r in generate_mock_roles()]
    df = pd.DataFrame(rows)
    df.to_sql("roles", conn, if_exists="replace", index=False)
    conn.close()
    return len(df)

def clean_df(df):
    df = df.fillna("")
    for col in ["is_standard", "is_service_principal", "is_pii_restricted"]:
        if col in df.columns:
            df[col] = df[col].astype(bool)
    if "risk_score" in df.columns:
        df["risk_score"] = df["risk_score"].astype(int)
    if "last_used_days" in df.columns:
        df["last_used_days"] = df["last_used_days"].astype(int)
    return df

def get_roles():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM roles", conn)
    conn.close()
    return clean_df(df)

def summary():
    df = get_roles()
    return {
        "total_roles": int(len(df)),
        "by_source_system": {str(k): int(v) for k, v in df["source_system"].value_counts().to_dict().items()},
        "high_risk_count": int((df["risk_score"] >= 60).sum()),
        "missing_descriptions": int((df["description"] == "").sum()),
        "missing_owners": int((df["owner"] == "").sum()),
        "non_standard": int((df["is_standard"] == False).sum()),
        "service_principals": int((df["is_service_principal"] == True).sum()),
        "privileged_roles": int((df["access_type"] == "PRIVILEGED").sum())
    }

def high_risk():
    df = get_roles()
    return df[df["risk_score"] >= 60].sort_values("risk_score", ascending=False)

def missing_descriptions():
    df = get_roles()
    return df[df["description"] == ""]

def non_standard():
    df = get_roles()
    return df[df["is_standard"] == False]

def duplicates():
    df = get_roles()
    standard = df[
        (df["program"] != "") &
        (df["use_case"] != "") &
        (df["environment"] != "") &
        (df["persona"] != "")
    ]

    if standard.empty:
        return standard

    dupes = standard.groupby(
        ["program", "use_case", "environment", "persona"],
        group_keys=False
    ).filter(lambda x: len(x) > 1)

    return dupes.sort_values(["program", "use_case", "environment", "persona", "source_system"])

def analyze_cleanup():
    df = get_roles()
    dupes = duplicates()

    return {
        "role_explosion_candidates": int(len(dupes)),
        "unused_s_roles": int(((df["environment"] == "s") & (df["last_used_days"] > 365)).sum()),
        "duplicate_cross_tool_roles": int(len(dupes)),
        "roles_without_descriptions": int((df["description"] == "").sum()),
        "roles_without_owners": int((df["owner"] == "").sum()),
        "non_standard_roles": int((df["is_standard"] == False).sum()),
        "recommendations": [
            "Consolidate same use-case roles across AD, Databricks, Immuta, Qlik, Tableau, and application-local RBAC.",
            "Prioritize privileged, service principal, and PII/restricted roles for owner validation.",
            "Retire unused -s roles older than 365 days after mission-owner confirmation.",
            "Generate descriptions before SailPoint/AAP migration.",
            "Map normalized personas to SailPoint business roles and technical entitlements.",
            "Separate service principal roles from human-user roles."
        ]
    }

def export_csv():
    path = EXPORT_DIR / "role_inventory.csv"
    get_roles().to_csv(path, index=False)
    return str(path)

def export_json():
    path = EXPORT_DIR / "role_inventory.json"
    get_roles().to_json(path, orient="records", indent=2)
    return str(path)

def export_sailpoint():
    df = get_roles()

    out = pd.DataFrame({
        "role": df["role"],
        "displayName": df["role"].str.replace("_", " ", regex=False).str.title(),
        "description": df["description"].where(df["description"] != "", "AI-generated description required before migration"),
        "accessType": df["access_type"],
        "applicationName": df["application"],
        "sodroletype": df["access_type"].apply(lambda x: "Privileged" if x == "PRIVILEGED" else "Business"),
        "sodconflicts": df["access_type"].apply(lambda x: "Admin-With-Approver" if x == "PRIVILEGED" else ""),
        "attr1_field_name": "environment",
        "attr1_Behavior": "Equals",
        "attr1_Values": df["environment"],
        "attr2_field_name": "persona",
        "attr2_Behavior": "Equals",
        "attr2_Values": df["persona"]
    })

    path = EXPORT_DIR / "sailpoint_role_catalog_export.csv"
    out.to_csv(path, index=False)
    return str(path)

from fastapi import FastAPI
from fastapi.responses import FileResponse
from app.role_engine import (
    init_db,
    get_roles,
    summary,
    high_risk,
    missing_descriptions,
    non_standard,
    duplicates,
    analyze_cleanup,
    export_csv,
    export_json,
    export_sailpoint
)
from app.ai_layer import (
    ai_cleanup_summary,
    ai_descriptions,
    ai_classify_nonstandard,
    ai_aap_metadata
)

app = FastAPI(title="WDP ICAM Role Discovery Simulator")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def root():
    return {
        "service": "role-discovery",
        "purpose": "WDP-style ICAM role inventory and SailPoint role rationalization simulator"
    }

@app.get("/roles")
def roles():
    return get_roles().to_dict(orient="records")

@app.get("/roles/summary")
def roles_summary():
    return summary()

@app.get("/roles/high-risk")
def roles_high_risk():
    return high_risk().to_dict(orient="records")

@app.get("/roles/missing-descriptions")
def roles_missing_descriptions():
    return missing_descriptions().to_dict(orient="records")

@app.get("/roles/non-standard")
def roles_non_standard():
    return non_standard().to_dict(orient="records")

@app.get("/roles/duplicates")
def roles_duplicates():
    return duplicates().to_dict(orient="records")

@app.post("/roles/analyze")
def roles_analyze():
    return analyze_cleanup()

@app.get("/roles/ai/cleanup")
def ai_cleanup():
    return {"analysis": ai_cleanup_summary()}

@app.get("/roles/ai/descriptions")
def ai_role_descriptions():
    return {"analysis": ai_descriptions()}

@app.get("/roles/ai/non-standard")
def ai_non_standard():
    return {"analysis": ai_classify_nonstandard()}

@app.get("/roles/ai/aap-metadata")
def ai_aap():
    return {"analysis": ai_aap_metadata()}

@app.get("/roles/export/csv")
def download_csv():
    return FileResponse(export_csv(), filename="role_inventory.csv")

@app.get("/roles/export/json")
def download_json():
    return FileResponse(export_json(), filename="role_inventory.json")

@app.get("/roles/export/sailpoint")
def download_sailpoint():
    return FileResponse(export_sailpoint(), filename="sailpoint_role_catalog_export.csv")

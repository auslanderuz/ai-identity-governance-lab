from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.lifecycle_engine import list_users, get_role_map, joiner, mover, leaver
from app.keycloak_sync import sync_user

app = FastAPI(title="midPoint-style Lifecycle Simulator")

class JoinerRequest(BaseModel):
    employee_id: str
    username: str
    email: str
    display_name: str
    department: str
    business_role: str

class MoverRequest(BaseModel):
    username: str
    new_business_role: str
    new_department: str | None = None

class LeaverRequest(BaseModel):
    username: str

@app.get("/")
def root():
    return {
        "service": "lifecycle-sim",
        "purpose": "midPoint-style IGA lifecycle simulator for joiner/mover/leaver and Keycloak provisioning"
    }

@app.get("/lifecycle/users")
def users():
    return list_users()

@app.get("/lifecycle/role-map")
def role_map():
    return get_role_map()

@app.post("/lifecycle/joiner")
def create_joiner(req: JoinerRequest):
    return joiner(req.model_dump())

@app.post("/lifecycle/mover")
def update_mover(req: MoverRequest):
    try:
        return mover(req.username, req.new_business_role, req.new_department)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/lifecycle/leaver")
def disable_leaver(req: LeaverRequest):
    try:
        return leaver(req.username)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/lifecycle/sync-keycloak")
def sync_all_keycloak():
    results = []
    for user in list_users():
        results.append(sync_user(user))
    return {
        "synced": len(results),
        "results": results
    }

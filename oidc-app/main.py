from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

@app.get("/")
async def home():
    return HTMLResponse("""
    <h1>OIDC Test App</h1>
    <p>Keycloak integration coming next.</p>
    """)

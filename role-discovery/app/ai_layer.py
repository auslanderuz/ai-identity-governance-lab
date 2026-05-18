import requests
from app.role_engine import analyze_cleanup, non_standard, missing_descriptions, high_risk

OLLAMA_URL = "http://ollama:11434/api/generate"
MODEL = "llama3.1:8b"

def call_ollama(prompt: str):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )
        response.raise_for_status()
        return response.json().get("response", "")
    except Exception as e:
        return f"Ollama unavailable or model not pulled. Fallback analysis used. Error: {e}"

def ai_cleanup_summary():
    findings = analyze_cleanup()
    prompt = f"""
You are an ICAM and SailPoint role-engineering advisor.

Analyze these WDP-style role discovery findings and provide:
1. cleanup opportunities
2. role rationalization strategy
3. SailPoint role catalog mapping approach
4. AAP migration risk reduction plan

Findings:
{findings}
"""
    return call_ollama(prompt)

def ai_descriptions():
    df = missing_descriptions().head(20)
    sample = df[["role", "source_system", "program", "use_case", "environment", "persona", "access_type"]].to_dict(orient="records")

    prompt = f"""
Generate concise SailPoint-ready role descriptions for these roles.
Use mission/data governance language. Keep each description under 25 words.

Roles:
{sample}
"""
    return call_ollama(prompt)

def ai_classify_nonstandard():
    df = non_standard().head(20)
    sample = df[["role", "source_system", "access_type", "risk_score"]].to_dict(orient="records")

    prompt = f"""
Classify these non-standard roles into normalized ICAM categories.

Return:
role
likely application
likely persona
likely access type
migration risk
recommended cleanup action

Roles:
{sample}
"""
    return call_ollama(prompt)

def ai_aap_metadata():
    df = high_risk().head(20)
    sample = df[["role", "source_system", "application", "access_type", "risk_score"]].to_dict(orient="records")

    prompt = f"""
Generate AAP-ready metadata recommendations for these high-risk roles.

Include:
role owner
description
access justification
approval workflow
review cadence
SoD notes
migration risk

Roles:
{sample}
"""
    return call_ollama(prompt)

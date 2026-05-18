# ICAM Federation + Unity Catalog + AI Role Discovery Lab

This lab demonstrates how ICAM, Unity Catalog, SailPoint/AAP role rationalization, and local AI can reduce WDP-style migration risk.

## Components

- Keycloak: OIDC/SAML federation simulation
- midPoint: SailPoint-like IGA simulation
- SCIM API: provisioning/deprovisioning simulation
- Role Discovery: WDP-style role inventory and rationalization
- Ollama: local AI analysis
- Unity Catalog: governed data/AI asset catalog
- UC AI Portal: AI-assisted governance portal

## Main URLs

| Component | URL |
|---|---|
| Keycloak | http://localhost:8080 |
| Unity Catalog UI | http://localhost:3005 |
| Unity Catalog API | http://localhost:8085 |
| Role Discovery UI | http://localhost:8510 |
| UC AI Portal | http://localhost:8520 |
| Role Discovery API | http://localhost:8010/docs |
| Ollama | http://localhost:11434 |

## Demo Flow

1. Show Keycloak as the identity/federation layer.
2. Show Role Discovery UI for raw role inventory.
3. Explain normalization into program, use case, environment, persona, and access type.
4. Show high-risk roles, missing descriptions, and duplicates.
5. Run Ollama cleanup recommendations.
6. Export SailPoint/AAP-ready role catalog.
7. Show Unity Catalog UI as governed data/AI asset catalog.
8. Show UC AI Portal for metadata and access-governance recommendations.

## TPM Value

This lab shows how a TPM can reduce ICAM/AAP migration risk by making role inventories explainable, rationalized, auditable, and exportable before onboarding them into SailPoint and Unity Catalog governance workflows.

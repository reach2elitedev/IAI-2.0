"""
IAI (Industrialists AI Agent) - Backend entry point.

Wires together the API layer, agent orchestrator, and security middleware.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import auth, users, employees, companies, agents

app = FastAPI(
    title="IAI - Industrialists AI Agent",
    description="Industrial operating system with role-aware AI agents",
    version="0.1.0",
)

# TODO: restrict origins before production deployment
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(employees.router, prefix="/api/employees", tags=["employees"])
app.include_router(companies.router, prefix="/api/companies", tags=["companies"])
app.include_router(agents.router, prefix="/api/agents", tags=["agents"])


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "IAI backend"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

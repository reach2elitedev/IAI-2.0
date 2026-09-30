"""RAE OS — FastAPI entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import auth_router, analytics_router, workflow_router, chat_router

app = FastAPI(title="RAE — Executive AI OS", version="0.1.0")

# Demo-permissive CORS. Lock this down to your real frontend origin in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(analytics_router.router)
app.include_router(workflow_router.router)
app.include_router(chat_router.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "RAE Executive AI OS"}

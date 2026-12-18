from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from app.database.connection import Base, engine
from app.routes.workspaces import router as workspaces_router
from app.routes.projects import router as projects_router
from app.models.user import User
from app.models.master_workspace import Master_workspace
from app.routes.auth import router as auth_router


app = FastAPI(
    title="NexaWork API",
    description="Multi-Tenant Company Management System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(workspaces_router)
app.include_router(auth_router)
app.include_router(projects_router)

Base.metadata.create_all(bind=engine)
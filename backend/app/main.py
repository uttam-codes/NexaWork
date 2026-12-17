from fastapi import FastAPI
from app.database.connection import Base, engine
from app.routes.workspaces import router as workspaces_router


app = FastAPI(
    title="NexaWork API",
    description="Multi-Tenant Company Management System",
    version="1.0.0"
)

app.include_router(workspaces_router)

Base.metadata.create_all(bind=engine)
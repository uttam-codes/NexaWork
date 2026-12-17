from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.connection import get_db, make_tenant_identity, create_tenant_database, create_tenant_tables, delete_tenant_database
from app.schemas.workspace import WorkspaceCreate, WorkspaceUpdate
from app.models.master_workspace import Master_workspace
from app.models.user import User
from app.core.security import hash_password


router = APIRouter(tags=["Workspace Management"])

#---------------Get Single Workspace------------------
@router.get("/workspaces/{workspace_id}")
def get_workspace(workspace_id: int, db: Session = Depends(get_db)):
    workspace = (
        db.query(Master_workspace)
        .filter(Master_workspace.id == workspace_id)
        .first()
    )

    if workspace is None:
        return {"message": "Workspace not found"}

    return {
        "id": workspace.id,
        "workspace_name": workspace.workspace_name,
        "owner_name": workspace.owner_name,
        "owner_email": workspace.owner_email,
        "company_name": workspace.company_name,
        "company_size": workspace.company_size,
        "industry": workspace.industry,
        "tenant_id": str(workspace.tenant_id),
        "database_name": workspace.database_name,
    }

#---------------Get all Workspace------------------
@router.get("/workspaces")
def list_workspaces(db: Session = Depends(get_db)):
    workspaces = db.query(Master_workspace).order_by(Master_workspace.id).all()

    return [
        {
            "id": workspace.id,
            "workspace_name": workspace.workspace_name,
            "owner_name": workspace.owner_name,
            "owner_email": workspace.owner_email,
            "company_name": workspace.company_name,
            "company_size": workspace.company_size,
            "industry": workspace.industry,
            "tenant_id": str(workspace.tenant_id),
            "database_name": workspace.database_name,
        }
        for workspace in workspaces
    ]


#-----------Add New Workspace and create workspace respective new copy db--------------
@router.post("/workspaces")
def create_workspace(data: WorkspaceCreate, db: Session = Depends(get_db)):
    tenant_id, database_name = make_tenant_identity(data.workspace_name)
    create_tenant_database(database_name)
    create_tenant_tables(database_name)
    
    new_workspace = Master_workspace(
    workspace_name=data.workspace_name,
    owner_name=data.owner_name,
    owner_email=data.owner_email,
    company_name=data.company_name,
    company_size=data.company_size,
    industry=data.industry,
    database_url="pending",
    tenant_id=tenant_id,
    database_name=database_name,
    )

    db.add(new_workspace)
    db.flush()
    owner_user = User(
        owner_name=data.owner_name,
        email=data.owner_email,
        password_hash=hash_password(data.password),
        workspace_id=new_workspace.id,
        )
    db.add(owner_user)
    db.commit()
    db.refresh(new_workspace)

    return {
        "id": new_workspace.id,
        "workspace_name": new_workspace.workspace_name,
        "owner_email": new_workspace.owner_email,
        "company_name": new_workspace.company_name,
        "tenant_id": str(new_workspace.tenant_id),
        "database_name": new_workspace.database_name,
    }


#---------------Update Workspace------------------
@router.patch("/workspaces/{workspace_id}")
def update_workspace(
    workspace_id: int,
    data: WorkspaceUpdate,
    db: Session = Depends(get_db),
):
    workspace = (
        db.query(Master_workspace)
        .filter(Master_workspace.id == workspace_id)
        .first()
    )

    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")

    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(workspace, field, value)

    db.commit()
    db.refresh(workspace)

    return {
        "id": workspace.id,
        "workspace_name": workspace.workspace_name,
        "owner_name": workspace.owner_name,
        "owner_email": workspace.owner_email,
        "company_name": workspace.company_name,
        "company_size": workspace.company_size,
        "industry": workspace.industry,
        "tenant_id": str(workspace.tenant_id),
        "database_name": workspace.database_name,
    }

#---------------Delete Workspace------------------
@router.delete("/workspaces/{workspace_id}")
def delete_workspace(
    workspace_id: int,
    db: Session = Depends(get_db),
):
    workspace = (
        db.query(Master_workspace)
        .filter(Master_workspace.id == workspace_id)
        .first()
    )

    if workspace is None:
        return {"message": "Workspace not found"}
    
    if workspace.database_name:
        delete_tenant_database(workspace.database_name)

    db.delete(workspace)
    db.commit()

    return {"message": "Workspace deleted"}
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.connection import get_db, make_tenant_identity, create_tenant_database, create_tenant_tables, delete_tenant_database
from app.schemas.workspace import WorkspaceCreate, WorkspaceUpdate
from app.models.master_workspace import Master_workspace
from app.models.user import User
from app.core.security import hash_password, get_current_user_id



router = APIRouter(tags=["Workspace Management"])

#---------------My Workspace-------------------------------
@router.get("/my-workspace")
def get_my_workspace(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    workspace = (
        db.query(Master_workspace)
        .filter(Master_workspace.id == user.workspace_id)
        .first()
    )

    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")

    return {
        "workspace_name": workspace.workspace_name,
        "owner_name": workspace.owner_name,
        "owner_email": workspace.owner_email,
        "company_name": workspace.company_name,
        "company_size": workspace.company_size,
        "industry": workspace.industry,
    }

#---------------Get Current User Workspace------------------
@router.get("/my-workspace")
def get_my_workspace(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    workspace = (
        db.query(Master_workspace)
        .filter(Master_workspace.id == user.workspace_id)
        .first()
    )

    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")

    return {
        "id": workspace.id,
        "workspace_name": workspace.workspace_name,
        "owner_name": workspace.owner_name,
        "owner_email": workspace.owner_email,
        "company_name": workspace.company_name,
        "company_size": workspace.company_size,
        "industry": workspace.industry,
    }

#---------------Get Single Workspace------------------
@router.get("/workspaces/{workspace_id}")
def get_workspace(workspace_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    workspace = (
        db.query(Master_workspace)
        .filter(Master_workspace.id == workspace_id)
        .first()
    )

    if workspace is None:
        return {"message": "Workspace not found"}

    if workspace.id != (
        db.query(User.workspace_id)
        .filter(User.id == user_id)
        .scalar()
    ):
        raise HTTPException(status_code=403, detail="Not allowed to access this workspace")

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
# @router.get("/workspaces")
# def list_workspaces(db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
#     workspaces = db.query(Master_workspace).order_by(Master_workspace.id).all()

#     return [
#         {
#             "id": workspace.id,
#             "workspace_name": workspace.workspace_name,
#             "owner_name": workspace.owner_name,
#             "owner_email": workspace.owner_email,
#             "company_name": workspace.company_name,
#             "company_size": workspace.company_size,
#             "industry": workspace.industry,
#             "tenant_id": str(workspace.tenant_id),
#             "database_name": workspace.database_name,
#         }
#         for workspace in workspaces
#     ]


#-----------Add New Workspace and create workspace respective new copy db--------------
@router.post("/workspaces")
def create_workspace(data: WorkspaceCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == data.owner_email).first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Email is already registered")

    tenant_id, database_name = make_tenant_identity(data.workspace_name)
    
    try:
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
    except Exception:
        db.rollback()
        delete_tenant_database(database_name)
        raise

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
    user_id: int = Depends(get_current_user_id)
):
    workspace = (
        db.query(Master_workspace)
        .filter(Master_workspace.id == workspace_id)
        .first()
    )

    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")

    user_workspace_id = (
    db.query(User.workspace_id)
    .filter(User.id == user_id)
    .scalar()
    )

    if workspace.id != user_workspace_id:
        raise HTTPException(status_code=403, detail="Not allowed to update this workspace")

    update_data = data.model_dump(exclude_unset=True)

    if "owner_email" in update_data:
        existing_user = (
            db.query(User)
            .filter(
                User.email == update_data["owner_email"],
                User.id != user_id,
            )
            .first()
        )

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email is already registered",
            )
    
    for field, value in update_data.items():
        setattr(workspace, field, value)

    if "owner_email" in update_data:
        owner_user = (
            db.query(User)
            .filter(User.id == user_id)
            .first()
        )

        if owner_user:
            owner_user.email = workspace.owner_email

    if "owner_name" in update_data:
        owner_user = db.query(User).filter(User.id == user_id).first()

        if owner_user:
            owner_user.owner_name = workspace.owner_name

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
    user_id: int = Depends(get_current_user_id)
):
    workspace = (
        db.query(Master_workspace)
        .filter(Master_workspace.id == workspace_id)
        .first()
    )

    if workspace is None:
        return {"message": "Workspace not found"}

    user_workspace_id = (
    db.query(User.workspace_id)
    .filter(User.id == user_id)
    .scalar()
    )

    if workspace.id != user_workspace_id:
        raise HTTPException(
            status_code=403,
            detail="Not allowed to delete this workspace",
        )

    if workspace.database_name:
        delete_tenant_database(workspace.database_name)

    owner_user = db.query(User).filter(User.id == user_id).first()
    
    if owner_user:
        db.delete(owner_user)
        db.flush()

    db.delete(workspace)
    db.commit()

    return {"message": "Workspace deleted"}

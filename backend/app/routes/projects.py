from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import get_current_user_id
from app.database.connection import get_db, get_tenant_engine
from app.models.master_workspace import Master_workspace
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate


router = APIRouter(tags=["Projects"])

#-----------------Get all projects info---------------
@router.get("/my-workspace/projects")
def list_my_projects(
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

    if not workspace.database_name:
        raise HTTPException(status_code=404, detail="Workspace database not found")

    tenant_engine = get_tenant_engine(workspace.database_name)

    try:
        with tenant_engine.connect() as connection:
            rows = connection.execute(
                text(
                    "SELECT id, name, description, created_at "
                    "FROM public.projects ORDER BY id"
                )
            ).mappings().all()

            return [dict(row) for row in rows]
    finally:
        tenant_engine.dispose()


#-----------------new Project Create-------------------------
@router.post("/my-workspace/projects")
def create_project(
    data: ProjectCreate,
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

    if workspace is None or not workspace.database_name:
        raise HTTPException(status_code=404, detail="Workspace database not found")

    tenant_engine = get_tenant_engine(workspace.database_name)

    try:
        with tenant_engine.begin() as connection:
            result = connection.execute(
                text(
                    """
                    INSERT INTO public.projects (name, description)
                    VALUES (:name, :description)
                    RETURNING id, name, description, created_at
                    """
                ),
                {
                    "name": data.name,
                    "description": data.description,
                },
            ).mappings().one()

            return dict(result)
    finally:
        tenant_engine.dispose()

#--------------------Project Update----------------------
@router.patch("/my-workspace/projects/{project_id}")
def update_project(
    project_id: int,
    data: ProjectUpdate,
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

    if workspace is None or not workspace.database_name:
        raise HTTPException(status_code=404, detail="Workspace database not found")

    update_data = data.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No project fields provided")

    tenant_engine = get_tenant_engine(workspace.database_name)

    try:
        with tenant_engine.begin() as connection:
            result = connection.execute(
                text(
                    """
                    UPDATE public.projects
                    SET name = COALESCE(:name, name),
                        description = CASE
                            WHEN :description_provided
                            THEN :description
                            ELSE description
                        END
                    WHERE id = :project_id
                    RETURNING id, name, description, created_at
                    """
                ),
                {
                    "project_id": project_id,
                    "name": update_data.get("name"),
                    "description": update_data.get("description"),
                    "description_provided": "description" in update_data,
                },
            ).mappings().first()

            if result is None:
                raise HTTPException(status_code=404, detail="Project not found")

            return dict(result)
    finally:
        tenant_engine.dispose()

#-----------------Project Delete---------------------------
@router.delete("/my-workspace/projects/{project_id}")
def delete_project(
    project_id: int,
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

    if workspace is None or not workspace.database_name:
        raise HTTPException(status_code=404, detail="Workspace database not found")

    tenant_engine = get_tenant_engine(workspace.database_name)

    try:
        with tenant_engine.begin() as connection:
            result = connection.execute(
                text(
                    """
                    DELETE FROM public.projects
                    WHERE id = :project_id
                    RETURNING id
                    """
                ),
                {"project_id": project_id},
            ).first()

            if result is None:
                raise HTTPException(status_code=404, detail="Project not found")

        return {"message": "Project deleted"}
    finally:
        tenant_engine.dispose()
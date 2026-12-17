from pydantic import BaseModel, EmailStr

class WorkspaceCreate(BaseModel):
    workspace_name: str
    owner_name: str
    owner_email: EmailStr
    password: str
    company_name: str
    company_size: str | None = None
    industry: str | None = None

class WorkspaceUpdate(BaseModel):
    workspace_name: str | None = None
    owner_name: str | None = None
    owner_email: EmailStr | None = None
    company_name: str | None = None
    company_size: str | None = None
    industry: str | None = None
from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from app.database.connection import Base
import uuid


class Master_workspace(Base):
    __tablename__ = "workspaces"

    id = Column(Integer, primary_key=True, index=True)
    workspace_name = Column(String(100), nullable=False)
    owner_name = Column(String(100), nullable=False)
    owner_email = Column(String(255), nullable=False)
    company_name = Column(String(150), nullable=False)
    company_size = Column(String(50), nullable=True)
    industry = Column(String(100), nullable=True)
    database_url = Column(String, nullable=False)
    tenant_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)
    database_name = Column(String(63), unique=True, nullable=True)
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.engine import URL, make_url
import uuid

#-----------Connection Create-------------------
load_dotenv()
database_url = os.getenv("DATABASE_URL")

engine = create_engine(database_url)
SessionLocal = sessionmaker(bind=engine)

def get_connection():
    return engine.connect()

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


#------------------New workspace db create-------------
def create_tenant_database(database_name: str):
    with engine.connect().execution_options(
        isolation_level="AUTOCOMMIT"
    ) as connection:
        safe_name = connection.dialect.identifier_preparer.quote(database_name)
        connection.execute(text(f"CREATE DATABASE {safe_name}"))

#-----------Make Unieqe tenant ID and concat db name--------------
def make_tenant_identity(workspace_name: str):
    tenant_id = uuid.uuid4()

    prefix = "".join(
        character.lower() if character.isalnum() else "_"
        for character in workspace_name
    ).strip("_")

    database_name = f"{prefix[:40]}_{str(tenant_id)[:8]}"

    return tenant_id, database_name

#-------------Create Tables while New Workspace created inside the new workspace----------- 
def create_tenant_tables(database_name: str):
    tenant_url = make_url(database_url).set(database=database_name)
    tenant_engine = create_engine(tenant_url)

    try:
        with tenant_engine.begin() as connection:
            connection.execute(text("""
                CREATE TABLE IF NOT EXISTS public.projects (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    description TEXT,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """))
    finally:
        tenant_engine.dispose()

#------------Delete workspace Database---------------
def delete_tenant_database(database_name: str):
    with engine.connect().execution_options(
        isolation_level="AUTOCOMMIT"
    ) as connection:
        safe_name = connection.dialect.identifier_preparer.quote(database_name)
        connection.execute(text(f"DROP DATABASE IF EXISTS {safe_name} WITH (FORCE)"))

#------------Fetch User Database---------------
def get_tenant_engine(database_name: str):
    tenant_url = make_url(database_url).set(database=database_name)
    return create_engine(tenant_url)
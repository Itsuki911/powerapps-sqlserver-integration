from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.config import get_settings

class Base(DeclarativeBase):
    pass

s = get_settings()
url = URL.create('mssql+pyodbc', username=s.db_user, password=s.db_password.get_secret_value(), host=s.db_host, port=s.db_port, database=s.db_name, query={'driver': s.db_driver, 'Encrypt': s.db_encrypt, 'TrustServerCertificate': s.db_trust_server_certificate})
engine = create_engine(url, pool_pre_ping=True, pool_size=s.db_pool_size, max_overflow=s.db_max_overflow, pool_timeout=s.db_pool_timeout, hide_parameters=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

def get_db():
    with SessionLocal() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise

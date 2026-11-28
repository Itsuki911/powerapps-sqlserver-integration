from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')
    app_name: str = 'PowerApps GCP Lab'
    db_host: str = 'localhost'
    db_port: int = 1433
    db_name: str = 'PowerAppsDB'
    db_user: str = 'powerapps_user'
    db_password: SecretStr = SecretStr('')
    db_driver: str = 'ODBC Driver 18 for SQL Server'
    db_encrypt: str = 'yes'
    db_trust_server_certificate: str = 'yes'
    db_pool_size: int = 5
    db_max_overflow: int = 5
    db_pool_timeout: int = 30

@lru_cache
def get_settings():
    return Settings()

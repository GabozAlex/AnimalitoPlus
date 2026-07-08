from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    admin_email: str = ""
    admin_password: str = ""
    test_email: str = ""
    test_password: str = ""
    casa_nombre: str = ""
    casa_banco: str = ""
    casa_banco_codigo: str = ""
    casa_cedula: str = ""
    casa_telefono: str = ""
    smtp_host: str = ""
    smtp_port: int = 0
    smtp_user: str = ""
    smtp_password: str = ""
    reset_url_base: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()

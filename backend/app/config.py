from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440
    admin_email: str = "admin@animalitoplus.com"
    admin_password: str = ""
    test_email: str = "test@animalitoplus.com"
    test_password: str = ""
    casa_nombre: str = "Casa"
    casa_banco: str = "Banco Mercantil"
    casa_banco_codigo: str = "0105"
    casa_cedula: str = ""
    casa_telefono: str = ""
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = "animalitoplus@gmail.com"
    smtp_password: str = ""
    reset_url_base: str = "https://animalito-plus.vercel.app"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    gnmi_username: str = "admin"
    gnmi_password: str = "admin"
    gnmi_port: int = 6030
    gnmi_timeout: int = 30

    model_config = {"env_file": ".env"}


settings = Settings()

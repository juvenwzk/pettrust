"""全局配置：从环境变量 / .env 读取，测试可通过环境变量覆盖。"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # ---- 服务 ----
    app_name: str = "pettrust-server"
    host: str = "0.0.0.0"
    port: int = 3000
    cors_origins: str = "*"
    # 生产演示：若 client/dist 已构建，则由后端直接托管
    client_dist: str = "../client/dist"

    # ---- MySQL ----
    mysql_host: str = "127.0.0.1"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = ""
    mysql_database: str = "pettrust"
    mysql_charset: str = "utf8mb4"

    # ---- 认证 ----
    jwt_secret: str = "pettrust-dev-secret-do-not-use-in-prod"
    jwt_algorithm: str = "HS256"
    jwt_expires_days: int = 7

    @property
    def mysql_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"
            f"?charset={self.mysql_charset}"
        )

    @property
    def mysql_url_without_db(self) -> str:
        """建库时使用（不指定 database）。"""
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/?charset={self.mysql_charset}"
        )

    @property
    def cors_origin_list(self) -> list[str]:
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

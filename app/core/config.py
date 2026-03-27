"""Application settings."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed environment configuration for all application services."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = Field(default="dev", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    db_host: str = Field(default="postgres", alias="DB_HOST")
    db_port: int = Field(default=5432, alias="DB_PORT")
    db_name: str = Field(default="mim_sale_bot", alias="DB_NAME")
    db_user: str = Field(default="mim_user", alias="DB_USER")
    db_password: str = Field(default="mim_pass", alias="DB_PASSWORD")

    redis_host: str = Field(default="redis", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_db: int = Field(default=0, alias="REDIS_DB")

    mim_catalog_url: str = Field(
        default="https://mimtest.svrauto.ru/api/v1/catalog/unload?format=xml&types=1&gzip=true",
        alias="MIM_CATALOG_URL",
    )
    mim_api_base_url: str = Field(default="https://mimtest.svrauto.ru", alias="MIM_API_BASE_URL")
    mim_api_login: str = Field(default="login", alias="MIM_API_LOGIN")
    mim_api_password: str = Field(default="password", alias="MIM_API_PASSWORD")

    mim_order_payment_type_id: int = Field(default=1, alias="MIM_ORDER_PAYMENT_TYPE_ID")
    mim_order_payment_term_id: int = Field(default=1, alias="MIM_ORDER_PAYMENT_TERM_ID")
    mim_order_shipment_type_id: int = Field(default=2, alias="MIM_ORDER_SHIPMENT_TYPE_ID")
    mim_order_territory_id: int = Field(default=1, alias="MIM_ORDER_TERRITORY_ID")
    mim_order_stock_type: str = Field(default="stock", alias="MIM_ORDER_STOCK_TYPE")

    telegram_bot_token: str = Field(default="fake-token", alias="TELEGRAM_BOT_TOKEN")
    telegram_admin_chat_id: int = Field(default=1, alias="TELEGRAM_ADMIN_CHAT_ID")
    telegram_proxy_url: str | None = Field(default=None, alias="TELEGRAM_PROXY_URL")

    sync_every_hours: int = Field(default=3, alias="SYNC_EVERY_HOURS")
    min_total_rest: int = Field(default=4, alias="MIN_TOTAL_REST")
    old_mark_substring: str = Field(default="3-х лет", alias="OLD_MARK_SUBSTRING")
    price_field: str = Field(default="NPRICE_PREPAYMENT", alias="PRICE_FIELD")

    @property
    def db_dsn(self) -> str:
        """Build async PostgreSQL DSN."""
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @property
    def redis_dsn(self) -> str:
        """Build Redis DSN."""
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"


settings = Settings()

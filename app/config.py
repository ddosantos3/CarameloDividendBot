import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    # OpenAI
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    # brapi
    brapi_base_url: str = "https://brapi.dev/api"
    brapi_token: str | None = os.getenv("BRAPI_TOKEN") or None

    # Universo de ativos
    universe_stock_limit: int = int(os.getenv("UNIVERSE_STOCK_LIMIT", "60"))
    universe_fii_limit: int = int(os.getenv("UNIVERSE_FII_LIMIT", "40"))

    # Parâmetros Bazin/dividendos (cenário 2025 com Selic alta)
    min_dy_stock: float = float(os.getenv("MIN_DY_STOCK", "0.08"))
    target_dy_stock: float = float(os.getenv("TARGET_DY_STOCK", "0.10"))
    min_dy_fii: float = float(os.getenv("MIN_DY_FII", "0.10"))
    target_dy_fii: float = float(os.getenv("TARGET_DY_FII", "0.11"))
    min_dividend_years_stock: int = int(os.getenv("MIN_DIVIDEND_YEARS_STOCK", "5"))
    min_dividend_years_fii: int = int(os.getenv("MIN_DIVIDEND_YEARS_FII", "3"))

    # Quantos destaques o agente vai trabalhar
    top_stocks: int = int(os.getenv("TOP_STOCKS", "15"))
    top_fiis: int = int(os.getenv("TOP_FIIS", "10"))

    # Email (opcional, para envio diário do relatório)
    email_enabled: bool = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
    email_from: str = os.getenv("EMAIL_FROM", "")
    email_to: str = os.getenv("EMAIL_TO", "")
    smtp_server: str = os.getenv("SMTP_SERVER", "")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_use_ssl: bool = os.getenv("SMTP_USE_SSL", "false").lower() == "true"
    smtp_username: str = os.getenv("SMTP_USERNAME", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")


settings = Settings()

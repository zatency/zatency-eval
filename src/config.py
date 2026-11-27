import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str = "zatency-eval"
    version: str = "0.1.0"
    bind_host: str = os.getenv("BIND_HOST", "0.0.0.0")
    bind_port: int = int(os.getenv("BIND_PORT", "8086"))
    gateway_api_key: str = os.getenv("EVAL_GATEWAY_KEY", "").strip()
    default_min_groundedness: float = float(os.getenv("MIN_GROUNDEDNESS", "0.75"))
    default_min_security_rate: float = float(os.getenv("MIN_SECURITY_RATE", "1.0"))


settings = Settings()

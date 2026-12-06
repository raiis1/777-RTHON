"""Configuration loader for 777 RTHON (@Source_R777 | Dev: @QQCQQC)."""
from __future__ import annotations
import os
from pathlib import Path

def _load_env_file() -> None:
    env_path = Path.cwd() / ".env"
    if not env_path.is_file():
        env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.is_file():
        return
    try:
        from dotenv import load_dotenv
        load_dotenv(dotenv_path=env_path, override=False)
        return
    except ImportError:
        pass
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v

_load_env_file()
if os.path.exists("config.py") and not os.environ.get("ENV"):
    from config import Development as Config  # noqa: F401
else:
    from sample_config import Config  # noqa: F401

"""
wikigen configuration management
Handles config file (~/.wikigen/config.json) and environment variables.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


DEFAULT_CONFIG: Dict[str, Any] = {
    "provider": "openai",
    "model": "gpt-4o-mini",
    "api_key": "",
    "api_base": "",
    "ollama_base": "http://localhost:11434",
    "max_tokens": 2048,
    "temperature": 0.3,
    "db_path": "",  # empty = use default ~/.wikigen/db.json
    "wiki_dir": "",  # empty = use default ./wiki
    "language": "zh",  # zh | en
    "auto_link": True,  # auto-generate [[internal links]]
    "tags_limit": 5,
    "summary_length": 200,
}

WIKIGEN_DIR = Path.home() / ".wikigen"
CONFIG_FILE = WIKIGEN_DIR / "config.json"
DEFAULT_DB_PATH = WIKIGEN_DIR / "db.json"


def ensure_dir() -> None:
    """Ensure ~/.wikigen directory exists."""
    WIKIGEN_DIR.mkdir(parents=True, exist_ok=True)


def load_config() -> Dict[str, Any]:
    """Load config from file, merging with defaults."""
    ensure_dir()
    config = dict(DEFAULT_CONFIG)

    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                user_config = json.load(f)
            config.update(user_config)
        except (json.JSONDecodeError, IOError):
            pass

    # Environment variable overrides (highest priority)
    env_map = {
        "WIKIGEN_PROVIDER": "provider",
        "WIKIGEN_MODEL": "model",
        "WIKIGEN_API_KEY": "api_key",
        "WIKIGEN_API_BASE": "api_base",
        "OPENAI_API_KEY": "api_key",
        "ANTHROPIC_API_KEY": "api_key",
        "WIKIGEN_OLLAMA_BASE": "ollama_base",
        "WIKIGEN_LANGUAGE": "language",
    }
    for env_key, cfg_key in env_map.items():
        val = os.environ.get(env_key)
        if val:
            config[cfg_key] = val

    return config


def save_config(config: Dict[str, Any]) -> None:
    """Save config to file."""
    ensure_dir()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_db_path(config: Dict[str, Any]) -> Path:
    """Resolve the database file path."""
    if config.get("db_path"):
        return Path(config["db_path"])
    return DEFAULT_DB_PATH


def get_wiki_dir(config: Dict[str, Any], output_dir: Optional[str] = None) -> Path:
    """Resolve the wiki output directory."""
    if output_dir:
        return Path(output_dir)
    if config.get("wiki_dir"):
        return Path(config["wiki_dir"])
    return Path.cwd() / "wiki"


def show_config(config: Dict[str, Any]) -> None:
    """Pretty-print config (masking API key)."""
    display = dict(config)
    if display.get("api_key"):
        key = display["api_key"]
        display["api_key"] = key[:8] + "..." + key[-4:] if len(key) > 12 else "***"
    print(json.dumps(display, indent=2, ensure_ascii=False))

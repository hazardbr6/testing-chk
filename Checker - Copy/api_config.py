import json
from pathlib import Path
from typing import Dict

ROOT_DIR = Path(__file__).resolve().parent
CONFIG_DIR = ROOT_DIR / "config"
API_LINKS_FILE = CONFIG_DIR / "bot2_api_links.txt"
API_RESPONSE_CONFIG_FILE = CONFIG_DIR / "api_response_config.json"

DEFAULT_API_CONFIG: Dict[str, str] = {
    "BASE_URL": "https://dilaboards.com",
    "CHECKOUT_URL": "https://dilaboards.com/en/moj-racun/add-payment-method/",
    "STRIPE_URL": "https://api.stripe.com/v1/payment_methods",
    "SETUP_INTENT_URL": "https://dilaboards.com/en/",
    "USER_AGENT": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "GROUP_CHAT_ID": "-5156241697",
}

DEFAULT_API_RESPONSE_CONFIG: Dict[str, object] = {
    "message_paths": ["message", "error.message", "detail"],
    "status": {
        "success_path": "success",
        "success_value": True,
        "approved_keywords": ["approved", "authorized", "success"],
    },
}


def load_api_config() -> Dict[str, str]:
    config = dict(DEFAULT_API_CONFIG)
    if not API_LINKS_FILE.exists():
        return config
    try:
        for line in API_LINKS_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or "=" not in line:
                continue
            key, value = line.split("=", 1)
            config[key.strip().upper()] = value.strip()
    except Exception:
        pass
    return config


def save_api_config(config: Dict[str, str]) -> None:
    try:
        content = "\n".join(f"{k}={config[k]}" for k in sorted(config)) + "\n"
        API_LINKS_FILE.write_text(content, encoding="utf-8")
    except Exception:
        pass


def load_api_response_config() -> Dict[str, object]:
    config = dict(DEFAULT_API_RESPONSE_CONFIG)
    if not API_RESPONSE_CONFIG_FILE.exists():
        return config
    try:
        with API_RESPONSE_CONFIG_FILE.open("r", encoding="utf-8") as handle:
            loaded = json.load(handle)
        if isinstance(loaded, dict):
            if isinstance(loaded.get("message_paths"), list):
                config["message_paths"] = loaded["message_paths"]
            if isinstance(loaded.get("status"), dict):
                config["status"] = loaded["status"]
    except Exception:
        pass
    return config


def save_api_response_config(config: Dict[str, object]) -> None:
    try:
        api_response = json.dumps(config, indent=2)
        API_RESPONSE_CONFIG_FILE.write_text(api_response + "\n", encoding="utf-8")
    except Exception:
        pass

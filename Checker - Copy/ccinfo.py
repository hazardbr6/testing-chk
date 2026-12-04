import json
import re
from pathlib import Path
from typing import Any, Dict, Optional
import requests

DATA_DIR = Path(__file__).resolve().parent
BINS_FILE = DATA_DIR / "bins.txt"
BIN_CACHE_FILE = DATA_DIR / "bin_cache.json"


def load_bin_cache() -> Dict[str, Dict[str, Any]]:
    """Loads cached BIN lookup results from bin_cache.json."""
    if not BIN_CACHE_FILE.exists():
        return {}
    try:
        return json.loads(BIN_CACHE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_bin_cache(cache: Dict[str, Dict[str, Any]]) -> None:
    """Saves BIN lookup cache to bin_cache.json."""
    try:
        BIN_CACHE_FILE.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    except Exception:
        pass


def load_non_vbv_bins() -> set[str]:
    """Loads known bins from bins.txt."""
    if not BINS_FILE.exists():
        return set()
    try:
        return {line.strip()[:6] for line in BINS_FILE.read_text(encoding="utf-8").splitlines() if line.strip()}
    except Exception:
        return set()


def extract_country_info(country_data) -> tuple[str, str]:
    """Safely extracts country name and emoji flag whether the API returns a string or a dictionary."""
    country_name = "UNKNOWN"
    country_code = ""

    if isinstance(country_data, dict):
        country_name = str(country_data.get("Name") or country_data.get("name") or "UNKNOWN").strip()
        country_code = str(country_data.get("A2") or country_data.get("alpha2") or "").strip()
    elif isinstance(country_data, str) and country_data.strip():
        country_name = country_data.strip()

    flag = country_code_to_emoji(country_code) if country_code else ""
    return country_name.upper(), flag

def country_code_to_emoji(country_code: str) -> str:
    if len(country_code) != 2:
        return ""
    base = ord("🇦") - ord("A")
    return chr(ord(country_code[0].upper()) + base) + chr(ord(country_code[1].upper()) + base)


def infer_card_provider(card_or_bin: str) -> Dict[str, str]:
    digits = re.sub(r"\D", "", card_or_bin or "")
    if digits.startswith("4"):
        return {"scheme": "VISA", "type": "CREDIT", "brand": "VISA", "level": "CLASSIC"}
    if digits.startswith("5") or digits.startswith("2"):
        return {"scheme": "MASTERCARD", "type": "CREDIT", "brand": "MASTERCARD", "level": "STANDARD"}
    if digits.startswith("34") or digits.startswith("37"):
        return {"scheme": "AMEX", "type": "CREDIT", "brand": "AMEX", "level": "GOLD"}
    if digits.startswith("6"):
        return {"scheme": "DISCOVER", "type": "CREDIT", "brand": "DISCOVER", "level": "STANDARD"}
    return {"scheme": "UNKNOWN", "type": "CREDIT", "brand": "UNKNOWN", "level": "CLASSIC"}


def extract_bank_info(bank_data) -> str:
    """Safely extracts bank name whether the API returns a string or a dictionary."""
    if isinstance(bank_data, dict):
        return str(bank_data.get("Name") or bank_data.get("name") or bank_data.get("bank") or "UNKNOWN").strip().upper()
    elif isinstance(bank_data, str) and bank_data.strip():
        return bank_data.strip().upper()
    return "UNKNOWN"


def lookup_bin_info(bin_number: str) -> Dict[str, str]:
    if not bin_number:
        return {
            "bin": "",
            "bank": "UNKNOWN",
            "country": "UNKNOWN",
            "country_flag": "",
            "scheme": "UNKNOWN",
            "type": "CREDIT",
            "brand": "UNKNOWN",
            "level": "CLASSIC",
            "vbv": "No Info",
        }

    bin_number = str(bin_number)[:6]
    
    # Check local cache first, ignore if bank was cached as UNKNOWN
    cache = load_bin_cache()
    if bin_number in cache and cache[bin_number].get("bank", "UNKNOWN") != "UNKNOWN":
        cached_info = cache[bin_number]
        non_vbv_set = load_non_vbv_bins()
        cached_info["vbv"] = "Non(Auto) Vbv ✅" if bin_number in non_vbv_set else "No Info"
        return cached_info

    provider = infer_card_provider(bin_number)
    non_vbv_set = load_non_vbv_bins()
    vbv_status = "Non(Auto) Vbv ✅" if bin_number in non_vbv_set else "No Info"

    result = {
        "bin": bin_number,
        "bank": "UNKNOWN",
        "country": "UNKNOWN",
        "country_flag": "",
        "scheme": provider["scheme"],
        "type": provider["type"],
        "brand": provider["brand"],
        "level": provider["level"],
        "vbv": vbv_status,
    }

    # Primary Lookup: Use reliable unthrottled static JSON BIN database (No API key needed)
    try:
        prefix = bin_number[:3]
        suffix = bin_number[3:]
        res = requests.get(f"https://fakecreditcard.co/data/bin/{prefix}.json", headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
        if res.status_code == 200:
            data = res.json()
            s = data.get("s", [])
            r_dict = data.get("r", {})
            indices = r_dict.get(suffix) or r_dict.get(suffix.lstrip("0"))
            
            if indices and s:
                fields = ["brand", "type", "level", "issuer", "iso2", "country", "phone", "url", "bankPage", "countryPage"]
                mapped = {}
                for i, f_name in enumerate(fields):
                    if i < len(indices):
                        s_idx = indices[i]
                        mapped[f_name] = s[s_idx] if s_idx < len(s) else ""
                    else:
                        mapped[f_name] = ""
                
                bank_name = str(mapped.get("issuer") or "UNKNOWN").strip().upper()
                c_name = str(mapped.get("country") or "UNKNOWN").strip().upper()
                c_code = str(mapped.get("iso2") or "").strip()
                c_flag = country_code_to_emoji(c_code) if c_code else ""
                brand = str(mapped.get("brand") or provider["scheme"]).strip().upper()
                card_type = str(mapped.get("type") or provider["type"]).strip().upper()
                level = str(mapped.get("level") or provider["level"]).strip().upper()

                result.update({
                    "bin": bin_number,
                    "bank": bank_name,
                    "country": c_name,
                    "country_flag": c_flag,
                    "scheme": brand,
                    "type": card_type,
                    "brand": brand,
                    "level": level,
                    "vbv": vbv_status,
                })
                
                if bank_name != "UNKNOWN":
                    cache[bin_number] = result
                    save_bin_cache(cache)
                    return result
    except Exception:
        pass

    # Fallback to binlist.net API
    try:
        response = requests.get(
            f"https://lookup.binlist.net/{bin_number}",
            headers={"Accept": "application/json", "Accept-Version": "3", "User-Agent": "Mozilla/5.0"},
            timeout=5
        )
        if response.status_code == 200:
            payload = response.json()
            bank_data = payload.get("bank", {}) if isinstance(payload.get("bank"), dict) else {}
            bank = str(bank_data.get("name") or "UNKNOWN").strip().upper()
            c_name, c_flag = extract_country_info(payload.get("country"))
            
            result.update({
                "bin": bin_number,
                "bank": bank,
                "country": c_name,
                "country_flag": c_flag,
                "scheme": str(payload.get("scheme") or provider["scheme"]).upper(),
                "type": str(payload.get("type") or provider["type"]).upper(),
                "brand": str(payload.get("brand") or provider["brand"]).upper(),
                "vbv": vbv_status,
            })
            if bank != "UNKNOWN":
                cache[bin_number] = result
                save_bin_cache(cache)
            return result
    except Exception:
        pass

    cache[bin_number] = result
    save_bin_cache(cache)
    return result


def parse_success_state(result_detail: str) -> bool:
    text = (result_detail or "").strip()
    if not text:
        return False
    try:
        payload = json.loads(text)
        if isinstance(payload, dict):
            if isinstance(payload.get("success"), bool):
                return payload.get("success") is True
            if isinstance(payload.get("data"), dict):
                nested = payload.get("data")
                if isinstance(nested.get("success"), bool):
                    return nested.get("success") is True
                if isinstance(nested.get("status"), str):
                    return nested.get("status", "").lower() in {"approved", "success", "succeeded", "requires_action"}
    except Exception:
        pass

    lowered = text.lower()
    if "approved" in lowered or "success" in lowered or "authorized" in lowered:
        return True
    if "declined" in lowered or "failed" in lowered or "error" in lowered:
        return False
    return False


def build_card_result_info(card: str, result_detail: str) -> Dict[str, Any]:
    parsed = re.findall(r"\d+", card)
    bin_value = parsed[0][:6] if parsed else ""
    bin_info = lookup_bin_info(bin_value)
    
    success = parse_success_state(result_detail)
    state_text = "Live" if success else "Dead"
    
    issuer_value = str(bin_info.get("bank") or "UNKNOWN").strip().upper()
    country_value = str(bin_info.get("country") or "N/A").strip()
    if not country_value or country_value.upper() == "UNKNOWN":
        country_value = "N/A"
    country_display = f"{bin_info.get('country_flag', '')} {country_value}".strip()
    if not country_display.strip():
        country_display = "N/A"
        
    scheme = str(bin_info.get("scheme") or "VISA").strip()
    brand = str(bin_info.get("brand") or "").strip()
    card_type_text = str(bin_info.get("type") or "CREDIT").strip()
    level_text = str(bin_info.get("level") or "CLASSIC").strip()
    vbv_status = str(bin_info.get("vbv") or "No Info").strip()

    info_parts = [p for p in [scheme, card_type_text, level_text] if p]
    info_str = " | ".join(info_parts) if info_parts else "VISA | CREDIT | CLASSIC"

    return {
        "card": card,
        "state": state_text,
        "gate": "Stripe Auth",
        "bin": bin_info.get("bin") or bin_value,
        "issuer": issuer_value,
        "bank": issuer_value,
        "scheme": scheme,
        "type": card_type_text,
        "brand": brand or scheme,
        "level": level_text,
        "vbv": vbv_status,
        "country": country_display,
        "flag": bin_info.get("country_flag", ""),
        "info": info_str,
        "success": success,
    }
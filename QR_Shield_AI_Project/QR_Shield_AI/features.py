"""URL feature extraction. This module never visits or opens the supplied URL."""
import re
from urllib.parse import urlparse

FEATURE_NAMES = [
    "url_length", "hostname_length", "dot_count", "hyphen_count",
    "at_symbol", "https", "ip_address", "has_port", "path_length",
    "query_length", "suspicious_word_count", "subdomain_count",
    "percent_encoded_count", "double_slash_in_path"
]
SUSPICIOUS_WORDS = [
    "login", "verify", "account", "secure", "update", "password",
    "bank", "wallet", "payment", "signin", "confirm", "bonus",
    "gift", "free", "urgent", "recover"
]

def extract_features(url: str) -> dict:
    raw = (url or "").strip()
    candidate = raw if "://" in raw else "http://" + raw
    parsed = urlparse(candidate)
    host = parsed.hostname or ""
    path = parsed.path or ""
    query = parsed.query or ""
    try:
        ip_address = int(bool(re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", host)))
    except Exception:
        ip_address = 0
    try:
        has_port = int(parsed.port is not None)
    except ValueError:
        has_port = 1
    lower = raw.lower()
    return {
        "url_length": len(raw),
        "hostname_length": len(host),
        "dot_count": raw.count("."),
        "hyphen_count": raw.count("-"),
        "at_symbol": int("@" in raw),
        "https": int(parsed.scheme.lower() == "https"),
        "ip_address": ip_address,
        "has_port": has_port,
        "path_length": len(path),
        "query_length": len(query),
        "suspicious_word_count": sum(lower.count(w) for w in SUSPICIOUS_WORDS),
        "subdomain_count": max(0, len(host.split(".")) - 2),
        "percent_encoded_count": lower.count("%"),
        "double_slash_in_path": int("//" in path)
    }

def explain_url(url: str, features: dict) -> list[str]:
    """Human-readable indicators; indicators are not proof of phishing."""
    reasons = []
    if features["https"] == 0:
        reasons.append("The URL does not use HTTPS.")
    if features["ip_address"]:
        reasons.append("The hostname appears to be an IP address rather than a domain name.")
    if features["at_symbol"]:
        reasons.append("The URL contains an '@' symbol, which can obscure the destination.")
    if features["url_length"] > 90:
        reasons.append("The URL is unusually long.")
    if features["subdomain_count"] >= 3:
        reasons.append("The URL contains several subdomain levels.")
    if features["suspicious_word_count"] > 0:
        reasons.append("The URL contains words often seen in credential or payment lures.")
    if features["hyphen_count"] >= 3:
        reasons.append("The URL contains multiple hyphens.")
    if not reasons:
        reasons.append("No high-risk lexical indicators were detected; this does not guarantee safety.")
    return reasons

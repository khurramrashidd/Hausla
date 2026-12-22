"""Settings. Every value can come from an environment variable or from Streamlit secrets
(.streamlit/secrets.toml locally, App settings > Secrets on Streamlit Community Cloud).
With no keys at all Hausla still works: content and calculators run on the server, the AI
starts with a free no-key service, and saved things stay in the browser session."""

from __future__ import annotations

import json
import os


def get_secret(name: str, default: str = "") -> str:
    value = os.environ.get(name, "").strip()
    if value:
        return value
    try:
        import streamlit as st

        value = str(st.secrets.get(name, "")).strip()
    except Exception:  # noqa: BLE001 - no secrets file, or not running under Streamlit
        value = ""
    return value or default


def _int(name: str, default: int) -> int:
    try:
        return int(get_secret(name, str(default)))
    except ValueError:
        return default


def _flag(name: str) -> bool:
    return get_secret(name, "").lower() in ("1", "true", "yes")


def ai_offline() -> bool:
    """HAUSLA_AI_OFFLINE=1 skips every AI service (the built-in answers are used). The tests set it."""
    return _flag("HAUSLA_AI_OFFLINE")


def net_offline() -> bool:
    return _flag("HAUSLA_NET_OFFLINE")


# ------------------------------------------------------------------ AI keys (all optional, free tiers)
def pollinations_key() -> str:
    return get_secret("POLLINATIONS_API_KEY")


def cloudflare() -> tuple[str, str]:
    return get_secret("CLOUDFLARE_ACCOUNT_ID"), get_secret("CLOUDFLARE_API_TOKEN")


def groq_key() -> str:
    return get_secret("GROQ_API_KEY")


def gemini_key() -> str:
    return get_secret("GEMINI_API_KEY")


def openrouter_key() -> str:
    return get_secret("OPENROUTER_API_KEY")


GEMINI_MODEL = lambda: get_secret("GEMINI_MODEL", "gemini-3.6-flash")  # noqa: E731
GROQ_MODEL = lambda: get_secret("GROQ_MODEL", "openai/gpt-oss-20b")  # noqa: E731
CF_TEXT_MODEL = lambda: get_secret("CLOUDFLARE_TEXT_MODEL", "@cf/meta/llama-3.1-8b-instruct-fp8")  # noqa: E731
POLLINATIONS_MODEL = lambda: get_secret("POLLINATIONS_TEXT_MODEL", "openai")  # noqa: E731
OPENROUTER_MODEL = lambda: get_secret("OPENROUTER_MODEL", "openrouter/free")  # noqa: E731

POLLINATIONS_GAP_KEYLESS = 15.5
POLLINATIONS_GAP_KEY = 1.0
POLLINATIONS_MAX_WAIT = _int("HAUSLA_POLLINATIONS_MAX_WAIT", 40)

# ------------------------------------------------------------------ limits per visitor
AI_PER_HOUR = _int("HAUSLA_AI_PER_HOUR", 20)  # guests
AI_PER_HOUR_SIGNED_IN = _int("HAUSLA_AI_PER_HOUR_SIGNED_IN", 60)
POSTS_PER_HOUR = _int("HAUSLA_POSTS_PER_HOUR", 20)  # stories, listings, reviews, messages
CLOUD_TEXT_PER_DAY = _int("HAUSLA_CLOUD_TEXT_PER_DAY", 600)
FIRESTORE_APP = get_secret("HAUSLA_FIRESTORE_APP", "hausla")  # folder inside apps/ in the shared ibtidaasdg project


def admin_emails() -> set[str]:
    raw = get_secret("HAUSLA_ADMIN_EMAILS", "khurramrashid0786@gmail.com")
    return {e.strip().lower() for e in raw.split(",") if e.strip()}


def firebase_credentials() -> dict | None:
    """Service-account JSON for Firestore: the [firebase] table in secrets, or FIREBASE_SERVICE_ACCOUNT (JSON text,
    or base64 of it). None means: keep everything in this server's memory (lost on restart)."""
    raw = os.environ.get("FIREBASE_SERVICE_ACCOUNT", "").strip()
    if raw:
        try:
            if not raw.startswith("{"):
                import base64

                raw = base64.b64decode(raw).decode()
            return json.loads(raw)
        except ValueError:
            return None
    try:
        import streamlit as st

        if "firebase" in st.secrets:
            return dict(st.secrets["firebase"])
        raw = str(st.secrets.get("FIREBASE_SERVICE_ACCOUNT", "")).strip()
        if raw:
            return json.loads(raw)
    except Exception:  # noqa: BLE001
        return None
    return None


def auth_configured() -> bool:
    """True when [auth] with a Google client is in the secrets, so st.login works."""
    try:
        import streamlit as st

        auth = st.secrets.get("auth", {})
        return bool(auth.get("redirect_uri") and auth.get("cookie_secret")
                    and (auth.get("client_id") or auth.get("google", {}).get("client_id")))
    except Exception:  # noqa: BLE001
        return False

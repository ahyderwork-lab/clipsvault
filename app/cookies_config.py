"""Runtime cookie & proxy configuration loader for local files and cloud env vars (Railway)."""

from __future__ import annotations

import base64
import hashlib
import os
import tempfile
import threading
from pathlib import Path
from urllib.parse import unquote

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOCAL_COOKIES_FILE = PROJECT_ROOT / "cookies.txt"
RUNTIME_COOKIES_DIR = Path(tempfile.gettempdir()) / "clipsvault_cookies"

_LOCK = threading.Lock()
_CACHE: dict[str, tuple[str, Path]] = {}


def _write_temp_cookie_file(slot: str, content: str) -> Path:
    """Persist cookie text to a stable temp file (rewritten only if changed)."""
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]
    with _LOCK:
        cached = _CACHE.get(slot)
        if cached and cached[0] == digest and cached[1].exists():
            return cached[1]

        RUNTIME_COOKIES_DIR.mkdir(parents=True, exist_ok=True)
        path = RUNTIME_COOKIES_DIR / f"{slot}_{digest}.txt"
        path.write_text(content, encoding="utf-8")
        try:
            os.chmod(path, 0o600)
        except Exception:
            pass
        _CACHE[slot] = (digest, path)
        return path


def _decode_b64_env(var_name: str) -> str:
    raw = (os.environ.get(var_name) or "").strip()
    if not raw:
        return ""
    try:
        return base64.b64decode(raw).decode("utf-8", errors="replace").strip()
    except Exception:
        return ""


def _build_instagram_session_cookie_file(sessionid: str) -> str:
    """Create a valid Netscape cookies.txt from a single Instagram sessionid value."""
    sid = sessionid.strip().strip('"').strip("'")
    # Extract numeric ds_user_id prefix (sessionid is typically '<user_id>%3A<token>...' or '<user_id>:<token>...')
    decoded = unquote(sid)
    ds_user_id = decoded.split(":", 1)[0] if ":" in decoded else ""

    lines = [
        "# Netscape HTTP Cookie File",
        f".instagram.com\tTRUE\t/\tTRUE\t2147483647\tsessionid\t{sid}",
    ]
    if ds_user_id.isdigit():
        lines.append(f".instagram.com\tTRUE\t/\tTRUE\t2147483647\tds_user_id\t{ds_user_id}")
    return "\n".join(lines) + "\n"


def get_cookie_file(platform_id: str | None = None) -> str | None:
    """Resolve the best available Netscape cookies.txt path for a given platform."""
    pid = (platform_id or "").lower()

    # 1. Platform-specific environment variables
    if pid == "instagram":
        ig_txt = _decode_b64_env("INSTAGRAM_COOKIES_B64") or (os.environ.get("INSTAGRAM_COOKIES_TXT") or "").strip()
        if ig_txt:
            return str(_write_temp_cookie_file("instagram", ig_txt))
        ig_sid = (os.environ.get("INSTAGRAM_SESSIONID") or "").strip()
        if ig_sid:
            return str(_write_temp_cookie_file("instagram_sid", _build_instagram_session_cookie_file(ig_sid)))

    if pid == "youtube":
        yt_txt = _decode_b64_env("YOUTUBE_COOKIES_B64") or (os.environ.get("YOUTUBE_COOKIES_TXT") or "").strip()
        if yt_txt:
            return str(_write_temp_cookie_file("youtube", yt_txt))

    if pid == "facebook":
        fb_txt = _decode_b64_env("FACEBOOK_COOKIES_B64") or (os.environ.get("FACEBOOK_COOKIES_TXT") or "").strip()
        if fb_txt:
            return str(_write_temp_cookie_file("facebook", fb_txt))

    # 2. Universal environment variables (for all platforms)
    all_txt = _decode_b64_env("COOKIES_B64") or (os.environ.get("COOKIES_TXT") or "").strip()
    if all_txt:
        return str(_write_temp_cookie_file("all", all_txt))

    # 3. Local cookies.txt file in project root
    if LOCAL_COOKIES_FILE.exists() and LOCAL_COOKIES_FILE.is_file():
        return str(LOCAL_COOKIES_FILE)

    return None


def get_proxy_url(platform_id: str | None = None) -> str | None:
    """Resolve optional HTTP/SOCKS5 proxy URL from environment variables.

    By default, global PROXY_URL is routed only for Instagram & YouTube (which enforce
    cloud datacenter IP blocks) so TikTok/X don't burn paid residential proxy bandwidth.
    Set PROXY_ALL_PLATFORMS=true to route all platforms through PROXY_URL.
    """
    pid = (platform_id or "").lower()
    if pid == "instagram":
        p = (os.environ.get("INSTAGRAM_PROXY_URL") or "").strip()
        if p:
            return p
    if pid == "youtube":
        p = (os.environ.get("YOUTUBE_PROXY_URL") or "").strip()
        if p:
            return p

    global_proxy = (os.environ.get("PROXY_URL") or "").strip()
    if not global_proxy:
        return None

    route_all = (os.environ.get("PROXY_ALL_PLATFORMS") or "").strip().lower() in {"1", "true", "yes"}
    if route_all or pid in {"", "instagram", "youtube"}:
        return global_proxy
    return None


def get_runtime_capabilities() -> dict[str, bool]:
    """Return non-sensitive diagnostic booleans for /api/health."""
    try:
        import curl_cffi  # noqa: F401
        has_curl_cffi = True
    except Exception:
        has_curl_cffi = False

    import shutil
    return {
        "curl_cffi": has_curl_cffi,
        "js_runtime": bool(shutil.which("deno") or shutil.which("node") or shutil.which("bun")),
        "instagram_auth": bool(get_cookie_file("instagram")),
        "youtube_auth": bool(get_cookie_file("youtube")),
        "facebook_auth": bool(get_cookie_file("facebook")),
        "proxy_configured": bool(get_proxy_url()),
    }

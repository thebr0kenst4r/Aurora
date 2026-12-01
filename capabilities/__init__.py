"""
capabilities/__init__.py
Shared cross-mode capabilities available to ALL modes using PEP 562 lazy loading
and dynamic submodule discovery.

Why this design is used:
  1. Importing `capabilities.r2_storage` inside `database.py` will NOT eagerly load
     other capability modules, preventing circular import errors on startup.
  2. Any class, function, or constant requested from `capabilities` (such as
     `MusicConduit`, `WebResearchSuite`, `AuroraSelfUpgradeEngine`, or
     `FormRelayManager`) is automatically located across `capabilities/*.py`,
     cached in module globals, and returned cleanly.
"""

import os
import importlib
from typing import Any, Dict

SEARCH_TRIGGERS = [
    "search", "google", "lookup", "look up", "latest", "patch notes",
    "current event", "news", "update", "find online", "check online",
]

# Fast explicit lookup map for core cross-mode capabilities
_EXPLICIT_MODULE_MAP: Dict[str, str] = {
    # Music & Multi-Site Media Conduit
    "SONG_EXPLICIT_TRIGGERS": "capabilities.music_conduit",
    "AUDIO_OWNERSHIP_NOTICE": "capabilities.music_conduit",
    "MusicConduit": "capabilities.music_conduit",
    "is_song_request": "capabilities.music_conduit",
    "extract_song_queries": "capabilities.music_conduit",
    "search_songs_hybrid": "capabilities.music_conduit",
    "convert_track_to_media_bytes": "capabilities.music_conduit",
    "convert_track_to_mp3_bytes": "capabilities.music_conduit",
    "convert_audio_url_to_mp3_bytes": "capabilities.music_conduit",
    "convert_m4a_url_to_mp3_bytes": "capabilities.music_conduit",
    "extract_and_convert_audio": "capabilities.music_conduit",
    # Multi-Source Web Research Suite
    "WebResearchSuite": "capabilities.web_research",
    "execute_multi_source_research": "capabilities.web_research",
    # Self-Upgrade & GitHub CI/CD Engine
    "AuroraSelfUpgradeEngine": "capabilities.self_upgrade",
    "GitHubSelfUpgradeManager": "capabilities.self_upgrade",
    # Free Forms Email Relay
    "FormRelayManager": "capabilities.form_relay",
    # Cloudflare R2 Object Storage
    "CloudflareR2Manager": "capabilities.r2_storage",
}


def __getattr__(name: str) -> Any:
    """
    Lazily resolves any requested attribute from known capability submodules,
    falling back to scanning all Python modules inside `capabilities/`.
    """
    # 1. Check explicit fast-path mapping first
    target_mod_name = _EXPLICIT_MODULE_MAP.get(name)
    if target_mod_name:
        try:
            mod = importlib.import_module(target_mod_name)
            if hasattr(mod, name):
                attr = getattr(mod, name)
                globals()[name] = attr
                return attr
        except Exception as exc:
            raise ImportError(f"Failed loading '{name}' from '{target_mod_name}': {exc}") from exc

    # 2. Dynamic scan across all .py modules in capabilities/ (handles custom filenames)
    pkg_dir = os.path.dirname(__file__)
    for fname in sorted(os.listdir(pkg_dir)):
        if not fname.endswith(".py") or fname == "__init__.py":
            continue
        mod_path = f"capabilities.{fname[:-3]}"
        try:
            mod = importlib.import_module(mod_path)
            if hasattr(mod, name):
                attr = getattr(mod, name)
                globals()[name] = attr
                return attr
        except Exception:
            continue

    raise AttributeError(f"module 'capabilities' has no attribute {name!r}")

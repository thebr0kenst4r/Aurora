"""
capabilities/__init__.py
Shared cross-mode capabilities available to ALL modes using PEP 562 lazy loading
so importing `capabilities.r2_storage` inside `database.py` never triggers circular
imports with `capabilities.music_conduit` or `capabilities.form_relay`.
"""

from typing import Any

SEARCH_TRIGGERS = [
    "search", "google", "lookup", "look up", "latest", "patch notes",
    "current event", "news", "update", "find online", "check online",
]

_MUSIC_CONDUIT_EXPORTS = {
    "SONG_EXPLICIT_TRIGGERS",
    "AUDIO_OWNERSHIP_NOTICE",
    "MusicConduit",
    "is_song_request",
    "extract_song_queries",
    "search_songs_hybrid",
    "convert_track_to_media_bytes",
    "convert_track_to_mp3_bytes",
    "convert_audio_url_to_mp3_bytes",
    "convert_m4a_url_to_mp3_bytes",
    "extract_and_convert_audio",
}


def __getattr__(name: str) -> Any:
    if name in _MUSIC_CONDUIT_EXPORTS:
        from capabilities import music_conduit
        return getattr(music_conduit, name)

    if name == "FormRelayManager":
        from capabilities.form_relay import FormRelayManager
        return FormRelayManager

    if name == "execute_multi_source_research":
        try:
            from capabilities.web_research import execute_multi_source_research
            return execute_multi_source_research
        except Exception:
            return None

    raise AttributeError(f"module 'capabilities' has no attribute {name!r}")

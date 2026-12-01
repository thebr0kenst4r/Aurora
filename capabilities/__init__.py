"""
capabilities/__init__.py
Shared cross-mode capabilities available to ALL modes:
  - Multi-site music & video search + on-demand MP3/MP4 extraction (music_conduit.py)
  - Token-free multi-source web research & verification (web_research.py)
  - Admin-configurable free forms email relay (form_relay.py)
"""

from capabilities.music_conduit import (
    SONG_EXPLICIT_TRIGGERS,
    AUDIO_OWNERSHIP_NOTICE,
    MusicConduit,
    is_song_request,
    extract_song_queries,
    search_songs_hybrid,
    convert_track_to_media_bytes,
    convert_track_to_mp3_bytes,
    convert_audio_url_to_mp3_bytes,
    convert_m4a_url_to_mp3_bytes,
    extract_and_convert_audio,
)
from capabilities.form_relay import FormRelayManager

try:
    from capabilities.web_research import (
        SEARCH_TRIGGERS,
        execute_multi_source_research,
    )
except Exception:
    SEARCH_TRIGGERS = [
        "search", "google", "lookup", "look up", "latest", "patch notes",
        "current event", "news", "update", "find online", "check online",
    ]
    execute_multi_source_research = None

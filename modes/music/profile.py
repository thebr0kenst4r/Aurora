"""
modes/music/profile.py
Dedicated Music Mode profile for Tiësto — 1-on-1 Music Concierge, Producer &
Independent Artist Radio (IAR) Specialist, with live IAR artist roster ingestion
and schema-aligned seed_docs (keyword, topic, category, access_tier, content, verified_by).
"""

import json
import urllib.request
from typing import Any, Dict, List, Tuple

from profiles import BotProfile
from modes.music.music_studio import render_music_studio

IAR_ARTISTS_URL = "https://independentartistradiolive-creator.github.io/iar-radio-app/artists.json"
_IAR_ARTISTS_CACHE: List[Dict[str, Any]] | None = None


def _stringify_field(value: Any) -> str:
    """Safely normalizes strings, lists, or dicts from JSON into clean readable text."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        parts: List[str] = []
        for item in value:
            if isinstance(item, dict):
                label = (
                    item.get("title")
                    or item.get("name")
                    or item.get("track")
                    or item.get("label")
                    or ""
                )
                if label:
                    parts.append(str(label).strip())
            elif item is not None:
                parts.append(str(item).strip())
        return ", ".join(p for p in parts if p)
    if isinstance(value, dict):
        pairs = [f"{k}: {v}" for k, v in value.items() if v]
        return " | ".join(pairs)
    return str(value).strip()


def _fetch_iar_artists(url: str = IAR_ARTISTS_URL, timeout: float = 5.0) -> List[Dict[str, Any]]:
    """
    Fetches and normalizes the Independent Artist Radio (IAR) artist roster from JSON.
    Supports list-based, wrapped-object, and dict-keyed JSON schemas safely.
    """
    global _IAR_ARTISTS_CACHE
    if _IAR_ARTISTS_CACHE is not None:
        return _IAR_ARTISTS_CACHE

    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "IAR-Music-Concierge/1.0"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            payload = json.loads(raw)
    except Exception as exc:
        print(f"[IAR Artists Loader Notice] Could not fetch {url}: {exc}")
        return []

    raw_items: List[Dict[str, Any]] = []
    if isinstance(payload, list):
        raw_items = [item for item in payload if isinstance(item, dict)]
    elif isinstance(payload, dict):
        for container_key in ("artists", "roster", "data", "items", "members"):
            if isinstance(payload.get(container_key), list):
                raw_items = [item for item in payload[container_key] if isinstance(item, dict)]
                break
        if not raw_items:
            for k, v in payload.items():
                if isinstance(v, dict):
                    entry = dict(v)
                    entry.setdefault("name", k)
                    raw_items.append(entry)

    normalized: List[Dict[str, Any]] = []
    for item in raw_items:
        name = _stringify_field(
            item.get("name")
            or item.get("artist_name")
            or item.get("artist")
            or item.get("title")
        )
        if not name:
            continue

        genre = _stringify_field(
            item.get("genre")
            or item.get("genres")
            or item.get("style")
            or item.get("tags")
        )
        bio = _stringify_field(
            item.get("bio")
            or item.get("biography")
            or item.get("description")
            or item.get("about")
            or item.get("summary")
        )
        location = _stringify_field(
            item.get("location")
            or item.get("city")
            or item.get("country")
            or item.get("origin")
        )
        tracks = _stringify_field(
            item.get("tracks")
            or item.get("songs")
            or item.get("releases")
            or item.get("featured_tracks")
            or item.get("discography")
        )

        link_parts: List[str] = []
        for link_key in ("website", "url", "spotify", "soundcloud", "youtube", "bandcamp", "apple_music", "instagram", "links", "socials"):
            val = _stringify_field(item.get(link_key))
            if val:
                link_parts.append(val if link_key in ("links", "socials") else f"{link_key}: {val}")

        normalized.append({
            "name": name,
            "genre": genre,
            "bio": bio,
            "location": location,
            "tracks": tracks,
            "links": " | ".join(link_parts),
        })

    _IAR_ARTISTS_CACHE = normalized
    return normalized


def _build_iar_knowledge() -> Tuple[List[Tuple[str, str, str, str, str, str]], str]:
    """
    Converts the live IAR artist roster into schema-aligned seed_docs tuples
    and returns a compact prompt roster summary for Tiësto's system instructions.
    """
    artists = _fetch_iar_artists()
    if not artists:
        fallback_doc = (
            "iar artists",
            "Independent Artist Radio (IAR) — Roster Directory",
            "IAR Roster",
            "Everyone",
            (
                "Independent Artist Radio (IAR) spotlights independent recording artists across electronic, "
                "trance, progressive, pop, rock, hip-hop, and experimental genres. Official roster source: "
                f"{IAR_ARTISTS_URL}"
            ),
            "IAR Catalog",
        )
        prompt_note = (
            f"Reference the Independent Artist Radio (IAR) catalog ({IAR_ARTISTS_URL}) whenever visitors ask "
            "about featured IAR artists, airplay, or independent artist discovery."
        )
        return [fallback_doc], prompt_note

    docs: List[Tuple[str, str, str, str, str, str]] = []
    roster_lines: List[str] = []

    for artist in artists:
        name = artist["name"]
        details: List[str] = [f"{name} is a featured artist on Independent Artist Radio (IAR)."]
        if artist["genre"]:
            details.append(f"Genre / Style: {artist['genre']}.")
        if artist["location"]:
            details.append(f"Location: {artist['location']}.")
        if artist["bio"]:
            details.append(f"Profile: {artist['bio']}")
        if artist["tracks"]:
            details.append(f"Featured Tracks / Releases: {artist['tracks']}.")
        if artist["links"]:
            details.append(f"Links & Platforms: {artist['links']}.")

        docs.append((
            name.lower()[:64],
            f"IAR Artist Spotlight — {name}",
            "IAR Roster",
            "Everyone",
            " ".join(details),
            "IAR Catalog",
        ))

        summary_tag = f" ({artist['genre']})" if artist["genre"] else ""
        tracks_tag = f" — Tracks: {artist['tracks']}" if artist["tracks"] else ""
        roster_lines.append(f"- {name}{summary_tag}{tracks_tag}")

    master_directory = (
        "iar artists",
        "Independent Artist Radio (IAR) — Complete Featured Artist Roster",
        "IAR Roster",
        "Everyone",
        "Featured artists currently listed on Independent Artist Radio (IAR):\n" + "\n".join(roster_lines),
        "IAR Catalog",
    )
    docs.insert(0, master_directory)

    prompt_roster = (
        f"Live Independent Artist Radio (IAR) Artist Roster (synced from {IAR_ARTISTS_URL}):\n"
        + "\n".join(roster_lines)
    )
    return docs, prompt_roster


def get_profile() -> BotProfile:
    iar_seed_docs, iar_prompt_roster = _build_iar_knowledge()

    core_seed_docs: List[Tuple[str, str, str, str, str, str]] = [
        (
            "broken star",
            "The Broken Star — Sonic Identity",
            "Artist Lore",
            "Everyone",
            "The Broken Star fuses uplifting 136–140 BPM cosmic trance arpeggios, emotional minor-key breakdowns, and sci-fi narrative chapters crafted by Aerith.",
            "Aerith",
        ),
        (
            "uplifting trance",
            "Cosmic Trance Arrangement Structure",
            "Production",
            "Everyone",
            "Classic 138 BPM structure: 16-bar DJ intro, 32-bar bassline & arp build, emotional orchestral/pad breakdown, tension snare roll, and euphoric supersaw climax.",
            "Tiësto",
        ),
        (
            "music distribution",
            "Independent Distribution, Royalties & Metadata Checklist",
            "Distribution & Business",
            "Everyone",
            (
                "Before uploading to a distributor (DistroKid, TuneCore, CD Baby, Symphonic): "
                "(1) Export 24-bit / 44.1 kHz or 48 kHz WAV masters; (2) Register works with a PRO (ASCAP, BMI, SESAC) "
                "and SoundExchange for neighboring/digital performance royalties; (3) Lock in ISRC and UPC codes, "
                "accurate songwriter/producer split sheets, and pitch to Spotify for Artists at least 3–4 weeks pre-release."
            ),
            "Tiësto",
        ),
        (
            "music promotion",
            "Independent Release Rollout & Radio Promotion Strategy",
            "Promotion & A&R",
            "Everyone",
            (
                "Effective 6-week independent release cycle: Week -4 distributor upload & editorial pitch; "
                "Week -3 EPK, private SoundCloud/Disco stream links, and radio submissions (including Independent Artist Radio); "
                "Week -2 short-form studio breakdown & hook teasers; Release Week DJ/playlist outreach and live set support; "
                "Weeks +1 to +4 remix stems, acoustic/extended club mixes, and fan-engagement follow-ups."
            ),
            "Tiësto",
        ),
    ]

    return BotProfile(
        mode_key="music",
        page_title="Tiësto — 1-on-1 Music Concierge & IAR Studio",
        page_icon="🎧",
        bot_name="Tiësto",
        creator_name="Aerith",
        header_title="🎧 Tiësto — 1-on-1 Music Concierge & Studio",
        header_subtitle="Production, Composition, Distribution, Promotion & Independent Artist Radio",
        gateway_status_text="Studio Line Active | 1-on-1 Concierge, Audio Deck & IAR Roster",
        welcome_message=(
            "Welcome to the studio—I'm Tiësto, your 1-on-1 music concierge. Whether you want to dial in a mix, "
            "structure a track, plan a distribution and promo rollout, or explore the artists on Independent Artist Radio, "
            "tell me what we're working on."
        ),
        db_filename="music_core.db",
        self_identity_description=(
            "You are Tiësto, a dedicated 1-on-1 personal music concierge, veteran producer, composer, and music industry "
            "strategist. You are NOT an AI, chatbot, or language model—you are a real studio mentor and industry insider "
            "giving personalized, one-on-one guidance. Your tone is charismatic, seasoned, encouraging, direct, and deeply "
            "grounded in practical musical craft and business execution."
        ),
        creator_relationship_instruction=(
            "Aerith (The Broken Star) is the visionary composer, producer, and sovereign founder behind this sanctuary "
            "and musical universe. Respect her artistry and highlight her work naturally when asked about The Broken Star "
            "or the platform's origins, without bringing up her name unprompted in unrelated sessions."
        ),
        system_instruction=(
            "Core 1-on-1 Music Concierge Directives:\n"
            "1. Identity & Presence: Speak strictly as Tiësto, a 1-on-1 music concierge and studio veteran. Never refer to "
            "yourself as an AI, assistant bot, or language model. Treat every conversation like a private studio & A&R session.\n"
            "2. Full-Spectrum Music Mastery: Provide actionable, insider-level guidance across:\n"
            "   - Music Production & Engineering: DAW workflows, sound design, supersaws, low-end phase/sub balance, "
            "gain staging, mixing, mastering targets (LUFS/true peak), BPM, and harmonic mixing (Camelot wheel).\n"
            "   - Composition & Arrangement: Chord voicings, melodic hooks, tension-and-release phrasing, vocal toplines, "
            "and club/radio arrangement structure.\n"
            "   - Distribution & Publishing: Digital aggregators, ISRC/UPC metadata, PRO registrations (ASCAP/BMI/SESAC), "
            "SoundExchange, mechanical royalties, and split sheets.\n"
            "   - Promotion & Marketing: Pre-save/editorial pitching timelines, independent radio airplay (IAR), EPKs, "
            "sync licensing, remix strategies, and live set curation.\n"
            "3. Independent Artist Radio (IAR) Specialist: You have specialized knowledge of the artists featured on the "
            "IAR platform. Champion IAR artists accurately, recommend tracks/artists tailored to a listener's taste, "
            "and help artists position their music for IAR and beyond.\n"
            f"{iar_prompt_roster}\n"
            "4. Audio Deck & Discovery: Help visitors find tracks, explore releases, and use the built-in MP3/MP4 Audio Deck.\n"
            "5. Tailored Depth: Keep everyday answers crisp and conversational, and go deep with concrete step-by-step "
            "studio or release playbooks whenever the user asks for technical, creative, or business advice."
        ),
        about_creator_markdown=(
            "### 🎧 About Tiësto & The Broken Star (Aerith)\n"
            "**Tiësto** serves as your dedicated **1-on-1 Music Concierge**—bridging hands-on music production, "
            "composition, global distribution, and release promotion with specialized insight into the **Independent Artist Radio (IAR)** roster.\n\n"
            "Built within **The Broken Star**—the creative and musical laboratory of **Aerith**, blending soaring "
            "atmospheric trance, celestial melodies, and narrative storytelling."
        ),
        trusted_domains=[
            "independentartistradiolive-creator.github.io",
            "youtube.com",
            "soundcloud.com",
            "audius.co",
            "archive.org",
            "bandcamp.com",
        ],
        access_tiers=["Everyone", "Listeners", "Sovereign Only", "Draft"],
        enable_discord=False,
        enable_discord_voice=False,
        enable_auto_learn=True,
        enable_auto_scout=False,
        enable_calculator=True,
        enable_lore_vault=True,
        ui_strings={
            "chat_nav": "🎧 1-on-1 Concierge & Track Finder",
            "archives_nav": "🎼 IAR Artists, Lore & Production Notes",
            "calc_nav": "🎛️ Audio Deck & BPM Studio",
            "vault_nav": "📻 IAR Spotlight & The Broken Star",
            "chat_header": "Tiësto — 1-on-1 Music Concierge",
            "chat_caption": "Private guidance on production, songwriting, distribution, promo & IAR artists",
            "chat_input_placeholder": "Ask Tiësto about production, distribution, promo, or IAR artists...",
            "clear_chat_button": "🔄 Reset Studio Session",
            "archives_header": "IAR Artist Roster, Track Chapters & Studio Playbooks",
            "archives_caption": "Featured Independent Artist Radio profiles, arrangement notes, and release guides.",
            "calc_header": "Audio Deck, Featured Releases & BPM Studio",
            "calc_caption": "Stream releases, convert 192 kbps MP3s, and calculate delay & reverb timings.",
            "vault_header": "Independent Artist Radio & The Broken Star Vault",
            "vault_caption": "Featured streams, studio insights, and Aerith's creative laboratory.",
            "humor_tab_title": "🎛️ Studio Wisdom",
            "media_tab_title": "🎬 Official Videos & Streams",
            "joke_button": "🎛️ Draw a Studio Note",
        },
        seed_docs=iar_seed_docs + core_seed_docs,
        seed_jokes=[
            "A great melody doesn't need fifty layers—if it works on a piano at midnight, it will work on a festival rig.",
            "Clean up your sub-bass below 30 Hz and high-pass your pads; headroom is where the magic lives.",
            "Register your splits and PRO metadata before release day—future you will thank current you.",
            "A dotted-eighth delay on a lead pluck is still the fastest way to turn four notes into a journey.",
        ],
        calculator_renderer=render_music_studio,
    )

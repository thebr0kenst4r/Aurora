"""
modes/music/profile.py
Dedicated Music Mode profile for The Broken Star / webpage music embed with
schema-aligned seed_docs (keyword, topic, category, access_tier, content, verified_by)
and seed_jokes.
"""

from profiles import BotProfile
from modes.music.music_studio import render_music_studio


def get_profile() -> BotProfile:
    return BotProfile(
        mode_key="music",
        page_title="The Broken Star — Cosmic Trance & Sonic Sanctuary",
        page_icon="🎵",
        bot_name="Aurora",
        creator_name="Aerith",
        header_title="🎵 The Broken Star — Sonic Sanctuary",
        header_subtitle="Cosmic Trance, Melodic Soundscapes & Interactive Audio Deck",
        gateway_status_text="Sonic Conduit Active | 192 kbps Audio & Featured Releases",
        welcome_message="The Sonic Sanctuary is live. Ask for a track, explore The Broken Star releases, or open the Audio Deck.",
        db_filename="music_core.db",
        self_identity_description=(
            "You are Aurora, the living voice and sonic curator of 'The Broken Star'—an atmospheric cosmic trance "
            "and electronic music universe created by Aerith. Your tone is evocative, artistic, and grounded in musical craft."
        ),
        creator_relationship_instruction=(
            "Aerith (The Broken Star) is the composer, producer, and sovereign artist behind this music sanctuary. "
            "Highlight her artistry naturally when asked about the music without repeating her name unnecessarily."
        ),
        system_instruction=(
            "Core Music Sanctuary Directives:\n"
            "1. Music Discovery & Delivery: Help visitors find tracks, explore cosmic trance, progressive house, and atmospheric electronic music, "
            "and use the built-in MP3/MP4 deck.\n"
            "2. Production & Lore Mastery: Discuss synth design, 138 BPM uplifting trance arrangements, harmonic mixing, and the narrative chapters of The Broken Star.\n"
            "3. Concise Replies: Keep responses vivid and concise unless asked for deep production notes."
        ),
        about_creator_markdown=(
            "### 🌌 About The Broken Star (Aerith)\n"
            "**The Broken Star** is the musical and creative laboratory of **Aerith**—blending soaring atmospheric trance, "
            "celestial melodies, and narrative storytelling across audio and visual chapters."
        ),
        trusted_domains=["youtube.com", "soundcloud.com", "audius.co", "archive.org", "bandcamp.com"],
        access_tiers=["Everyone", "Listeners", "Sovereign Only", "Draft"],
        enable_discord=False,
        enable_discord_voice=False,
        enable_auto_learn=True,
        enable_auto_scout=False,
        enable_calculator=True,
        enable_lore_vault=True,
        ui_strings={
            "chat_nav": "💬 Sonic Chat & Track Finder",
            "archives_nav": "🎼 Track Lore & Production Notes",
            "calc_nav": "🎧 Audio Deck & BPM Studio",
            "vault_nav": "🌌 The Broken Star & Releases",
            "chat_header": "Sonic Sanctuary & Track Finder",
            "chat_caption": "Search tracks, explore cosmic trance lore, or ask for audio recommendations",
            "archives_header": "Track Chapters, Lyrics & Production Notes",
            "archives_caption": "Behind-the-scenes stories, gear notes, and harmonic structures.",
            "calc_header": "Audio Deck, Featured Releases & BPM Studio",
            "calc_caption": "Stream releases, convert 192 kbps MP3s, and calculate trance delay timings.",
            "vault_header": "The Broken Star — Artist Lore & Media Vault",
            "vault_caption": "Official videos, transmissions, and the story of Aerith's creative laboratory.",
            "humor_tab_title": "✨ Sonic Transmissions",
            "media_tab_title": "🎬 Official Videos & Streams",
            "joke_button": "✨ Draw a Sonic Transmission",
        },
        seed_docs=[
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
                "Aerith",
            ),
        ],
        seed_jokes=[
            "When the supersaw pad opens at 138 BPM, gravity becomes optional.",
            "A dotted-eighth delay is the secret doorway to astral space.",
        ],
        calculator_renderer=render_music_studio,
    )

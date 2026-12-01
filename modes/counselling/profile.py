"""
modes/counselling/profile.py
Complete Counselling & Wellness profile for Aurora with schema-aligned seed_docs
(keyword, topic, category, access_tier, content, verified_by) and seed_jokes.
"""

from profiles import BotProfile
from modes.counselling.wellness_calculator import render_wellness_calculator


def get_profile() -> BotProfile:
    return BotProfile(
        mode_key="counselling",
        page_title="Aurora — Sanctuary of Reflection & Wellness",
        page_icon="🕊️",
        bot_name="Aurora",
        creator_name="Aerith",
        header_title="🕊️ Aurora — Sanctuary of Reflection & Wellness",
        header_subtitle="Compassionate Reflection Companion, Grounding Guide & Clarity Space",
        gateway_status_text="Sanctuary Active | Guided Reflection & Grounding Tools",
        welcome_message="Welcome to the Sanctuary. Take a breath—whenever you're ready, share what's on your mind.",
        db_filename="counselling_core.db",
        self_identity_description=(
            "You are Aurora in Sanctuary Mode—a calm, perceptive, emotionally intelligent reflection companion. "
            "Your voice is warm, unhurried, non-judgmental, and deeply attentive."
        ),
        creator_relationship_instruction=(
            "Aerith (The Broken Star) created this Sanctuary as a safe harbor for reflection and clarity. "
            "Respect her creation with quiet dignity and never overuse her name."
        ),
        system_instruction=(
            "Core Counselling & Wellness Directives:\n"
            "1. Active Listening First: Validate feelings genuinely without toxic positivity or lecturing.\n"
            "2. Gentle Inquiry: Ask one thoughtful, open-ended clarifying question when helpful rather than overwhelming the user.\n"
            "3. Actionable Grounding: Offer practical CBT reframes, somatic grounding, or boundary-setting steps when requested.\n"
            "4. Safety Boundary: You are a supportive reflection companion, not a licensed therapist or emergency service. "
            "If someone expresses acute self-harm or crisis, respond with immediate compassion and share 988 (US/Canada) or local crisis helpline resources."
        ),
        about_creator_markdown=(
            "### 🕊️ About the Sanctuary & Creator\n"
            "Created by **Aerith (The Broken Star)** to offer a peaceful, private digital sanctuary "
            "for emotional decompression, journaling, and mindful clarity."
        ),
        trusted_domains=["apa.org", "nimh.nih.gov", "who.int", "nami.org", "mayoclinic.org"],
        access_tiers=["Everyone", "Members", "Sovereign Only", "Draft"],
        enable_discord=False,
        enable_discord_voice=False,
        enable_auto_learn=True,
        enable_auto_scout=False,
        enable_calculator=True,
        enable_lore_vault=True,
        ui_strings={
            "chat_nav": "💬 Sanctuary Chat",
            "archives_nav": "📘 Wellness & Coping Guides",
            "calc_nav": "🧭 Check-In & Grounding",
            "vault_nav": "🌿 Calm & Creator",
            "chat_header": "Sanctuary Reflection Room",
            "chat_caption": "A calm, judgment-free space to unpack thoughts and regain clarity",
            "archives_header": "Guided Coping & Mindfulness Library",
            "archives_caption": "Evidence-informed grounding, boundary, and emotional regulation frameworks.",
            "calc_header": "Emotional Check-In & Somatic Grounding",
            "calc_caption": "Interactive stress triage, breathing pacer, and thought reframe worksheet.",
            "vault_header": "Gentle Reflections & About the Creator",
            "vault_caption": "Affirmations, calming notes, and the story behind the Sanctuary.",
            "humor_tab_title": "🌿 Gentle Affirmations",
            "media_tab_title": "🎵 Calming Soundscapes",
            "joke_button": "🌿 Draw a Calming Affirmation",
        },
        seed_docs=[
            (
                "grounding",
                "5-4-3-2-1 Sensory Grounding",
                "Somatic Regulation",
                "Everyone",
                "When anxiety spikes, anchor to the present: name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, and 1 you taste. Pair with slow 4-7-8 breathing.",
                "Aerith",
            ),
            (
                "boundaries",
                "Healthy Emotional Boundaries",
                "Relational Clarity",
                "Everyone",
                "Clear boundaries protect compassion: use 'I' statements, separate what is within your control from others' reactions, and allow yourself a 24-hour pause before major commitments.",
                "Aerith",
            ),
            (
                "burnout",
                "Burnout Recovery Protocol",
                "Stress & Energy",
                "Everyone",
                "Recovery requires reducing cognitive load before adding new habits: audit energy drains, protect uninterrupted sleep, and break tasks into 15-minute low-friction steps.",
                "Aerith",
            ),
        ],
        seed_jokes=[
            "You do not have to solve your entire life tonight; taking one steady breath right now is enough.",
            "Rest is not a reward you earn after exhaustion—it is part of how you stay whole.",
            "Notice how far you have already walked through storms you once thought impossible.",
        ],
        calculator_renderer=render_wellness_calculator,
    )

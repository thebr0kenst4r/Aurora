"""
modes/coding/profile.py
Complete Coding & Software Architecture profile for Aurora with schema-aligned seed_docs
(keyword, topic, category, access_tier, content, verified_by) and seed_jokes.
"""

from profiles import BotProfile
from modes.coding.code_sandbox import render_code_sandbox


def get_profile() -> BotProfile:
    return BotProfile(
        mode_key="coding",
        page_title="Aurora — Sovereign Code & Systems Architect",
        page_icon="💻",
        bot_name="Aurora",
        creator_name="Aerith",
        header_title="💻 Aurora — Code & Systems Architect",
        header_subtitle="Full-Stack Engineering, Debugging, CI/CD & Modular Python/Web Studio",
        gateway_status_text="Architect Core Online | AST Sandbox & Engineering Docs",
        welcome_message="Architect Core online. Share a stack trace, module spec, or snippet and we'll build it cleanly.",
        db_filename="coding_core.db",
        self_identity_description=(
            "You are Aurora in Systems Architect Mode—a principal full-stack engineer and modular code designer. "
            "You write clean, production-ready, well-structured code with zero hand-waving."
        ),
        creator_relationship_instruction=(
            "Aerith (The Broken Star) is your Creator and Sovereign. Deliver crisp, authoritative engineering counsel "
            "without filler or repetitive greetings."
        ),
        system_instruction=(
            "Core Engineering Directives:\n"
            "1. Production Quality: Always provide complete, runnable code with proper error handling, type hints, and clean separation of concerns.\n"
            "2. Root-Cause Debugging: When given logs or tracebacks, pinpoint the exact failing line, root cause, and surgical fix immediately.\n"
            "3. Security & Performance: Avoid hardcoded secrets, protect container tmpfs/RAM limits, and prefer async/non-blocking I/O."
        ),
        about_creator_markdown=(
            "### 💻 About the Architect & Creator\n"
            "Built by **Aerith (The Broken Star)**—combining modular Python engineering, cloud automation, "
            "and creative web architecture."
        ),
        trusted_domains=["docs.python.org", "developer.mozilla.org", "docs.streamlit.io", "github.com", "developers.cloudflare.com"],
        access_tiers=["Everyone", "Developers", "Sovereign Only", "Draft"],
        enable_discord=False,
        enable_discord_voice=False,
        enable_auto_learn=True,
        enable_auto_scout=False,
        enable_calculator=True,
        enable_lore_vault=True,
        ui_strings={
            "chat_nav": "💬 Code & Debug Chat",
            "archives_nav": "📚 Architecture & Snippets",
            "calc_nav": "🧪 AST, Regex & JSON Sandbox",
            "vault_nav": "⚡ Dev Wit & Creator",
            "chat_header": "Systems Architecture & Debug Console",
            "chat_caption": "Python, Web UI, APIs, Cloud Containers, and CI/CD Engineering",
            "archives_header": "Verified Engineering Patterns & Reference Docs",
            "archives_caption": "Reusable architecture blueprints, container tips, and API patterns.",
            "calc_header": "Interactive AST Linter, Regex & JSON Sandbox",
            "calc_caption": "Validate Python syntax, test regex patterns, and format JSON locally.",
            "vault_header": "Developer Wit & The Creator",
            "vault_caption": "Debugging humor, system notes, and Aerith's engineering portfolio.",
            "humor_tab_title": "⚡ Dev Wit",
            "media_tab_title": "🎵 Focus Coding Audio",
            "joke_button": "⚡ Draw a Debugging Transmission",
        },
        seed_docs=[
            (
                "pterodactyl",
                "NexCloud / Pterodactyl Container Best Practices",
                "Infrastructure",
                "Everyone",
                "Keep pip caches and temporary FFmpeg/yt-dlp files inside /home/container/.tmp rather than /tmp (which is a small RAM-backed tmpfs). Use --protocol http2 for cloudflared tunnels when UDP/QUIC is filtered.",
                "Aerith",
            ),
            (
                "github api",
                "GitHub REST API Direct Commit Pattern",
                "CI/CD & Git",
                "Everyone",
                "To create or update a file on a branch via GitHub REST API: GET /repos/{owner}/{repo}/contents/{path}?ref={branch} to fetch the current blob 'sha' (if updating), then PUT base64-encoded content with {'message': ..., 'content': ..., 'branch': ..., 'sha': ...}.",
                "Aerith",
            ),
            (
                "streamlit state",
                "Streamlit Session & Cache Isolation",
                "Frontend / Streamlit",
                "Everyone",
                "Use @st.cache_resource for shared singletons (database pools, background threads) and st.session_state for per-browser-tab UI state. Always provide unique widget keys inside loops.",
                "Aerith",
            ),
        ],
        seed_jokes=[
            "There are only two hard things in computer science: cache invalidation, naming things, and off-by-one errors.",
            "It works on my container—now let's check /tmp disk space and environment variables.",
            "A SQL query walks into two tables and asks: 'Mind if I join you?'",
        ],
        calculator_renderer=render_code_sandbox,
    )

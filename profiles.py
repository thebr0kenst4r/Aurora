"""
profiles.py
Core BotProfile & DomainConfig definitions with deployment namespace isolation
(get_deployment_namespace, SITE_STATE_FILE), creator identifiers, dynamic discovery
of all mode packages under `modes/<mode_key>/profile.py` (gaming, realtor, counselling,
coding, music, plus any custom modes), URL query parameter override (?mode=music)
for webpage embeds, and trimmed non-repetitive voice directives.
"""

import os
import re
import json
import importlib
from typing import List, Dict, Any, Optional, Callable
import streamlit as st


CUSTOM_MODES_FILE = "custom_modes_registry.json"
AERITH_IDENTIFIERS = ["aerith", "aeri", "thebr0kenst4r", "the broken star"]


def get_secret_or_env(key: str, default: Any = "") -> Any:
    val = os.environ.get(key)
    if val not in (None, ""):
        return val
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return default


def get_deployment_namespace() -> str:
    """
    Returns a sanitized namespace identifier for the current deployment
    (e.g. 'music' for aurora-music.streamlit.app with APP_MODE='music' or SITE_ID='music',
    or 'primary' for the main deployment) so multiple apps sharing one GitHub db-vault
    keep isolated site_state files.
    """
    raw = (
        get_secret_or_env("DEPLOYMENT_NAMESPACE", "")
        or get_secret_or_env("SITE_ID", "")
        or get_secret_or_env("APP_MODE", "")
        or "primary"
    )
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(raw).strip().lower()).strip("_")
    return clean or "primary"


SITE_STATE_FILE = f"site_state_{get_deployment_namespace()}.json"


class BotProfile:
    def __init__(
        self,
        mode_key: str,
        page_title: str = "Aurora AI",
        page_icon: str = "✨",
        bot_name: str = "Aurora",
        creator_name: str = "Aerith",
        creator_identifiers: Optional[List[str]] = None,
        header_title: str = "✨ Aurora — The Broken Star",
        header_subtitle: str = "Sovereign AI Core",
        gateway_status_text: str = "Resonance Active",
        welcome_message: str = "Resonance open. How can I help?",
        db_filename: str = "aurora_core.db",
        db_dir: str = "",
        self_identity_description: str = "",
        creator_relationship_instruction: str = "",
        system_instruction: str = "",
        about_creator_markdown: str = "",
        trusted_domains: Optional[List[str]] = None,
        access_tiers: Optional[List[str]] = None,
        enable_discord: bool = True,
        enable_discord_voice: bool = True,
        enable_auto_learn: bool = True,
        enable_auto_scout: bool = False,
        enable_calculator: bool = True,
        enable_lore_vault: bool = True,
        enable_keep_alive_ping: bool = False,
        backup_interval_hours: float = 6.0,
        app_public_url: str = "",
        ui_strings: Optional[Dict[str, str]] = None,
        seed_docs: Optional[List[tuple]] = None,
        seed_jokes: Optional[List[Any]] = None,
        seed_media: Optional[List[tuple]] = None,
        calculator_renderer: Optional[Callable[[], None]] = None,
        **kwargs: Any,
    ):
        self.mode_key = mode_key.lower().strip()
        self.page_title = page_title
        self.page_icon = page_icon
        self.bot_name = bot_name
        self.creator_name = creator_name
        self.creator_identifiers = creator_identifiers or list(AERITH_IDENTIFIERS)
        self.header_title = header_title
        self.header_subtitle = header_subtitle
        self.gateway_status_text = gateway_status_text
        self.welcome_message = welcome_message
        self.db_filename = db_filename
        self.db_dir = db_dir
        self.self_identity_description = self_identity_description
        self.creator_relationship_instruction = creator_relationship_instruction
        self.system_instruction = system_instruction
        self.about_creator_markdown = about_creator_markdown
        self.trusted_domains = trusted_domains or []
        self.access_tiers = access_tiers or ["Everyone", "Alliance Only", "Sovereign Only", "Draft"]
        self.enable_discord = enable_discord
        self.enable_discord_voice = enable_discord_voice
        self.enable_auto_learn = enable_auto_learn
        self.enable_auto_scout = enable_auto_scout
        self.enable_calculator = enable_calculator
        self.enable_lore_vault = enable_lore_vault
        self.enable_keep_alive_ping = enable_keep_alive_ping
        self.backup_interval_hours = backup_interval_hours
        self.app_public_url = app_public_url
        self.ui_strings = dict(ui_strings or {})
        self.seed_docs = seed_docs or []
        # Normalize seed_jokes to plain strings so SQLite INSERT OR IGNORE INTO jokes (joke, added_by) always succeeds
        normalized_jokes: List[str] = []
        for item in (seed_jokes or []):
            if isinstance(item, (list, tuple)) and item:
                normalized_jokes.append(str(item[0]))
            elif isinstance(item, str) and item.strip():
                normalized_jokes.append(item.strip())
        self.seed_jokes = normalized_jokes
        self.seed_media = seed_media or []
        self.calculator_renderer = calculator_renderer

        for extra_k, extra_v in kwargs.items():
            setattr(self, extra_k, extra_v)

        self._defaults_snapshot = {
            "page_title": self.page_title,
            "header_title": self.header_title,
            "header_subtitle": self.header_subtitle,
            "gateway_status_text": self.gateway_status_text,
            "welcome_message": self.welcome_message,
            "self_identity_description": self.self_identity_description,
            "creator_relationship_instruction": self.creator_relationship_instruction,
            "system_instruction": self.system_instruction,
            "about_creator_markdown": self.about_creator_markdown,
            "trusted_domains": list(self.trusted_domains),
            "enable_discord": self.enable_discord,
            "enable_discord_voice": self.enable_discord_voice,
            "enable_auto_learn": self.enable_auto_learn,
            "enable_auto_scout": self.enable_auto_scout,
            "enable_calculator": self.enable_calculator,
            "enable_lore_vault": self.enable_lore_vault,
            "enable_keep_alive_ping": self.enable_keep_alive_ping,
            "backup_interval_hours": self.backup_interval_hours,
            "app_public_url": self.app_public_url,
            "ui_strings": dict(self.ui_strings),
        }

    @property
    def mode(self) -> str:
        return self.mode_key

    @property
    def db_file(self) -> str:
        return self.resolved_db_path

    @property
    def resolved_db_path(self) -> str:
        base_dir = self.db_dir or str(get_secret_or_env("DB_DIR", "")).strip()
        if base_dir:
            os.makedirs(base_dir, exist_ok=True)
            return os.path.join(base_dir, self.db_filename)
        return self.db_filename

    @property
    def effective_system_prompt(self) -> str:
        return self.build_full_system_prompt()

    def get_str(self, key: str, default: str = "") -> str:
        return self.ui_strings.get(key, default)

    def apply_overrides(self, overrides: Dict[str, Any]) -> None:
        if not overrides:
            return
        for field in (
            "page_title",
            "header_title",
            "header_subtitle",
            "gateway_status_text",
            "welcome_message",
            "self_identity_description",
            "creator_relationship_instruction",
            "system_instruction",
            "about_creator_markdown",
            "trusted_domains",
            "enable_discord",
            "enable_discord_voice",
            "enable_auto_learn",
            "enable_auto_scout",
            "enable_calculator",
            "enable_lore_vault",
            "enable_keep_alive_ping",
            "backup_interval_hours",
            "app_public_url",
        ):
            if field in overrides and overrides[field] is not None:
                setattr(self, field, overrides[field])
        if isinstance(overrides.get("ui_strings"), dict):
            self.ui_strings.update(overrides["ui_strings"])

    def revert_to_python_defaults(self) -> None:
        self.apply_overrides(self._defaults_snapshot)

    def build_full_system_prompt(self) -> str:
        anti_bloat_rule = (
            "CONVERSATIONAL PACING & ANTI-REPETITION RULE:\n"
            "- NEVER open every reply with a repetitive greeting, title recital, or ceremonial preamble.\n"
            "- Only use a brief greeting if the prompt explicitly indicates a new session, first contact, or re-activation after silence.\n"
            "- In ongoing turns, answer directly in sentence one. Do not mention Aerith's name unless asked about her, defending her, or naturally warranted."
        )
        parts = [
            self.self_identity_description,
            self.creator_relationship_instruction,
            self.system_instruction,
            anti_bloat_rule,
        ]
        return "\n\n".join(p.strip() for p in parts if p and p.strip())

    build_effective_system_prompt = build_full_system_prompt

    def render_dynamic_banner(self) -> str:
        return f"""
        <div style="
            background: linear-gradient(135deg, rgba(20,33,68,0.95) 0%, rgba(12,20,42,0.98) 100%);
            border: 1px solid rgba(110,168,254,0.35);
            border-radius: 12px;
            padding: 14px 20px;
            margin-bottom: 14px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
        ">
            <div>
                <div style="font-size: 20px; font-weight: 700; color: #f1f5f9;">{self.header_title}</div>
                <div style="font-size: 13px; color: #93c5fd;">{self.header_subtitle}</div>
            </div>
            <div style="
                background: rgba(56,189,248,0.14);
                border: 1px solid rgba(56,189,248,0.35);
                color: #bae6fd;
                padding: 5px 12px;
                border-radius: 999px;
                font-size: 12px;
            ">
                {self.gateway_status_text}
            </div>
        </div>
        """

    def render_calculator(self) -> None:
        if callable(self.calculator_renderer):
            self.calculator_renderer()
        else:
            st.info(f"No interactive calculator configured for `{self.mode_key}` mode yet.")


class DomainConfig:
    BUILTIN_MODES = ["gaming", "realtor", "counselling", "coding", "music"]

    @classmethod
    def get_available_modes(cls, custom_keys: Optional[List[str]] = None) -> List[str]:
        discovered = list(cls.BUILTIN_MODES)
        if os.path.isdir("modes"):
            for entry in sorted(os.listdir("modes")):
                if os.path.isfile(os.path.join("modes", entry, "profile.py")) and entry not in discovered:
                    discovered.append(entry)
        if os.path.exists(CUSTOM_MODES_FILE):
            try:
                with open(CUSTOM_MODES_FILE, "r", encoding="utf-8") as f:
                    for k in json.load(f):
                        if k not in discovered:
                            discovered.append(k)
            except Exception:
                pass
        for k in (custom_keys or []):
            if k and k not in discovered:
                discovered.append(k)
        return discovered

    @classmethod
    def register_custom_mode(cls, mode_key: str, db: Any = None) -> None:
        clean = mode_key.lower().strip().replace(" ", "_")
        if not clean:
            return
        existing = []
        if os.path.exists(CUSTOM_MODES_FILE):
            try:
                with open(CUSTOM_MODES_FILE, "r", encoding="utf-8") as f:
                    existing = json.load(f)
            except Exception:
                existing = []
        if clean not in existing:
            existing.append(clean)
            with open(CUSTOM_MODES_FILE, "w", encoding="utf-8") as f:
                json.dump(existing, f, indent=2)

    @classmethod
    def get_active_mode_key(cls, db: Any = None) -> str:
        # 1. Per-page URL query override (?mode=music) for webpage embeds
        try:
            url_mode = str(st.query_params.get("mode", "")).lower().strip()
            if url_mode and url_mode in cls.get_available_modes():
                return url_mode
        except Exception:
            pass

        # 2. Deployment-scoped site_state_<namespace>.json (or legacy site_state.json)
        for state_path in (SITE_STATE_FILE, "site_state.json"):
            if os.path.exists(state_path):
                try:
                    with open(state_path, "r", encoding="utf-8") as f:
                        state = json.load(f)
                        saved_mode = str(state.get("active_mode", "")).lower().strip()
                        if saved_mode:
                            return saved_mode
                except Exception:
                    pass

        # 3. Fallback to APP_MODE secret/env or 'gaming'
        return str(get_secret_or_env("APP_MODE", "gaming")).lower().strip() or "gaming"

    @classmethod
    def set_active_mode_key(cls, mode_key: str, db: Any = None) -> None:
        clean = mode_key.lower().strip()
        with open(SITE_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump({"active_mode": clean}, f, indent=2)
        if db is not None and hasattr(db, "vault") and getattr(db.vault, "is_configured", False):
            try:
                db.vault.push_bytes_to_vault(
                    f"backups/{SITE_STATE_FILE}",
                    json.dumps({"active_mode": clean}).encode("utf-8"),
                    f"Switch site mode to {clean}",
                )
            except Exception:
                pass

    @classmethod
    def load_base_profile_from_python_file(cls, mode_key: Optional[str] = None) -> BotProfile:
        """
        Loads the pristine base BotProfile directly from `modes/<mode_key>/profile.py`
        before DatabaseManager applies database/studio overrides.
        """
        target = (mode_key or cls.get_active_mode_key()).lower().strip()
        try:
            mod = importlib.import_module(f"modes.{target}.profile")
            if hasattr(mod, "get_profile"):
                return mod.get_profile()
        except Exception as imp_err:
            print(f"Mode package loader notice ({target}): {imp_err}")

        return BotProfile(
            mode_key=target,
            page_title=f"Aurora — {target.title()} Core",
            header_title=f"✨ Aurora — {target.title()} Core",
            bot_name="Aurora",
            db_filename=f"{target}_core.db",
            enable_discord=False,
        )

    @classmethod
    def load_profile(cls, mode_key: Optional[str] = None, db: Any = None) -> BotProfile:
        target = (mode_key or cls.get_active_mode_key(db=db)).lower().strip()
        prof = cls.load_base_profile_from_python_file(target)
        if db is not None and hasattr(db, "get_mode_override"):
            prof.apply_overrides(db.get_mode_override(target))
        return prof

    get_profile = load_profile

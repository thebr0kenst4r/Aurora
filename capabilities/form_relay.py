"""
capabilities/form_relay.py
General cross-mode capability that monitors conversations for configurable conditions/triggers
and dispatches structured submissions via free form services (Formsubmit.co, Web3Forms, Formspree)
directly to a Sovereign-configured destination email.
All settings, destination emails, and trigger conditions are editable in the Admin UI.
"""

import os
import re
import json
import sqlite3
from datetime import datetime, timezone
from typing import List, Dict, Any, Tuple, Optional
import requests


RELAY_DB_PATH = "form_relay.db"


class FormRelayManager:
    """
    SQLite-backed manager for free-form email relay configuration, conditional trigger rules,
    and outbound dispatch logs.
    """

    def __init__(self, db_path: str = RELAY_DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _init_db(self) -> None:
        conn = self._get_conn()
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS form_relay_config (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                enabled INTEGER DEFAULT 0,
                provider TEXT DEFAULT 'formsubmit',
                destination_email TEXT DEFAULT '',
                api_key_or_endpoint TEXT DEFAULT '',
                default_subject_prefix TEXT DEFAULT '[Aurora Relay]',
                require_confirmation INTEGER DEFAULT 0,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS form_relay_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_name TEXT NOT NULL,
                mode_scope TEXT DEFAULT 'all',
                trigger_keywords TEXT NOT NULL,
                custom_subject TEXT DEFAULT '',
                auto_send INTEGER DEFAULT 1,
                active INTEGER DEFAULT 1
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS form_relay_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_name TEXT,
                mode_key TEXT,
                platform TEXT,
                sender_id TEXT,
                destination_email TEXT,
                message_excerpt TEXT,
                status TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        c.execute("SELECT COUNT(*) FROM form_relay_config")
        if c.fetchone()[0] == 0:
            c.execute(
                """
                INSERT INTO form_relay_config
                (id, enabled, provider, destination_email, api_key_or_endpoint, default_subject_prefix, require_confirmation)
                VALUES (1, 0, 'formsubmit', '', '', '[Aurora Form Relay]', 0)
                """
            )

        c.execute("SELECT COUNT(*) FROM form_relay_rules")
        if c.fetchone()[0] == 0:
            c.executemany(
                """
                INSERT INTO form_relay_rules (rule_name, mode_scope, trigger_keywords, custom_subject, auto_send, active)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        "Direct Creator / Sovereign Inquiry",
                        "all",
                        "contact aerith, message aerith, reach aerith, business inquiry, collaboration, booking",
                        "New Direct Inquiry for Aerith",
                        1,
                        1,
                    ),
                    (
                        "Counselling & Support Follow-Up",
                        "counselling",
                        "follow up, schedule session, need to talk, callback, support request",
                        "Wellness & Support Follow-Up Request",
                        1,
                        1,
                    ),
                    (
                        "Music Licensing & Remix Request",
                        "music",
                        "license track, remix request, stems, custom track, commission music",
                        "The Broken Star — Music & Licensing Inquiry",
                        1,
                        1,
                    ),
                    (
                        "Bug Report & Feature Request",
                        "all",
                        "report bug, bug report, broken feature, feature request, site issue",
                        "Aurora System Feedback / Bug Report",
                        1,
                        1,
                    ),
                ],
            )
        conn.commit()
        conn.close()

    def get_config(self) -> Dict[str, Any]:
        conn = self._get_conn()
        c = conn.cursor()
        c.execute(
            """
            SELECT enabled, provider, destination_email, api_key_or_endpoint,
                   default_subject_prefix, require_confirmation, updated_at
            FROM form_relay_config WHERE id = 1
            """
        )
        row = c.fetchone()
        conn.close()
        if not row:
            return {
                "enabled": False,
                "provider": "formsubmit",
                "destination_email": "",
                "api_key_or_endpoint": "",
                "default_subject_prefix": "[Aurora Form Relay]",
                "require_confirmation": False,
                "updated_at": "",
            }
        return {
            "enabled": bool(row[0]),
            "provider": row[1] or "formsubmit",
            "destination_email": row[2] or "",
            "api_key_or_endpoint": row[3] or "",
            "default_subject_prefix": row[4] or "[Aurora Form Relay]",
            "require_confirmation": bool(row[5]),
            "updated_at": row[6] or "",
        }

    def save_config(
        self,
        enabled: bool,
        provider: str,
        destination_email: str,
        api_key_or_endpoint: str,
        default_subject_prefix: str,
        require_confirmation: bool = False,
    ) -> None:
        conn = self._get_conn()
        conn.execute(
            """
            UPDATE form_relay_config
            SET enabled = ?, provider = ?, destination_email = ?, api_key_or_endpoint = ?,
                default_subject_prefix = ?, require_confirmation = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = 1
            """,
            (
                1 if enabled else 0,
                provider.strip().lower(),
                destination_email.strip(),
                api_key_or_endpoint.strip(),
                default_subject_prefix.strip() or "[Aurora Form Relay]",
                1 if require_confirmation else 0,
            ),
        )
        conn.commit()
        conn.close()

    def get_rules(self, active_only: bool = False) -> List[Dict[str, Any]]:
        conn = self._get_conn()
        c = conn.cursor()
        sql = "SELECT id, rule_name, mode_scope, trigger_keywords, custom_subject, auto_send, active FROM form_relay_rules"
        if active_only:
            sql += " WHERE active = 1"
        sql += " ORDER BY id ASC"
        c.execute(sql)
        rows = c.fetchall()
        conn.close()
        return [
            {
                "id": r[0],
                "rule_name": r[1],
                "mode_scope": r[2],
                "trigger_keywords": r[3],
                "custom_subject": r[4],
                "auto_send": bool(r[5]),
                "active": bool(r[6]),
            }
            for r in rows
        ]

    def sync_rules(self, rules_list: List[Dict[str, Any]]) -> None:
        conn = self._get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM form_relay_rules")
        for r in rules_list:
            raw_name = r.get("rule_name")
            raw_kw = r.get("trigger_keywords")
            name = "" if raw_name is None or str(raw_name).lower() == "nan" else str(raw_name).strip()
            keywords = "" if raw_kw is None or str(raw_kw).lower() == "nan" else str(raw_kw).strip()
            if not name or not keywords:
                continue
            raw_scope = r.get("mode_scope")
            scope = "all" if raw_scope is None or str(raw_scope).lower() in ("", "nan", "none") else str(raw_scope).strip().lower()
            raw_subj = r.get("custom_subject")
            subj = "" if raw_subj is None or str(raw_subj).lower() in ("nan", "none") else str(raw_subj).strip()
            c.execute(
                """
                INSERT INTO form_relay_rules (rule_name, mode_scope, trigger_keywords, custom_subject, auto_send, active)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    name,
                    scope,
                    keywords,
                    subj,
                    1 if bool(r.get("auto_send", True)) else 0,
                    1 if bool(r.get("active", True)) else 0,
                ),
            )
        conn.commit()
        conn.close()

    def _log_dispatch(
        self,
        rule_name: str,
        mode_key: str,
        platform: str,
        sender_id: str,
        destination_email: str,
        message_excerpt: str,
        status: str,
    ) -> None:
        conn = self._get_conn()
        conn.execute(
            """
            INSERT INTO form_relay_logs
            (rule_name, mode_key, platform, sender_id, destination_email, message_excerpt, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rule_name,
                mode_key,
                platform,
                sender_id,
                destination_email,
                message_excerpt[:300],
                status,
            ),
        )
        conn.commit()
        conn.close()

    def get_recent_logs(self, limit: int = 30) -> List[Dict[str, Any]]:
        conn = self._get_conn()
        c = conn.cursor()
        c.execute(
            """
            SELECT id, rule_name, mode_key, platform, sender_id, destination_email, message_excerpt, status, timestamp
            FROM form_relay_logs ORDER BY id DESC LIMIT ?
            """,
            (limit,),
        )
        rows = c.fetchall()
        conn.close()
        return [
            {
                "id": r[0],
                "rule_name": r[1],
                "mode_key": r[2],
                "platform": r[3],
                "sender_id": r[4],
                "destination_email": r[5],
                "message_excerpt": r[6],
                "status": r[7],
                "timestamp": r[8],
            }
            for r in rows
        ]

    def match_condition(self, message_text: str, mode_key: str) -> Optional[Dict[str, Any]]:
        """
        Checks if `message_text` satisfies any active trigger rule for the current `mode_key`.
        """
        cfg = self.get_config()
        if not cfg.get("enabled"):
            return None
        if not cfg.get("destination_email") and not cfg.get("api_key_or_endpoint"):
            return None

        clean_msg = message_text.lower().strip()
        if not clean_msg:
            return None

        for rule in self.get_rules(active_only=True):
            scope = rule["mode_scope"].lower()
            if scope != "all" and scope != mode_key.lower():
                continue
            keywords = [k.strip().lower() for k in rule["trigger_keywords"].split(",") if k.strip()]
            for kw in keywords:
                if kw in clean_msg:
                    return rule
        return None

    def dispatch_form_submission(
        self,
        subject: str,
        sender_label: str,
        message_body: str,
        mode_key: str,
        platform: str,
        rule_name: str = "Manual / Direct",
    ) -> Tuple[bool, str]:
        """
        Sends the captured message via the configured free forms service:
          - formsubmit: https://formsubmit.co/ajax/<destination_email> (No signup required)
          - web3forms:  https://api.web3forms.com/submit (Uses free Web3Forms Access Key)
          - formspree:  https://formspree.io/f/<form_id_or_url> (Uses free Formspree endpoint)
        """
        cfg = self.get_config()
        provider = cfg.get("provider", "formsubmit")
        dest_email = cfg.get("destination_email", "")
        api_or_url = cfg.get("api_key_or_endpoint", "")
        prefix = cfg.get("default_subject_prefix", "[Aurora Form Relay]")
        full_subject = f"{prefix} {subject}".strip()
        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "Aurora-FormRelay/1.0",
        }

        try:
            if provider == "web3forms":
                if not api_or_url:
                    return False, "Web3Forms Access Key is missing in Form Relay settings."
                payload = {
                    "access_key": api_or_url,
                    "subject": full_subject,
                    "from_name": f"Aurora ({platform} • {mode_key})",
                    "message": (
                        f"Rule: {rule_name}\n"
                        f"Mode: {mode_key} | Platform: {platform}\n"
                        f"Sender: {sender_label}\n"
                        f"Timestamp: {now_utc}\n\n"
                        f"Message:\n{message_body}"
                    ),
                }
                if dest_email:
                    payload["email"] = dest_email
                resp = requests.post("https://api.web3forms.com/submit", json=payload, headers=headers, timeout=12)
                ok = resp.status_code in (200, 201) and resp.json().get("success", True)
                status_msg = f"Dispatched via Web3Forms ({resp.status_code})" if ok else f"Web3Forms error: {resp.text[:160]}"

            elif provider == "formspree":
                if not api_or_url:
                    return False, "Formspree Form ID or URL is missing in Form Relay settings."
                endpoint = api_or_url if api_or_url.startswith("http") else f"https://formspree.io/f/{api_or_url}"
                payload = {
                    "_subject": full_subject,
                    "rule": rule_name,
                    "mode": mode_key,
                    "platform": platform,
                    "sender": sender_label,
                    "timestamp": now_utc,
                    "message": message_body,
                }
                resp = requests.post(endpoint, json=payload, headers=headers, timeout=12)
                ok = resp.status_code in (200, 201)
                status_msg = f"Dispatched via Formspree ({resp.status_code})" if ok else f"Formspree error: {resp.text[:160]}"

            else:
                # Default: Formsubmit.co AJAX endpoint (zero signup required, direct to email)
                if not dest_email or "@" not in dest_email:
                    return False, "Valid Destination Email is required for Formsubmit.co."
                endpoint = f"https://formsubmit.co/ajax/{dest_email}"
                payload = {
                    "_subject": full_subject,
                    "_template": "table",
                    "_captcha": "false",
                    "Rule_Triggered": rule_name,
                    "Active_Mode": mode_key,
                    "Platform": platform,
                    "Sender": sender_label,
                    "Timestamp_UTC": now_utc,
                    "Message": message_body,
                }
                resp = requests.post(endpoint, json=payload, headers=headers, timeout=12)
                ok = resp.status_code in (200, 201)
                status_msg = (
                    f"Sent via Formsubmit.co to {dest_email}"
                    if ok
                    else f"Formsubmit.co notice ({resp.status_code}): {resp.text[:160]}"
                )

            self._log_dispatch(
                rule_name=rule_name,
                mode_key=mode_key,
                platform=platform,
                sender_id=sender_label,
                destination_email=dest_email or api_or_url,
                message_excerpt=message_body,
                status="SENT" if ok else f"FAILED: {status_msg}",
            )
            return ok, status_msg
        except Exception as exc:
            err_str = f"Relay network error: {exc}"
            self._log_dispatch(
                rule_name=rule_name,
                mode_key=mode_key,
                platform=platform,
                sender_id=sender_label,
                destination_email=dest_email or api_or_url,
                message_excerpt=message_body,
                status=f"ERROR: {err_str}",
            )
            return False, err_str

    def evaluate_and_relay(
        self,
        message_text: str,
        mode_key: str,
        platform: str,
        sender_label: str,
    ) -> Optional[str]:
        """
        Checks if the incoming message matches a configured condition and sends it automatically.
        Returns a concise status note if triggered, or None otherwise.
        """
        matched_rule = self.match_condition(message_text, mode_key)
        if not matched_rule:
            return None

        subject = matched_rule.get("custom_subject") or matched_rule["rule_name"]
        ok, status_msg = self.dispatch_form_submission(
            subject=subject,
            sender_label=sender_label,
            message_body=message_text,
            mode_key=mode_key,
            platform=platform,
            rule_name=matched_rule["rule_name"],
        )
        if ok:
            return f"📨 Form Relay triggered (`{matched_rule['rule_name']}`): {status_msg}"
        return f"⚠️ Form Relay matched (`{matched_rule['rule_name']}`) but could not deliver: {status_msg}"

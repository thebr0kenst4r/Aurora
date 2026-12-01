"""
modes/gaming/guide_maker.py
Gaming Mode HTML Guide Maker:
  - Generates rich, styled dark-cosmic King of Avalon HTML guides (AI-assisted or from templates/archives)
  - Renders live embedded <iframe> preview
  - Provides interactive WYSIWYG visual editing (contentEditable + formatting toolbar) AND raw HTML editing
  - Supports downloading standalone .html files
  - Saves directly to GitHub repository (guides/<slug>.html on main) via engine.upgrader.gh or db.vault
  - Saves dated + latest backups directly to Cloudflare R2 (guides/YYYY/MM/DD/<slug>.html)
"""

import re
import base64
from datetime import datetime, timezone
from typing import Any, Tuple
import requests
import streamlit as st
import streamlit.components.v1 as components


DEFAULT_KOA_GUIDE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>King of Avalon — Tactical Field Guide</title>
  <style>
    body {
      margin: 0;
      padding: 24px;
      background: radial-gradient(circle at top, #132347 0%, #090e1c 100%);
      color: #eef3ff;
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      line-height: 1.6;
    }
    .guide-shell {
      max-width: 860px;
      margin: 0 auto;
      background: rgba(16, 26, 52, 0.92);
      border: 1px solid rgba(110, 168, 254, 0.35);
      border-radius: 14px;
      padding: 28px;
      box-shadow: 0 12px 36px rgba(0, 0, 0, 0.45);
    }
    .badge {
      display: inline-block;
      background: rgba(56, 189, 248, 0.16);
      color: #7dd3fc;
      border: 1px solid rgba(125, 211, 252, 0.4);
      border-radius: 999px;
      padding: 4px 12px;
      font-size: 12px;
      letter-spacing: 0.06em;
      text-transform: uppercase;
    }
    h1 {
      margin: 12px 0 6px;
      color: #ffffff;
      font-size: 28px;
    }
    .subtitle {
      color: #a5b4fc;
      margin-bottom: 20px;
      font-size: 14px;
    }
    h2 {
      color: #7dd3fc;
      border-bottom: 1px solid rgba(125, 211, 252, 0.25);
      padding-bottom: 6px;
      margin-top: 24px;
    }
    .callout {
      background: rgba(30, 58, 138, 0.35);
      border-left: 4px solid #38bdf8;
      padding: 12px 16px;
      border-radius: 8px;
      margin: 16px 0;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 16px 0;
      font-size: 14px;
    }
    th, td {
      border: 1px solid rgba(148, 163, 184, 0.25);
      padding: 10px 12px;
      text-align: left;
    }
    th {
      background: rgba(30, 64, 175, 0.45);
      color: #e0f2fe;
    }
    .footer {
      margin-top: 28px;
      padding-top: 12px;
      border-top: 1px solid rgba(148, 163, 184, 0.2);
      font-size: 12px;
      color: #94a3b8;
      text-align: right;
    }
  </style>
</head>
<body>
  <div class="guide-shell">
    <span class="badge">✨ The Broken Star • Sovereign Tactical Archive</span>
    <h1>King of Avalon — Fae Season &amp; March Synergy Guide</h1>
    <div class="subtitle">Compiled by Aerith &amp; Aurora • Verified Alliance Field Doctrine</div>

    <div class="callout">
      <strong>Core Rule:</strong> Never march with an unprotected backline. Anchor every rally with 45–50% Infantry sponge before scaling Cavalry flank burst and Bowmen sustained DPS.
    </div>

    <h2>1. Standard Combat March Ratios</h2>
    <table>
      <thead>
        <tr>
          <th>Troop Class</th>
          <th>Recommended Share</th>
          <th>Tactical Role</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Infantry</strong></td>
          <td>45% – 50%</td>
          <td>Frontline damage absorption &amp; defensive shield</td>
        </tr>
        <tr>
          <td><strong>Cavalry</strong></td>
          <td>25% – 30%</td>
          <td>Flank burst &amp; backline disruption</td>
        </tr>
        <tr>
          <td><strong>Bowmen</strong></td>
          <td>25% – 30%</td>
          <td>Sustained ranged DPS behind intact Infantry</td>
        </tr>
      </tbody>
    </table>

    <h2>2. Event Hoarding &amp; Point Multipliers</h2>
    <ul>
      <li><strong>Frost Drake &amp; Gold Events:</strong> Hold Dragon Flames, Intensifiers, and Essences until alliance rally multipliers align.</li>
      <li><strong>Fae Sanctums:</strong> Secure seasonal buffs early and prioritize gathering/economy nodes before late-stage militarization.</li>
    </ul>

    <div class="footer">Aurora Tactical Core • The Broken Star</div>
  </div>
</body>
</html>
"""


def _slugify(title: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "-", title.strip().lower()).strip("-")
    return clean[:64] or "koa-tactical-guide"


def _commit_html_to_github(gh_client: Any, repo_path: str, html_text: str, commit_msg: str) -> Tuple[bool, str]:
    """
    Commits `html_text` directly to the configured GitHub repository's main branch
    using the GitHub Contents REST API.
    """
    if not gh_client or not getattr(gh_client, "is_configured", False):
        return False, "GITHUB_TOKEN / GITHUB_REPO is not configured in Secrets."

    repo = gh_client.repo
    branch = getattr(gh_client, "default_branch", "main") or "main"
    api_url = f"https://api.github.com/repos/{repo}/contents/{repo_path}"
    headers = {
        "Authorization": f"Bearer {gh_client.token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    sha = None
    try:
        get_resp = requests.get(api_url, params={"ref": branch}, headers=headers, timeout=12)
        if get_resp.status_code == 200:
            sha = get_resp.json().get("sha")
    except Exception:
        pass

    payload = {
        "message": commit_msg,
        "content": base64.b64encode(html_text.encode("utf-8")).decode("ascii"),
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha

    try:
        put_resp = requests.put(api_url, json=payload, headers=headers, timeout=15)
        if put_resp.status_code in (200, 201):
            html_url = put_resp.json().get("content", {}).get("html_url", f"https://github.com/{repo}/blob/{branch}/{repo_path}")
            return True, f"Saved to GitHub `{repo}/{repo_path}` ({html_url})"
        return False, f"GitHub API ({put_resp.status_code}): {put_resp.text[:220]}"
    except Exception as exc:
        return False, f"GitHub commit error: {exc}"


def _backup_html_to_r2(r2_client: Any, slug: str, html_text: str) -> Tuple[bool, str]:
    """
    Uploads both a dated archive copy (`guides/YYYY/MM/DD/<slug>.html`) and
    latest copy (`guides/latest/<slug>.html`) to Cloudflare R2.
    """
    if not r2_client or not getattr(r2_client, "is_configured", False):
        return False, "Cloudflare R2 is not configured in Secrets yet."

    raw_bytes = html_text.encode("utf-8")
    now = datetime.now(timezone.utc)
    dated_key = f"guides/{now.strftime('%Y/%m/%d')}/{slug}.html"
    latest_key = f"guides/latest/{slug}.html"

    try:
        if hasattr(r2_client, "upload_bytes"):
            ok1, msg1 = r2_client.upload_bytes(dated_key, raw_bytes, content_type="text/html; charset=utf-8")
            r2_client.upload_bytes(latest_key, raw_bytes, content_type="text/html; charset=utf-8")
            return ok1, f"R2 Backup Complete: `{dated_key}` & `{latest_key}`"
        elif hasattr(r2_client, "client") and hasattr(r2_client, "bucket"):
            for key in (dated_key, latest_key):
                r2_client.client.put_object(
                    Bucket=r2_client.bucket,
                    Key=key,
                    Body=raw_bytes,
                    ContentType="text/html; charset=utf-8",
                )
            return True, f"R2 Backup Complete: `{dated_key}` & `{latest_key}`"
        return False, "R2 client upload method unavailable."
    except Exception as exc:
        return False, f"R2 backup error: {exc}"


def render_guide_maker_studio(db: Any, engine: Any) -> None:
    st.header("📜 Sovereign HTML Guide Maker & WYSIWYG Studio")
    st.caption(
        "Generate styled King of Avalon HTML guides, preview live in an embedded iframe, "
        "edit visually (WYSIWYG) or in raw HTML, download, commit to GitHub (`guides/`), and back up to Cloudflare R2."
    )

    if "guide_maker_html" not in st.session_state:
        st.session_state.guide_maker_html = DEFAULT_KOA_GUIDE_HTML
    if "guide_maker_title" not in st.session_state:
        st.session_state.guide_maker_title = "King of Avalon — Fae Season & March Synergy Guide"

    with st.container(border=True):
        st.subheader("1. Generate from Topic, Load from Strategy Archives, or Upload HTML")
        c1, c2 = st.columns([3, 1])
        guide_title = c1.text_input("Guide Title / Filename Base:", value=st.session_state.guide_maker_title, key="gm_title_in")
        st.session_state.guide_maker_title = guide_title
        slug = _slugify(guide_title)
        c2.text_input("Target File Slug:", value=f"{slug}.html", disabled=True, key="gm_slug_disp")

        gen_col1, gen_col2 = st.columns([3, 1])
        ai_topic = gen_col1.text_input(
            "AI Guide Prompt (describe the KoA season, event, hero, or mechanic):",
            placeholder="e.g., Create a complete Fae Season 20 Sanctum & Troop Ratio HTML guide with tables and tips",
            key="gm_ai_prompt",
        )
        gen_col2.write("")
        gen_col2.write("")
        if gen_col2.button("✨ Generate HTML Guide", width="stretch", key="gm_gen_btn"):
            if ai_topic.strip():
                with st.spinner("Synthesizing styled dark-cosmic HTML guide..."):
                    local_notes = db.query_local_docs(ai_topic) if db else ""
                    prompt = (
                        "Generate a complete, self-contained HTML5 document (including <!DOCTYPE html>, <style> with a sleek "
                        "dark-cosmic royal blue/gold gaming theme, responsive tables, callout boxes, and clear headings) "
                        f"for this King of Avalon guide topic: '{ai_topic.strip()}'.\n"
                        f"{local_notes}\n"
                        "Return ONLY valid HTML code without markdown fences."
                    )
                    raw_out = engine.call_gemini_sync(prompt_payload=prompt, history_messages=[], memory_context="")
                    cleaned_html = re.sub(r"^```(?:html)?\s*|\s*```$", "", raw_out.strip(), flags=re.IGNORECASE)
                    if "<html" in cleaned_html.lower() or "<div" in cleaned_html.lower():
                        st.session_state.guide_maker_html = cleaned_html
                        st.success("Generated new HTML guide!")
                        st.rerun()
                    else:
                        st.warning("Model did not return full HTML; try refining the topic prompt.")
            else:
                st.warning("Enter a topic prompt first.")

        col_arch, col_up = st.columns(2)
        with col_arch:
            docs = db.get_all_strategy_docs() if db else []
            if docs:
                doc_labels = ["(Load a verified record from Strategy Archives...)"] + [f"{d['topic']} [{d['keyword']}]" for d in docs]
                chosen_doc = st.selectbox("Wrap Archive Record into HTML:", doc_labels, key="gm_arch_sel")
                if chosen_doc != doc_labels[0] and st.button("📥 Load Archive Record into HTML", key="gm_load_arch_btn"):
                    matched = next((d for d in docs if f"{d['topic']} [{d['keyword']}]" == chosen_doc), None)
                    if matched:
                        st.session_state.guide_maker_title = matched["topic"]
                        st.session_state.guide_maker_html = DEFAULT_KOA_GUIDE_HTML.replace(
                            "King of Avalon — Fae Season &amp; March Synergy Guide",
                            matched["topic"],
                        ).replace(
                            "Never march with an unprotected backline. Anchor every rally with 45–50% Infantry sponge before scaling Cavalry flank burst and Bowmen sustained DPS.",
                            matched["content"].replace("\n", "<br/>"),
                        )
                        st.rerun()

        with col_up:
            up_html = st.file_uploader("Or upload an existing `.html` guide:", type=["html", "htm"], key="gm_upload_html")
            if up_html is not None and st.button("📂 Load Uploaded HTML", key="gm_load_up_btn"):
                st.session_state.guide_maker_html = up_html.getvalue().decode("utf-8", errors="replace")
                st.session_state.guide_maker_title = up_html.name.rsplit(".", 1)[0]
                st.rerun()

    st.divider()
    tab_preview, tab_wysiwyg, tab_raw = st.tabs([
        "🖼️ Live Iframe Preview",
        "✍️ WYSIWYG Visual Editor",
        "💻 Raw HTML Source Editor",
    ])

    with tab_preview:
        st.caption(f"Live Embedded Iframe Render — `{slug}.html`")
        components.html(st.session_state.guide_maker_html, height=640, scrolling=True)

    with tab_wysiwyg:
        st.caption(
            "Click anywhere inside the visual canvas below to type, edit headings, tables, or bullet points directly. "
            "Use the toolbar to format text, then click **Export Edited HTML Below** and paste/apply below (or use the Raw HTML tab)."
        )
        escaped_json_html = (
            st.session_state.guide_maker_html
            .replace("\\", "\\\\")
            .replace("`", "\\`")
            .replace("${", "\\${")
        )
        wysiwyg_widget = f"""
        <div style="font-family: sans-serif; background: #0f172a; padding: 10px; border-radius: 10px; border: 1px solid #334155;">
          <div style="display:flex; flex-wrap:wrap; gap:6px; margin-bottom:10px; padding-bottom:8px; border-bottom:1px solid #334155;">
            <button type="button" onclick="execCmd('bold')" style="padding:5px 10px; cursor:pointer;"><b>B</b></button>
            <button type="button" onclick="execCmd('italic')" style="padding:5px 10px; cursor:pointer;"><i>I</i></button>
            <button type="button" onclick="execCmd('underline')" style="padding:5px 10px; cursor:pointer;"><u>U</u></button>
            <button type="button" onclick="execCmd('formatBlock', 'H2')" style="padding:5px 10px; cursor:pointer;">H2</button>
            <button type="button" onclick="execCmd('formatBlock', 'H3')" style="padding:5px 10px; cursor:pointer;">H3</button>
            <button type="button" onclick="execCmd('insertUnorderedList')" style="padding:5px 10px; cursor:pointer;">• List</button>
            <button type="button" onclick="insertCallout()" style="padding:5px 10px; cursor:pointer;">+ Callout Box</button>
            <button type="button" onclick="syncOutput()" style="padding:5px 12px; background:#2563eb; color:#fff; border:none; border-radius:4px; cursor:pointer; font-weight:bold;">
              📋 Export Edited HTML Below
            </button>
          </div>
          <iframe id="wysiwygFrame" style="width:100%; height:480px; border:1px solid #475569; border-radius:8px; background:#090e1c;"></iframe>
          <textarea id="exportedHtmlBox" placeholder="Click 'Export Edited HTML Below' after making visual edits, then copy into the Apply box below..." style="width:100%; height:90px; margin-top:8px; background:#020617; color:#93c5fd; border:1px solid #334155; border-radius:6px; padding:8px; font-family:monospace; font-size:12px;"></textarea>
        </div>
        <script>
          const frame = document.getElementById('wysiwygFrame');
          const initialHtml = `{escaped_json_html}`;
          frame.onload = function() {{
            try {{
              frame.contentDocument.designMode = "on";
            }} catch (e) {{}}
          }};
          frame.srcdoc = initialHtml;

          function execCmd(cmd, val = null) {{
            frame.contentWindow.focus();
            frame.contentDocument.execCommand(cmd, false, val);
          }}

          function insertCallout() {{
            const html = '<div class="callout"><strong>Tactical Note:</strong> Edit this callout text...</div>';
            execCmd('insertHTML', html);
          }}

          function syncOutput() {{
            const doc = frame.contentDocument;
            const fullHtml = "<!DOCTYPE html>\\n" + doc.documentElement.outerHTML;
            const box = document.getElementById('exportedHtmlBox');
            box.value = fullHtml;
            box.select();
            try {{ document.execCommand('copy'); }} catch (e) {{}}
          }}
        </script>
        """
        components.html(wysiwyg_widget, height=660, scrolling=False)

        pasted_visual = st.text_area(
            "Paste Exported WYSIWYG HTML here to commit it to the guide state:",
            height=90,
            key="gm_wysiwyg_paste",
        )
        if st.button("✅ Apply WYSIWYG Edits to Guide", width="stretch", key="gm_apply_wysiwyg_btn"):
            if pasted_visual.strip():
                st.session_state.guide_maker_html = pasted_visual.strip()
                st.success("Visual edits applied!")
                st.rerun()

    with tab_raw:
        edited_raw = st.text_area(
            "Edit Full HTML Source:",
            value=st.session_state.guide_maker_html,
            height=480,
            key="gm_raw_html_editor",
        )
        if st.button("💾 Update Preview from Raw HTML", width="stretch", key="gm_save_raw_btn"):
            st.session_state.guide_maker_html = edited_raw
            st.success("Updated HTML preview!")
            st.rerun()

    st.divider()
    st.subheader("2. Download, Save to GitHub Repository & Back Up to Cloudflare R2")
    col_dl, col_gh, col_r2 = st.columns(3)

    with col_dl:
        st.download_button(
            label=f"⬇️ Download {slug}.html",
            data=st.session_state.guide_maker_html.encode("utf-8"),
            file_name=f"{slug}.html",
            mime="text/html",
            key="gm_download_html_btn",
            width="stretch",
        )

    with col_gh:
        if st.button("🐙 Save to GitHub Repo (`guides/`)", width="stretch", key="gm_save_gh_btn"):
            with st.spinner(f"Committing guides/{slug}.html to GitHub..."):
                gh_client = getattr(engine.upgrader, "gh", None) if engine and hasattr(engine, "upgrader") else None
                if not gh_client or not getattr(gh_client, "is_configured", False):
                    gh_client = getattr(db, "vault", None) if db else None
                ok_gh, msg_gh = _commit_html_to_github(
                    gh_client,
                    f"guides/{slug}.html",
                    st.session_state.guide_maker_html,
                    f"[Guide Maker] Publish {slug}.html",
                )
                if ok_gh:
                    st.success(msg_gh)
                else:
                    st.error(msg_gh)

    with col_r2:
        if st.button("🪣 Save Backup in Cloudflare R2", width="stretch", key="gm_save_r2_btn"):
            with st.spinner("Backing up HTML guide to Cloudflare R2..."):
                r2_client = getattr(db, "r2", None) if db else None
                ok_r2, msg_r2 = _backup_html_to_r2(
                    r2_client,
                    slug,
                    st.session_state.guide_maker_html,
                )
                if ok_r2:
                    st.success(msg_r2)
                else:
                    st.error(msg_r2)

"""
modes/coding/code_sandbox.py
Interactive Python AST Syntax & Security Inspector, JSON/Regex Tester,
and Modular Architecture Boilerplate Generator for Coding Mode.
"""

import ast
import json
import re
import streamlit as st


def render_code_sandbox() -> None:
    tab_ast, tab_regex, tab_json = st.tabs([
        "🐍 Python AST & Security Inspector",
        "🔎 Live Regex Tester",
        "📐 JSON Formatter & Validator",
    ])

    with tab_ast:
        st.subheader("Instant Python Syntax, Structure & Safety Audit")
        sample_code = st.text_area(
            "Paste Python code to inspect AST structure, functions, imports, and syntax errors:",
            value='def calculate_synergy(base: float, multiplier: float = 1.25) -> float:\n    return round(base * multiplier, 2)\n',
            height=180,
            key="coding_ast_input",
        )
        if st.button("🔍 Analyze Python AST", width="stretch", key="coding_ast_btn"):
            try:
                tree = ast.parse(sample_code)
                funcs = [n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
                classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
                imports = []
                for n in ast.walk(tree):
                    if isinstance(n, ast.Import):
                        imports.extend(alias.name for alias in n.names)
                    elif isinstance(n, ast.ImportFrom) and n.module:
                        imports.append(n.module)

                risky_calls = []
                for n in ast.walk(tree):
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("eval", "exec", "compile"):
                        risky_calls.append(n.func.id)

                st.success("✅ Syntax Valid (Zero AST parse errors).")
                c1, c2, c3 = st.columns(3)
                c1.metric("Functions", len(funcs))
                c2.metric("Classes", len(classes))
                c3.metric("Imports", len(imports))
                if funcs:
                    st.write("**Functions:**", ", ".join(f"`{f}()`" for f in funcs))
                if classes:
                    st.write("**Classes:**", ", ".join(f"`{c}`" for c in classes))
                if risky_calls:
                    st.warning(f"⚠️ Dynamic execution calls detected: `{', '.join(set(risky_calls))}`")
            except SyntaxError as syn_err:
                st.error(f"❌ SyntaxError on line {syn_err.lineno}, offset {syn_err.offset}: {syn_err.msg}")

    with tab_regex:
        st.subheader("Regular Expression Matcher")
        pattern = st.text_input("Regex Pattern:", value=r"(?P<protocol>https?)://(?P<host>[a-zA-Z0-9.-]+)", key="coding_rx_pat")
        test_str = st.text_area("Test Text:", value="Deploy live at https://aurora.trycloudflare.com or http://127.0.0.1:2049", height=100, key="coding_rx_txt")
        if st.button("⚡ Test Regex", width="stretch", key="coding_rx_btn"):
            try:
                matches = list(re.finditer(pattern, test_str))
                st.info(f"Found **{len(matches)}** match(es).")
                for idx, m in enumerate(matches, 1):
                    st.code(f"Match {idx}: {m.group(0)} | Groups: {m.groupdict() or m.groups()}", language="text")
            except re.error as rx_err:
                st.error(f"Invalid Regex: {rx_err}")

    with tab_json:
        st.subheader("JSON Pretty-Printer & Validator")
        raw_json = st.text_area("Paste JSON payload:", value='{"mode":"coding","status":"active","features":["AST","CI/CD","R2"]}', height=130, key="coding_json_in")
        if st.button("✨ Format & Validate JSON", width="stretch", key="coding_json_btn"):
            try:
                parsed = json.loads(raw_json)
                st.success("✅ Valid JSON")
                st.code(json.dumps(parsed, indent=2), language="json")
            except json.JSONDecodeError as j_err:
                st.error(f"❌ JSON Decode Error at line {j_err.lineno}, col {j_err.colno}: {j_err.msg}")

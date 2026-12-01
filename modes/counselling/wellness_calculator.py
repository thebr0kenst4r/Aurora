"""
modes/counselling/wellness_calculator.py
Interactive Guided Reflection Journal, Mood/Stress Triage, and Grounding Pacer
for the Counselling & Wellness mode.
"""

from datetime import datetime, timezone
import streamlit as st


def render_wellness_calculator() -> None:
    tab_checkin, tab_grounding, tab_reframe = st.tabs([
        "🧭 Emotional & Energy Check-In",
        "🌬️ 4-7-8 & Box Breathing Pacer",
        "🪞 Cognitive Reframe Worksheet",
    ])

    with tab_checkin:
        st.subheader("Daily Emotional & Nervous System Check-In")
        c1, c2, c3 = st.columns(3)
        stress_lvl = c1.slider("Current Stress / Tension (1–10):", 1, 10, 4, key="coun_stress")
        energy_lvl = c2.slider("Mental & Physical Energy (1–10):", 1, 10, 6, key="coun_energy")
        clarity_lvl = c3.slider("Emotional Clarity (1–10):", 1, 10, 6, key="coun_clarity")

        primary_feeling = st.selectbox(
            "Closest Present Emotion:",
            [
                "Grounded / Calm",
                "Overwhelmed / Scattered",
                "Anxious / Restless",
                "Fatigued / Burned Out",
                "Frustrated / Tense",
                "Sad / Heavy",
                "Hopeful / Reflective",
            ],
            key="coun_feeling",
        )
        journal_note = st.text_area(
            "What is weighing on your mind or giving you strength right now?",
            height=110,
            key="coun_journal_input",
        )

        if st.button("✨ Generate Grounding Reflection & Triage Plan", width="stretch", key="coun_triage_btn"):
            if stress_lvl >= 8:
                st.warning(
                    "**High Activation Detected:** Before problem-solving, lower physiological arousal first. "
                    "Step away from screens for 3 minutes, unclench your jaw/shoulders, and complete 4 cycles of 4-7-8 breathing."
                )
            elif energy_lvl <= 3:
                st.info(
                    "**Low Battery State:** Prioritize gentle restoration over productivity. Drink water, eat something nourishing, "
                    "and pick only **one** non-negotiable priority for today."
                )
            else:
                st.success(
                    f"**Balanced Check-In ({primary_feeling}):** Stress `{stress_lvl}/10` • Energy `{energy_lvl}/10` • Clarity `{clarity_lvl}/10`. "
                    "You are in a strong window for reflective journaling or constructive conversation."
                )

            if journal_note.strip():
                if "wellness_entries" not in st.session_state:
                    st.session_state.wellness_entries = []
                st.session_state.wellness_entries.insert(0, {
                    "time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                    "feeling": primary_feeling,
                    "stress": stress_lvl,
                    "energy": energy_lvl,
                    "note": journal_note.strip(),
                })

        if st.session_state.get("wellness_entries"):
            st.divider()
            st.caption("Session Reflection Log (Local to current browser session):")
            for entry in st.session_state.wellness_entries[:5]:
                with st.container(border=True):
                    st.markdown(f"**{entry['feeling']}** — Stress `{entry['stress']}/10` | Energy `{entry['energy']}/10` • *{entry['time']}*")
                    st.write(entry["note"])

    with tab_grounding:
        st.subheader("Somatic & Sensory Grounding Protocols")
        protocol = st.radio(
            "Choose a Grounding Technique:",
            [
                "5-4-3-2-1 Sensory Anchor (For Racing Thoughts)",
                "Box Breathing 4-4-4-4 (For Acute Stress)",
                "4-7-8 Parasympathetic Reset (For Sleep & Deep Calm)",
            ],
            key="coun_protocol_radio",
        )
        if "5-4-3-2-1" in protocol:
            st.markdown(
                """
                - **5 Things You Can See:** Name five distinct shapes, colors, or shadows in your room.
                - **4 Things You Can Physically Feel:** Feet on the floor, fabric of your shirt, temperature of the air.
                - **3 Things You Can Hear:** Distant hums, your own breath, ambient room sounds.
                - **2 Things You Can Smell:** Coffee, fresh air, soap, or neutral room scent.
                - **1 Thing You Can Taste:** A sip of water or a calming intention for the next hour.
                """
            )
        elif "Box Breathing" in protocol:
            st.markdown(
                """
                1. **Inhale** smoothly through your nose for **4 seconds**.
                2. **Hold** gently at the top for **4 seconds**.
                3. **Exhale** steadily through your mouth for **4 seconds**.
                4. **Pause** empty for **4 seconds**.
                *Repeat for 4 full cycles to steady heart-rate variability.*
                """
            )
        else:
            st.markdown(
                """
                1. **Inhale** quietly through your nose for **4 seconds**.
                2. **Hold** the breath comfortably for **7 seconds**.
                3. **Exhale** completely with a soft whoosh for **8 seconds**.
                *The extended 8-second exhale activates the vagus nerve and slows adrenaline.*
                """
            )

    with tab_reframe:
        st.subheader("CBT Thought-Record & Compassionate Reframe")
        automatic_thought = st.text_input("1. Unhelpful or Heavy Thought:", placeholder="e.g., If I don't finish everything today, I've failed.")
        evidence_against = st.text_input("2. Objective Evidence & Context:", placeholder="e.g., I've handled heavy weeks before and rest improves tomorrow's focus.")
        compassionate_view = st.text_input("3. Balanced, Compassionate Reframe:", placeholder="e.g., Doing what I sustainably can today is enough.")
        if st.button("🪞 Anchor Balanced Perspective", width="stretch", key="coun_reframe_btn"):
            if automatic_thought and compassionate_view:
                st.success(f"**Reframed Perspective:** {compassionate_view}")
                if evidence_against:
                    st.caption(f"Grounded in: {evidence_against}")
            else:
                st.info("Fill in the thought and your balanced reframe above.")

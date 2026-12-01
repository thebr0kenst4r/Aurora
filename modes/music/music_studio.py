"""
modes/music/music_studio.py
Dedicated Music Mode interactive player, catalog showcase, instant MP3/MP4 search deck,
and Trance BPM / Delay / Camelot Harmonic Mixing Studio for webpage embedding.
"""

import streamlit as st
from capabilities import search_songs_hybrid, convert_track_to_media_bytes


CAMELOT_WHEEL = {
    "1A (Ab Minor)": ["1A", "12A", "2A", "1B"],
    "2A (Eb Minor)": ["2A", "1A", "3A", "2B"],
    "3A (Bb Minor)": ["3A", "2A", "4A", "3B"],
    "4A (F Minor)": ["4A", "3A", "5A", "4B"],
    "5A (C Minor)": ["5A", "4A", "6A", "5B"],
    "6A (G Minor)": ["6A", "5A", "7A", "6B"],
    "7A (D Minor)": ["7A", "6A", "8A", "7B"],
    "8A (A Minor)": ["8A", "7A", "9A", "8B"],
    "9A (E Minor)": ["9A", "8A", "10A", "9B"],
    "10A (B Minor)": ["10A", "9A", "11A", "10B"],
    "11A (F# Minor)": ["11A", "10A", "12A", "11B"],
    "12A (Db Minor)": ["12A", "11A", "1A", "12B"],
}


def render_music_studio() -> None:
    tab_deck, tab_showcase, tab_bpm = st.tabs([
        "🎧 Instant Track Search & MP3/MP4 Deck",
        "🌌 The Broken Star Featured Releases",
        "🎛️ Trance BPM, Delay & Harmonic Key Studio",
    ])

    with tab_deck:
        st.subheader("Search Full Tracks & Convert On-Demand (192 kbps MP3 / MP4)")
        col_q, col_sc, col_btn = st.columns([4, 1.5, 1.5])
        q = col_q.text_input(
            "Search artist, track title, or paste YouTube / SoundCloud URL:",
            placeholder="e.g., The Broken Star Love & Hate",
            key="music_mode_deck_query",
        )
        inc_sc = col_sc.checkbox("Include SoundCloud", value=False, key="music_mode_sc_chk")
        st.write("")
        if col_btn.button("🔍 Search", width="stretch", key="music_mode_search_btn") and q.strip():
            with st.spinner("Searching tracks..."):
                st.session_state.music_mode_results = search_songs_hybrid(
                    q.strip(),
                    limit=6,
                    include_soundcloud=inc_sc,
                )

        results = st.session_state.get("music_mode_results", [])
        if results:
            for idx, track in enumerate(results):
                tid = str(track.get("track_id", f"mm_{idx}"))
                link_url = track.get("webpage_url") or track.get("audio_url", "")
                bitrate = track.get("bitrate", "192 kbps")
                dur = track.get("duration_str", "n/a")
                platform = track.get("platform", "YouTube")

                with st.container(border=True):
                    c_img, c_meta = st.columns([1, 5])
                    with c_img:
                        if track.get("artwork"):
                            st.image(track["artwork"], width=72)
                    with c_meta:
                        st.markdown(f"**{track['title']}** — {track['artist']}")
                        st.caption(f"Source: {platform} • Duration: {dur} • {bitrate}")

                    if track.get("is_video") and link_url:
                        try:
                            st.video(link_url)
                        except Exception:
                            pass

                    b1, b2, b3 = st.columns(3)
                    b1.link_button("🔗 Open Source", link_url, width="stretch")

                    if b2.button(f"🎵 Prepare MP3 ({bitrate})", key=f"mm_mp3_{idx}_{tid}", width="stretch"):
                        with st.spinner(f"Encoding {bitrate} MP3..."):
                            try:
                                st.session_state.converted_mp3s[tid] = convert_track_to_media_bytes(
                                    track, output_format="mp3", bitrate=bitrate
                                )
                                st.rerun()
                            except Exception as e:
                                st.error(f"MP3 error: {e}")

                    if track.get("is_video"):
                        if b3.button("🎬 Prepare MP4", key=f"mm_mp4_{idx}_{tid}", width="stretch"):
                            with st.spinner("Downloading MP4..."):
                                try:
                                    st.session_state.converted_mp4s[tid] = convert_track_to_media_bytes(
                                        track, output_format="mp4"
                                    )
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"MP4 error: {e}")

                    if tid in st.session_state.get("converted_mp3s", {}):
                        mp3_bytes = st.session_state.converted_mp3s[tid]
                        st.audio(mp3_bytes, format="audio/mpeg")
                        st.download_button(
                            "⬇️ Download MP3",
                            data=mp3_bytes,
                            file_name=track.get("mp3_filename", "track.mp3"),
                            mime="audio/mpeg",
                            key=f"mm_dl_mp3_{idx}_{tid}",
                            width="stretch",
                        )

                    if tid in st.session_state.get("converted_mp4s", {}):
                        mp4_bytes = st.session_state.converted_mp4s[tid]
                        st.download_button(
                            "⬇️ Download MP4",
                            data=mp4_bytes,
                            file_name=track.get("mp4_filename", "video.mp4"),
                            mime="video/mp4",
                            key=f"mm_dl_mp4_{idx}_{tid}",
                            width="stretch",
                        )

    with tab_showcase:
        st.subheader("🌌 Featured Transmissions — The Broken Star")
        st.caption("Official releases & cosmic trance productions by Aerith (The Broken Star).")
        featured_videos = [
            ("BROKEN STAR – LOVE & HATE | OFFICIAL MUSIC VIDEO", "https://www.youtube.com/watch?v=pwCoPNv_0fM"),
            ("The Broken Star, Stellar Frontier - Solar Prominence (High energy)", "https://www.youtube.com/watch?v=1t7hFjcfJ6g"),
            ("The Broken Star - Chapter VII: Is This The End of AI?", "https://www.youtube.com/watch?v=5NYGNzIIVd8"),
        ]
        for title, url in featured_videos:
            with st.expander(f"🎶 **{title}**", expanded=False):
                st.video(url)
                st.link_button("Watch on YouTube", url)

    with tab_bpm:
        st.subheader("Trance Tempo, Delay Timing & Harmonic Key Calculator")
        c1, c2 = st.columns(2)
        bpm = c1.number_input("Track BPM:", min_value=60.0, max_value=220.0, value=138.0, step=1.0, key="mm_bpm")
        camelot = c2.selectbox("Current Track Key (Camelot):", list(CAMELOT_WHEEL.keys()), index=7, key="mm_cam")

        quarter_ms = round(60000.0 / bpm, 2)
        eighth_ms = round(quarter_ms / 2.0, 2)
        dotted_eighth_ms = round(eighth_ms * 1.5, 2)
        sixteenth_ms = round(quarter_ms / 4.0, 2)
        bar_sec = round((60.0 / bpm) * 4.0, 3)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("1/4 Note Delay", f"{quarter_ms} ms")
        m2.metric("Dotted 1/8th", f"{dotted_eighth_ms} ms")
        m3.metric("1/16th Gate", f"{sixteenth_ms} ms")
        m4.metric("1 Bar (4/4)", f"{bar_sec} s")

        compat = ", ".join(CAMELOT_WHEEL.get(camelot, []))
        st.info(f"🎹 **Harmonic Mix-Compatible Keys:** `{compat}`")

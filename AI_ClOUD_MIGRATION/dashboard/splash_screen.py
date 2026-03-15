import time

import streamlit as st


def show_splash_screen() -> None:
    """
    Full-page splash that:
    - Shows a dark overlay with logo/title/tagline
    - Animates a progress bar over ~2.6 seconds
    - Fades out after ~3 seconds
    - Runs only once per session using st.session_state
    """
    if st.session_state.get("splash_shown", False):
        return

    # Mark as shown early so refreshes do not replay it
    st.session_state["splash_shown"] = True

    # Global styles for overlay and to hide default chrome while splash is active
    st.markdown(
        """
        <style>
        /* Hide Streamlit chrome while splash is visible */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}

        /* Full-page splash overlay */
        .splash-overlay {
            position: fixed;
            inset: 0;
            background: radial-gradient(circle at top, #1f2937 0%, #020617 55%, #000000 100%);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            z-index: 9999;
            color: #e5e7eb;
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            animation: splash-fade-out 3s ease-in-out forwards;
        }

        .splash-logo {
            width: 88px;
            height: 88px;
            border-radius: 24px;
            background: radial-gradient(circle at 20% 0%, #38bdf8, #4f46e5);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 40px;
            font-weight: 700;
            margin-bottom: 1.5rem;
            box-shadow:
                0 0 0 1px rgba(148, 163, 184, 0.2),
                0 24px 60px rgba(15, 23, 42, 0.8);
        }

        .splash-title {
            font-size: 32px;
            font-weight: 700;
            letter-spacing: -0.03em;
            margin-bottom: 0.5rem;
            text-align: center;
            display: inline-block;
            /* Breathe: gentle zoom in/out after letters land */
            animation: title-breathe 2.6s ease-in-out 1.8s infinite alternate;
        }

        .splash-title-row {
            display: inline-flex;
            justify-content: center;
            gap: 0.02em;
        }

        .splash-letter {
            display: inline-block;
            transform-origin: center bottom;
            transform: scale(2.2);
            /* Zoom In: slam down from 2.2x with slight overshoot */
            animation: letter-zoom-in 0.8s cubic-bezier(0.2, 0.9, 0.25, 1.2) forwards;
            animation-delay: calc(var(--i) * 45ms);
        }

        .splash-tagline {
            font-size: 16px;
            font-weight: 400;
            color: #9ca3af;
            text-align: center;
            max-width: 460px;
            line-height: 1.6;
            margin-bottom: 2rem;
        }

        .splash-tagline-words {
            display: inline-flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 0.35em;
        }

        .splash-word {
            display: inline-block;
            transform-origin: center center;
            transform: scale(0.1);
            opacity: 0;
            /* Zoom Out: grow from 0.1x up to 1x with overshoot */
            animation: word-zoom-out 0.9s cubic-bezier(0.18, 0.9, 0.3, 1.1) forwards;
            /* Start slightly after title begins so timing feels staggered */
            animation-delay: calc(0.35s + var(--i) * 55ms);
        }

        .splash-tag-accent {
            background: linear-gradient(90deg, #38bdf8, #a855f7);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
            animation: glow-pulse 2.4s ease-in-out infinite;
        }

        /* Keyframes */
        @keyframes splash-fade-out {
            0% { opacity: 1; }
            80% { opacity: 1; }
            100% { opacity: 0; visibility: hidden; }
        }

        @keyframes glow-pulse {
            0%, 100% { text-shadow: 0 0 12px rgba(56, 189, 248, 0.35); }
            50% { text-shadow: 0 0 22px rgba(168, 85, 247, 0.6); }
        }

        /* Per-letter Zoom In for title */
        @keyframes letter-zoom-in {
            0% {
                transform: scale(2.2);
            }
            70% {
                transform: scale(0.94);
            }
            100% {
                transform: scale(1.0);
            }
        }

        /* Per-word Zoom Out for tagline */
        @keyframes word-zoom-out {
            0% {
                transform: scale(0.1);
                opacity: 0;
            }
            70% {
                transform: scale(1.06);
                opacity: 1;
            }
            100% {
                transform: scale(1.0);
                opacity: 1;
            }
        }

        /* Title block breathe (subtle zoom in/out loop) */
        @keyframes title-breathe {
            0% {
                transform: scale(1.0);
            }
            50% {
                transform: scale(1.04);
            }
            100% {
                transform: scale(1.0);
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Render overlay + progress bar
    placeholder = st.empty()
    with placeholder.container():
        st.markdown(
            """
            <div class="splash-overlay">
              <div class="splash-logo">☁️</div>
              <div class="splash-title">
                <div class="splash-title-row">
                  <span class="splash-letter" style="--i:0">A</span>
                  <span class="splash-letter" style="--i:1">I</span>
                  <span class="splash-letter" style="--i:2">&nbsp;</span>
                  <span class="splash-letter" style="--i:3">C</span>
                  <span class="splash-letter" style="--i:4">l</span>
                  <span class="splash-letter" style="--i:5">o</span>
                  <span class="splash-letter" style="--i:6">u</span>
                  <span class="splash-letter" style="--i:7">d</span>
                  <span class="splash-letter" style="--i:8">&nbsp;</span>
                  <span class="splash-letter" style="--i:9">M</span>
                  <span class="splash-letter" style="--i:10">i</span>
                  <span class="splash-letter" style="--i:11">g</span>
                  <span class="splash-letter" style="--i:12">r</span>
                  <span class="splash-letter" style="--i:13">a</span>
                  <span class="splash-letter" style="--i:14">t</span>
                  <span class="splash-letter" style="--i:15">i</span>
                  <span class="splash-letter" style="--i:16">o</span>
                  <span class="splash-letter" style="--i:17">n</span>
                  <span class="splash-letter" style="--i:18">&nbsp;</span>
                  <span class="splash-letter" style="--i:19">P</span>
                  <span class="splash-letter" style="--i:20">l</span>
                  <span class="splash-letter" style="--i:21">a</span>
                  <span class="splash-letter" style="--i:22">n</span>
                  <span class="splash-letter" style="--i:23">n</span>
                  <span class="splash-letter" style="--i:24">e</span>
                  <span class="splash-letter" style="--i:25">r</span>
                </div>
              </div>
              <div class="splash-tagline">
                <div class="splash-tagline-words">
                  <span class="splash-word" style="--i:0">Orchestrating</span>
                  <span class="splash-word" style="--i:1"><span class="splash-tag-accent">risk-aware</span></span>
                  <span class="splash-word" style="--i:2">cloud</span>
                  <span class="splash-word" style="--i:3">journeys</span>
                  <span class="splash-word" style="--i:4">for</span>
                  <span class="splash-word" style="--i:5">your</span>
                  <span class="splash-word" style="--i:6">entire</span>
                  <span class="splash-word" style="--i:7">stack.</span>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        progress = st.progress(0)
        steps = 100
        total_seconds = 2.6
        delay = total_seconds / steps

        for i in range(steps + 1):
            progress.progress(i)
            time.sleep(delay)

    # Give the fade-out animation a brief moment to complete (~3s total)
    time.sleep(0.4)

    # Clear the placeholder so the main app can render unobstructed
    placeholder.empty()


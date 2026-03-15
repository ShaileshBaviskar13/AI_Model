import streamlit as st


def _init_theme_state() -> None:
    """Ensure dark_mode flag exists in session state."""
    if "dark_mode" not in st.session_state:
        # Default to dark on first load
        st.session_state["dark_mode"] = True


def _toggle_theme() -> None:
    """Flip dark_mode and rerun the app."""
    st.session_state["dark_mode"] = not st.session_state.get("dark_mode", True)
    # Support both modern and older Streamlit versions without changing behavior
    if hasattr(st, "rerun"):
        st.rerun()
    elif hasattr(st, "experimental_rerun"):
        st.experimental_rerun()


def plotly_template() -> str:
    """
    Return a Plotly template name matching the current theme.

    Usage:
        fig = px.bar(df, x="phase", y="count", template=plotly_template())
        st.plotly_chart(fig, use_container_width=True)
    """
    _init_theme_state()
    return "plotly_dark" if st.session_state["dark_mode"] else "plotly_white"


def apply_theme() -> None:
    """
    Apply dark/light theming and render a native Streamlit toggle button.

    - Uses st.session_state["dark_mode"] to track the current theme.
    - Renders a small button in the top-right of a narrow header row.
    - On click, flips the flag and calls st.experimental_rerun().
    - Styling uses pure CSS; no cross-frame JavaScript.
    """
    _init_theme_state()
    dark = st.session_state["dark_mode"]

    # Global CSS that adapts to the current theme.
    # This works together with .streamlit/config.toml where base="dark".
    if dark:
        bg = "#020617"
        bg_alt = "#020617"
        text = "#e5e7eb"
        card_border = "rgba(148, 163, 184, 0.35)"
    else:
        bg = "#f8fafc"
        bg_alt = "#ffffff"
        text = "#020617"
        card_border = "rgba(15, 23, 42, 0.12)"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {bg};
            color: {text};
        }}

        /* Optional: subtle card border tuning by theme */
        .theme-card {{
            border: 1px solid {card_border};
            border-radius: 0.75rem;
        }}

        /* Place the theme toggle in the top-right area */
        .theme-toggle-container button[kind="secondary"] {{
            border-radius: 999px;
            padding: 0.3rem 0.85rem;
            font-size: 0.78rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Render a slim header row with the toggle in the right column
    left, right = st.columns([0.8, 0.2])
    with right:
        # Wrap the native button in a container class so we can style it via CSS
        with st.container():
            st.markdown('<div class="theme-toggle-container">', unsafe_allow_html=True)
            label = "🌙 Dark mode" if not dark else "☀️ Light mode"
            if st.button(label, key="theme_toggle_button"):
                _toggle_theme()
            st.markdown("</div>", unsafe_allow_html=True)


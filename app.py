import hmac
import os

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def setting(name: str, default: str = "") -> str:
    environment_value = os.getenv(name)
    if environment_value is not None:
        return environment_value.strip()

    try:
        secret_value = st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        secret_value = None

    return str(secret_value if secret_value is not None else default).strip()


st.set_page_config(
    page_title="A birthday keepsake",
    page_icon="💌",
    layout="centered",
)

secret_code = setting("LOVE_LETTER_SECRET_CODE")
recipient_name = setting("LOVE_LETTER_RECIPIENT_NAME", "Rihanna") or "Rihanna"
shared_memory = setting("LOVE_LETTER_SHARED_MEMORY")
personal_line = setting("LOVE_LETTER_PERSONAL_LINE")
sign_off = setting("LOVE_LETTER_SIGN_OFF", "Broghline") or "Broghline"

st.session_state.setdefault("unlocked", False)
st.session_state.setdefault("unlock_error", "")


def check_unlock() -> None:
    entered = st.session_state.get("unlock_code", "").casefold().encode("utf-8")
    expected = (secret_code or "").casefold().encode("utf-8")

    if secret_code and hmac.compare_digest(entered, expected):
        st.session_state.unlocked = True
        st.session_state.unlock_code = ""
        st.session_state.unlock_error = ""
    else:
        st.session_state.unlock_error = "Wrong code. Try again ❤️"


if not st.session_state.unlocked:
    with st.container(border=True):
        st.image(
            "assets/tulip-keepsake.svg",
            alt="A small bouquet of tulips tucked into a birthday card",
            width="stretch",
        )
        st.title(
            f"A birthday keepsake for {recipient_name or 'you'}",
            text_alignment="center",
        )
        st.write(
            "A few little things, gathered here for a quiet moment."
        )
        st.caption("Open when alone")

        if not secret_code:
            st.warning(
                "Set `LOVE_LETTER_SECRET_CODE` in the app environment before "
                "sharing this keepsake."
            )

        with st.form("unlock_form"):
            st.text_input(
                "Secret code",
                placeholder="Enter our secret code",
                type="password",
                key="unlock_code",
            )
            st.form_submit_button(
                "Unlock your keepsake",
                type="primary",
                width="stretch",
                disabled=not secret_code,
                on_click=check_unlock,
            )

        if st.session_state.unlock_error:
            st.error(st.session_state.unlock_error)
else:
    st.title(
        f"Happy birthday, {recipient_name or 'my favorite person'}!",
        text_alignment="center",
    )
    st.markdown(
        "A few small things for a day that deserves to feel a little softer.",
        text_alignment="center",
    )

    page = st.segmented_control(
        "Choose a page",
        options=["Flowers", "The song", "The letter"],
        default="Flowers",
        required=True,
        key="keepsake_page",
    )

    if page == "Flowers":
        st.image(
            "assets/tulip-keepsake.svg",
            alt="A small bouquet of tulips tucked into a birthday card",
            width="stretch",
        )
        st.subheader("A little color for your day 🌷")
        st.markdown(
            "> “In you, I found my home. In your arms, I found my peace.”"
        )
    elif page == "The song":
        st.subheader("A song to stay with for a moment")
        st.write("Happy Birthday — Busy Signal")
        st.iframe(
            "https://open.spotify.com/embed/track/0nlERwr8m4Ks1RYYuTVm0C",
            height=152,
            alt="Spotify player for Happy Birthday by Busy Signal",
        )
        st.link_button(
            "Open in Spotify",
            "https://open.spotify.com/track/0nlERwr8m4Ks1RYYuTVm0C",
        )
    elif page == "The letter":
        st.subheader("A letter, from my heart 💌")
        st.write(f"Dear {recipient_name or 'you'},")
        st.write(
            "I hope today brings you a little of the warmth you give so freely. "
            "Thank you for the laughter, the quiet moments, and every small thing "
            "that makes an ordinary day feel like ours."
        )

        if shared_memory:
            st.write("One moment I keep close:")
            with st.container(border=True):
                st.write(shared_memory)

        if personal_line:
            st.write(personal_line)

        st.write("I’m so lucky it’s you.")
        st.write("Happy birthday.")
        st.write("Always, forever.")
        st.write(f"{sign_off} ❤️")

    st.space("medium")
    if st.button("Close this keepsake", icon=":material/lock:"):
        st.session_state.unlocked = False
        st.rerun()

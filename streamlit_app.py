import hmac
import json
import os
import time
from datetime import date
from urllib.parse import urlparse

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


DEFAULT_REASONS = [
    "You make ordinary days feel special.",
    "Your laugh is one of my favorite sounds.",
    "You make people feel welcome just by being yourself.",
    "You bring warmth wherever you go.",
]
LETTER_TEXT = (
    "I just wanted to take a moment to tell you how incredibly special you "
    "are to me. Every single day with you is a gift, and you bring so much "
    "joy, laughter, and warmth into my world. You make my heart smile in a "
    "way no one else can. Thank you for being exactly who you are. 💕"
)
ALLOWED_PLAYLIST_HOSTS = (
    "spotify.com",
    "youtube.com",
    "youtu.be",
    "music.apple.com",
)


def stream_letter(text: str):
    words = text.split()
    for start in range(0, len(words), 3):
        yield f"{' '.join(words[start : start + 3])} "
        time.sleep(0.03)


def reset_letter() -> None:
    st.session_state.letter_open = False
    st.session_state.letter_streamed = False
    st.session_state.letter_recipient = ""
    st.session_state.valentine_choice = None
    st.session_state.flow_step = 0
    if "love_level" in st.session_state:
        del st.session_state["love_level"]
    if "letter_layout" in st.session_state:
        del st.session_state["letter_layout"]


def begin_letter() -> None:
    recipient_name = st.session_state.get("recipient_name", "").strip()
    if recipient_name:
        st.session_state.letter_recipient = recipient_name
        st.session_state.letter_open = True
        st.session_state.letter_streamed = False
        st.session_state.flow_step = 1


def go_to_step(step: int) -> None:
    st.session_state.flow_step = step


def playlist_url_is_allowed(url: str) -> bool:
    parsed = urlparse(url)
    hostname = (parsed.hostname or "").lower()
    return parsed.scheme == "https" and any(
        hostname == domain or hostname.endswith(f".{domain}")
        for domain in ALLOWED_PLAYLIST_HOSTS
    )


st.set_page_config(page_title="MY LOVE LETTER", page_icon="💝", layout="centered")
st.session_state.setdefault("letter_open", False)
st.session_state.setdefault("letter_streamed", False)
st.session_state.setdefault("letter_recipient", "")
st.session_state.setdefault("memories", [])
st.session_state.setdefault("reasons", DEFAULT_REASONS.copy())
st.session_state.setdefault("reason_index", 0)
st.session_state.setdefault("valentine_choice", None)
st.session_state.setdefault("pin_authenticated", False)
st.session_state.setdefault("flow_step", 0)

st.title("💖 A special message for you 💖", text_alignment="center")
st.caption("A little note, made just for you.", text_alignment="center")

try:
    configured_pin = str(st.secrets["LOVE_LETTER_PIN"])
except (KeyError, StreamlitSecretNotFoundError):
    configured_pin = os.environ.get("LOVE_LETTER_PIN", "")
if configured_pin and not st.session_state.pin_authenticated:
    st.subheader("This letter is private")
    with st.form("pin_unlock_form"):
        entered_pin = st.text_input("Passphrase", type="password", max_chars=128)
        pin_submitted = st.form_submit_button("Unlock letter", type="primary")
    if pin_submitted:
        if hmac.compare_digest(entered_pin, configured_pin):
            st.session_state.pin_authenticated = True
        else:
            st.error("That passphrase didn’t match. Try again.")
    if not st.session_state.pin_authenticated:
        st.stop()

step_titles = [
    "Your name",
    "A special message",
    "The love meter",
    "Little memories",
    "The Valentine question",
]
current_step = st.session_state.flow_step
st.progress(
    (current_step + 1) / len(step_titles),
    text=f"Step {current_step + 1} of {len(step_titles)} · {step_titles[current_step]}",
)

if current_step == 0:
    recipient_name = st.text_input(
        "Enter your name to unlock:",
        placeholder="Type your name here...",
        max_chars=60,
        key="recipient_name",
        on_change=reset_letter,
        persist_state="session",
    )
else:
    recipient_name = st.session_state.get("recipient_name", "")

if current_step == 0:
    st.button(
        "Break the wax seal" if not st.session_state.letter_open else "Continue to your letter",
        type="primary",
        icon=":material/lock_open:",
        disabled=not recipient_name.strip(),
        key="open_letter",
        on_click=begin_letter,
    )

elif current_step == 1:
    st.subheader("A special message, just for you")
    layout_style = st.segmented_control(
        "Choose your letter layout",
        options=["Minimal", "Scrapbook"],
        default="Minimal",
        key="letter_layout",
        persist_state="session",
    )

    with st.container(border=True):
        if layout_style == "Scrapbook":
            st.markdown("💌 *A keepsake, sealed just for you*")
            st.subheader(f"For {st.session_state.letter_recipient}")
        else:
            st.text(f"Dear {st.session_state.letter_recipient},")

        if not st.session_state.letter_streamed:
            st.write_stream(stream_letter(LETTER_TEXT))
            st.session_state.letter_streamed = True
        else:
            st.markdown(LETTER_TEXT)

        st.markdown("With all my heart,  \n**Someone who thinks you’re wonderful**")

    back_column, next_column = st.columns(2)
    with back_column:
        st.button(
            "Back to your name",
            key="back_to_name",
            width="stretch",
            on_click=go_to_step,
            args=(0,),
        )
    with next_column:
        st.button(
            "Next: love meter",
            type="primary",
            key="next_to_love_meter",
            width="stretch",
            on_click=go_to_step,
            args=(2,),
        )

elif current_step == 2:
    st.subheader("Let’s measure the love")
    st.subheader("How much do I love you?")
    love_level = st.slider(
        "Drag the slider to find out:",
        min_value=0,
        max_value=100,
        value=50,
        step=1,
        format="%d%%",
        key="love_level",
        persist_state="session",
    )
    st.progress(love_level / 100, text=f"{love_level}% love sent")
    if love_level < 50:
        st.write("💔 That's too little 😥")
    elif 51 <= love_level <= 99:
        st.write("Getting there but not yet🫣")
    elif love_level == 100:
        st.caption("My love can’t be measured by a slider, but 100% is a lovely start—and then some.")

    back_column, next_column = st.columns(2)
    with back_column:
        st.button(
            "Back to your letter",
            key="back_to_letter",
            width="stretch",
            on_click=go_to_step,
            args=(1,),
        )
    with next_column:
        st.button(
            "Next: little memories",
            type="primary",
            key="next_to_memories",
            width="stretch",
            on_click=go_to_step,
            args=(3,),
        )

elif current_step == 3:
    st.subheader("A few little things to make this yours")
    st.header("Reasons I love you", icon=":material/favorite:")
    reasons = st.session_state.reasons
    with st.container(border=True):
        st.text(reasons[st.session_state.reason_index % len(reasons)])
        if st.button(
            "Reveal another reason",
            icon=":material/refresh:",
            key="next_reason",
        ):
            st.session_state.reason_index += 1

    with st.expander("Add a personal reason"):
        with st.form("add_reason_form"):
            new_reason = st.text_input("Your reason", max_chars=160, key="new_reason")
            add_reason = st.form_submit_button("Add reason")
        if add_reason:
            if new_reason.strip():
                st.session_state.reasons.append(new_reason.strip())
                st.success("Your reason has been added for this session.")
            else:
                st.error("Write a reason before adding it.")

    st.header("Our little timeline", icon=":material/event:")
    with st.form("memory_form"):
        memory_date = st.date_input(
            "When was the moment?",
            value=date.today(),
            key="memory_date",
        )
        memory_title = st.text_input("Memory", max_chars=80, key="memory_title")
        memory_note = st.text_area("A few details", max_chars=500, key="memory_note")
        add_memory = st.form_submit_button("Add to our timeline")

    if add_memory:
        if memory_title.strip():
            st.session_state.memories.append(
                {
                    "date": memory_date,
                    "title": memory_title.strip(),
                    "note": memory_note.strip(),
                }
            )
        else:
            st.error("Give this memory a title before adding it.")

    st.caption("Timeline entries and personal reasons are kept only for this browser session.")
    if st.session_state.memories:
        for memory in sorted(st.session_state.memories, key=lambda item: item["date"]):
            with st.container(border=True):
                st.caption(memory["date"].strftime("%B %d, %Y"))
                st.text(memory["title"])
                if memory["note"]:
                    st.text(memory["note"])
    else:
        st.caption("Your timeline is ready for its first little moment.")

    st.header("Our soundtrack", icon=":material/music_note:")
    playlist_url = st.text_input(
        "Add a playlist link",
        placeholder="Spotify, YouTube, or Apple Music URL",
        key="playlist_url",
        persist_state="session",
    ).strip()
    if playlist_url:
        if playlist_url_is_allowed(playlist_url):
            st.link_button(
                "Open our playlist",
                playlist_url,
                icon=":material/open_in_new:",
                width="stretch",
            )
        else:
            st.error("Use a secure Spotify, YouTube, or Apple Music playlist link.")

    back_column, next_column = st.columns(2)
    with back_column:
        st.button(
            "Back to the love meter",
            key="back_to_love_meter",
            width="stretch",
            on_click=go_to_step,
            args=(2,),
        )
    with next_column:
        st.button(
            "Next: Valentine question",
            type="primary",
            key="next_to_valentine",
            width="stretch",
            on_click=go_to_step,
            args=(4,),
        )

elif current_step == 4 and recipient_name.strip():
    st.header("💖 Will you be my Valentine? 💖", text_alignment="center")
    yes_column, no_column = st.columns(2)
    with yes_column:
        if st.button("YES! 😍", type="primary", width="stretch", key="valentine_yes"):
            st.session_state.valentine_choice = "yes"
            st.balloons()
            st.toast("Yay! You made my day! 🎉❤️", icon="💖")
    with no_column:
        if st.button("No, thank you", width="stretch", key="valentine_no"):
            st.session_state.valentine_choice = "no"

    if st.session_state.valentine_choice == "yes":
        st.success("Can’t wait to celebrate with you!")
    elif st.session_state.valentine_choice == "no":
        st.info("That’s completely okay. Thank you for being honest—sending you kindness either way.")

    if st.session_state.valentine_choice:
        response_data = json.dumps(
            {
                "recipient": recipient_name.strip(),
                "valentine_answer": st.session_state.valentine_choice,
                "love_level": st.session_state.get("love_level", 50),
                "letter_layout": st.session_state.get("letter_layout", "Minimal"),
            },
            ensure_ascii=False,
            indent=2,
        )
        st.download_button(
            "Download response for the sender",
            data=response_data,
            file_name="valentine-response.json",
            mime="application/json",
            icon=":material/download:",
            width="stretch",
            key="download_response",
        )
        st.caption("The response isn’t sent automatically; download it and share it with the sender.")

    st.button(
        "Back to little memories",
        key="back_to_memories",
        width="stretch",
        on_click=go_to_step,
        args=(3,),
    )

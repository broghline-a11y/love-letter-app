# Love letter app

A personalized Valentine experience with a wax-seal reveal, typewriter letter,
minimal or scrapbook layouts, a love meter, reasons cards, a memory timeline,
and a playlist link, presented as a guided five-step flow that ends with the
Valentine question. After answering, the recipient can download a JSON response
summary to send back. Photo galleries are intentionally not included yet.

## Run locally

1. Use Python 3.9 or newer.
2. Install the dependency: `python -m pip install -r requirements.txt`
3. Start the app: `streamlit run streamlit_app.py`

To protect the app with a passphrase, create `.streamlit/secrets.toml`:

```toml
LOVE_LETTER_PIN = "use-a-long-unique-passphrase"
```

The secrets file is ignored by Git. On a hosted deployment, add the same value
through the host's secret settings. This PIN is a lightweight access gate, not
a replacement for a full authentication system.

## Sharing

Deploy this public repository through [Streamlit Community Cloud](https://share.streamlit.io/)
to get a shareable app URL. Personal reasons and timeline entries are stored
only in the current browser session. Responses are not transmitted automatically:
the recipient must download and share the JSON summary. Persistent shared memories
or automatic notifications require a database or messaging service, which this
app does not configure.

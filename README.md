# love-letter-app

A personalized birthday letter app built with Streamlit.

## Share

[Open the birthday keepsake](https://love-letter-app-7mcyxkn7u9kwaon2dyl37g.streamlit.app/) or scan this QR code:

![QR code that opens the birthday keepsake](assets/share-qr.png)

## Run locally

1. Install the dependencies with `pip install -r requirements.txt`.
2. Set `LOVE_LETTER_SECRET_CODE` in your environment to the code that unlocks the letter.
3. Start the app with `streamlit run app.py`.

The unlock code and optional personal details are read from environment variables or Streamlit secrets, never embedded in the page. Choose a private code before deploying. In Streamlit Community Cloud, add `LOVE_LETTER_SECRET_CODE = "your-private-code"` to the app's Secrets settings. The greeting defaults to Rihanna; override it with `LOVE_LETTER_RECIPIENT_NAME`. Set `LOVE_LETTER_SHARED_MEMORY`, `LOVE_LETTER_PERSONAL_LINE`, and `LOVE_LETTER_SIGN_OFF` as environment variables or secrets to add details; the shared memory and personal line appear only when provided. To use a personal photo, change the image source in `app.py`; update the Spotify track URL there to change the song.

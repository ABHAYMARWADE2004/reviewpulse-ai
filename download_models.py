import os
import gdown

# Paste the link of YOUR Google Drive folder here before deploying.
# (Locally the models/ folder already exists, so nothing is downloaded.)
FOLDER_URL = "https://drive.google.com/drive/folders/1fpi20L-ozYxA0leOYm_W8RgKxeTSmgRY?usp=drive_link"

def download_models():
    if os.path.exists("models") and len(os.listdir("models")) > 0:
        print("Models already downloaded.")
        return

    print("Downloading models...")
    gdown.download_folder(
        url=FOLDER_URL,
        output="models",
        quiet=False,
        use_cookies=False
    )
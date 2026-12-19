import os
import gdown

# Paste the link of YOUR Google Drive folder here before deploying.
# (Locally the models/ folder already exists, so nothing is downloaded.)
FOLDER_URL = "PASTE_YOUR_GOOGLE_DRIVE_FOLDER_LINK_HERE"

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
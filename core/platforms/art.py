import os

OUTPUT_DIR = "streams"
OUTPUT_FILE = "art.m3u8"

STREAM_URL = "https://rtmp.win:3696/live/arttvgrlive.m3u8"


def save_stream():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)

    content = f"""#EXTM3U
#EXTINF:-1 tvg-name="art" group-title="ΑΤΤΙΚΗ",ART TV
{STREAM_URL}
"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    print("Saved:", path)
    print("URL:", STREAM_URL)


if __name__ == "__main__":
    save_stream()

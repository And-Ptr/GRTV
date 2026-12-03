import asyncio
import os
import urllib.request
from urllib.parse import urljoin

from playwright.async_api import async_playwright


SITE_URL = "https://www.arttv.info/p/art.html"

OUTPUT_DIR = "streams"
OUTPUT_FILE = "art.m3u8"


async def fetch_master_url():
    found_url = None

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox"]
        )

        page = await browser.new_page()

        def handle_request(request):
            nonlocal found_url

            url = request.url

            if ".m3u8" in url.lower():
                print("FOUND:", url)

                if found_url is None:
                    found_url = url

        page.on("request", handle_request)

        print("Opening:", SITE_URL)

        await page.goto(
            SITE_URL,
            wait_until="domcontentloaded",
            timeout=30000
        )

        for _ in range(30):
            if found_url:
                break

            await asyncio.sleep(1)

        await browser.close()

        return found_url


def get_final_url(master_url):
    print("Downloading master playlist:")
    print(master_url)

    req = urllib.request.Request(
        master_url,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    with urllib.request.urlopen(req, timeout=20) as response:
        content = response.read().decode(
            "utf-8",
            errors="ignore"
        )

    print("PLAYLIST CONTENT:")
    print(content)

    lines = content.splitlines()

    for line in lines:
        line = line.strip()

        if not line:
            continue

        if line.startswith("#"):
            continue

        if ".m3u8" in line.lower():
            final_url = urljoin(master_url, line)

            print("FINAL URL:")
            print(final_url)

            return final_url

    return master_url


def save_stream(final_url):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    path = os.path.join(
        OUTPUT_DIR,
        OUTPUT_FILE
    )

    content = f"""#EXTM3U
#EXTINF:-1 tvg-name="art" group-title="ΑΤΤΙΚΗ",ART TV
{final_url}
"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    print("Saved:", path)
    print("URL:", final_url)


if __name__ == "__main__":

    master_url = asyncio.run(
        fetch_master_url()
    )

    print("MASTER URL:", master_url)

    if master_url:

        final_url = get_final_url(
            master_url
        )

        save_stream(
            final_url
        )

        print("SUCCESS")

    else:

        print("NO STREAM FOUND")

import asyncio
import os
from playwright.async_api import async_playwright

SITE_URL = "https://www.arttv.info/p/art.html"
OUTPUT_DIR = "streams"
OUTPUT_FILE = "art.m3u8"


async def fetch_stream():

    found_stream = None

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox"]
        )

        page = await browser.new_page()

        def handle_request(request):
            nonlocal found_stream

            url = request.url

            if (
                ".m3u8" in url.lower()
                and found_stream is None
            ):
                found_stream = url
                print(f"FOUND: {url}")

        page.on("request", handle_request)

        print(f"Opening: {SITE_URL}")

        await page.goto(
            SITE_URL,
            wait_until="domcontentloaded",
            timeout=30000
        )

        # περιμένει μέχρι 30 sec να εμφανιστεί m3u8
        for _ in range(30):

            if found_stream:
                await browser.close()
                return found_stream

            await asyncio.sleep(1)

        await browser.close()

        return None


def save_stream(url):

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    path = os.path.join(
        OUTPUT_DIR,
        OUTPUT_FILE
    )

    with open(path, "w", encoding="utf-8") as f:
        f.write(
f"""#EXTM3U
#EXTINF:-1 tvg-name="art" group-title="ΑΤΤΙΚΗ",ART TV
{url}
"""
        )

    print("Saved:", path)
    print("URL:", url)


if __name__ == "__main__":

    stream = asyncio.run(fetch_stream())

    if stream:
        save_stream(stream)
        print("SUCCESS")
    else:
        print("NO STREAM FOUND")

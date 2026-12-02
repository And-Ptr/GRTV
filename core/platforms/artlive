import asyncio
import os
from playwright.async_api import async_playwright

SITE_URL = "https://www.arttv.info/p/art.html"

OUTPUT_DIR = "streams"
OUTPUT_FILE = "Art.m3u8"


async def fetch_stream():
    all_streams = set()

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--disable-web-security",
                "--no-sandbox"
            ]
        )

        context = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )

        page = await context.new_page()

        def record(url):
            url_lower = url.lower()

            if ".m3u8" not in url_lower:
                return

            print(f"[M3U8] {url}")
            all_streams.add(url)

        page.on("request", lambda req: record(req.url))
        page.on("response", lambda res: record(res.url))

        print("Loading page...")

        try:
            await page.goto(
                SITE_URL,
                wait_until="domcontentloaded",
                timeout=60000
            )
        except Exception as e:
            print(f"Page load error: {e}")

        print("\nFrames found:")
        for frame in page.frames:
            print(frame.url)

        try:
            await page.wait_for_selector("video", timeout=15000)

            try:
                await page.click("video", force=True)
                print("Video clicked.")
            except Exception as e:
                print(f"Video click failed: {e}")

        except Exception:
            print("No video element found.")

        await asyncio.sleep(10)

        await browser.close()

    if not all_streams:
        return None

    priority_words = [
        "master",
        "index",
        "playlist",
        "live"
    ]

    for url in all_streams:
        if any(word in url.lower() for word in priority_words):
            return url

    return next(iter(all_streams))


def save_stream(url):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    file_path = os.path.join(
        OUTPUT_DIR,
        OUTPUT_FILE
    )

    content = f"""#EXTM3U
#EXTINF:-1 tvg-name="ART" group-title="ΑΤΤΙΚΗ",ART TV
{url}
"""

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"\nSaved: {file_path}")
    print(f"Absolute path: {os.path.abspath(file_path)}")


async def main():
    stream_url = await fetch_stream()

    if stream_url:
        print(f"\nSelected stream:\n{stream_url}")
        save_stream(stream_url)
        print("\nCompleted successfully.")
    else:
        print("\nNo M3U8 stream found.")


if __name__ == "__main__":
    asyncio.run(main())

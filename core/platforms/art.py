import asyncio
import os
from playwright.async_api import async_playwright

SITE_URL = "https://www.arttv.info/p/art.html"
OUTPUT_DIR = "streams"
OUTPUT_FILE = "art.m3u8"


async def fetch_stream():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-web-security"
            ]
        )

        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )

        page = await context.new_page()

        streams = set()

        def collect(url):
            url_lower = url.lower()

            if ".m3u8" in url_lower:
                if not any(x in url_lower for x in [
                    "chunk",
                    "segment",
                    "fragment",
                    "tracks-v",
                    "tracks-a"
                ]):
                    print(f"FOUND HLS: {url}")
                    streams.add(url)

        page.on("request", lambda request: collect(request.url))
        page.on("response", lambda response: collect(response.url))

        print("Loading page...")

        try:
            await page.goto(
                SITE_URL,
                wait_until="domcontentloaded",
                timeout=90000
            )
        except Exception as e:
            print("Goto error:", e)

        try:
            await page.wait_for_load_state("networkidle", timeout=30000)
        except:
            pass

        try:
            frames = page.frames

            for frame in frames:
                try:
                    videos = await frame.locator("video").count()

                    if videos > 0:
                        await frame.locator("video").first.click(
                            force=True
                        )
                        print("Clicked video")
                        break
                except:
                    pass
        except:
            pass

        for _ in range(4):
            await page.mouse.move(500, 300)
            await page.mouse.click(500, 300)
            await asyncio.sleep(5)

        await asyncio.sleep(20)

        await browser.close()

        if not streams:
            return None

        priority = [
            "master",
            "playlist",
            "index",
            "live"
        ]

        for keyword in priority:
            for url in streams:
                if keyword in url.lower():
                    return url

        return list(streams)[0]


def save_stream(url):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    path = os.path.join(
        OUTPUT_DIR,
        OUTPUT_FILE
    )

    content = f"""#EXTM3U
#EXTINF:-1 tvg-name="art" group-title="ΑΤΤΙΚΗ",ART TV
{url}
"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    print("Saved:", path)
    print("Stream:", url)


if __name__ == "__main__":
    stream = asyncio.run(fetch_stream())

    if stream:
        save_stream(stream)
        print("Completed successfully")
    else:
        print("No HLS stream found")

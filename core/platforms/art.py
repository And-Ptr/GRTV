import asyncio
import os
import re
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
                "--disable-setuid-sandbox"
            ]
        )

        page = await browser.new_page()

        streams = set()

        def collect(url):
            if ".m3u8" in url.lower():
                print(f"FOUND: {url}")
                streams.add(url)

        page.on("request", lambda r: collect(r.url))
        page.on("response", lambda r: collect(r.url))

        print("Opening:", SITE_URL)

        try:
            await page.goto(
                SITE_URL,
                wait_until="domcontentloaded",
                timeout=30000
            )
        except Exception as e:
            print("Goto warning:", e)

        # περιμένουμε έως 30 δευτερόλεπτα
        for _ in range(30):

            if streams:
                stream = next(iter(streams))

                await browser.close()

                return stream

            await asyncio.sleep(1)

        # ψάξε και μέσα στο HTML
        try:
            html = await page.content()

            urls = re.findall(
                r'https://[^"\'>\s]+',
                html
            )

            for url in urls:
                if ".m3u8" in url.lower():
                    print("FOUND IN HTML:", url)

                    await browser.close()

                    return url

        except Exception as e:
            print("HTML parse error:", e)

        # ψάξε σε όλα τα iframes
        try:
            for frame in page.frames:

                try:
                    frame_html = await frame.content()

                    urls = re.findall(
                        r'https://[^"\'>\s]+',
                        frame_html
                    )

                    for url in urls:

                        if ".m3u8" in url.lower():

                            print("FOUND IN FRAME:", url)

                            await browser.close()

                            return url

                except:
                    pass

        except Exception as e:
            print("Frame error:", e)

        await browser.close()

        return None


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
        print("SUCCESS")
    else:
        print("NO STREAM FOUND")

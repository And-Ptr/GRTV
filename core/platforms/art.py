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
            args=["--no-sandbox"]
        )

        page = await browser.new_page()

        streams = set()

        def collect(url):
            if ".m3u8" in url.lower():
                print("FOUND:", url)
                streams.add(url)

        page.on("request", lambda r: collect(r.url))
        page.on("response", lambda r: collect(r.url))

        print("Opening:", SITE_URL)

        await page.goto(
            SITE_URL,
            wait_until="networkidle",
            timeout=90000
        )

        await asyncio.sleep(10)

        # Έλεγχος κύριας σελίδας
        html = await page.content()

        urls = re.findall(
            r'https://[^"\'>\s]+',
            html,
            re.IGNORECASE
        )

        for url in urls:
            if ".m3u8" in url:
                streams.add(url)

        # Εύρεση iframe
        iframe_urls = []

        frames = await page.locator("iframe").evaluate_all(
            """els => els.map(e => e.src).filter(Boolean)"""
        )

        iframe_urls.extend(frames)

        print("IFRAMES FOUND:", len(iframe_urls))

        for iframe_url in iframe_urls:
            try:
                print("Opening iframe:", iframe_url)

                iframe_page = await browser.new_page()

                iframe_page.on(
                    "request",
                    lambda r: collect(r.url)
                )

                iframe_page.on(
                    "response",
                    lambda r: collect(r.url)
                )

                await iframe_page.goto(
                    iframe_url,
                    wait_until="networkidle",
                    timeout=60000
                )

                await asyncio.sleep(10)

                iframe_html = await iframe_page.content()

                urls = re.findall(
                    r'https://[^"\'>\s]+',
                    iframe_html,
                    re.IGNORECASE
                )

                for url in urls:
                    if ".m3u8" in url:
                        streams.add(url)

                await iframe_page.close()

            except Exception as e:
                print("IFRAME ERROR:", e)

        await browser.close()

        # Προτίμηση σε rumble CDN
        for url in streams:
            if "rumble" in url.lower():
                return url

        if streams:
            return list(streams)[0]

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
    print("Stream:", url)


if __name__ == "__main__":
    stream = asyncio.run(fetch_stream())

    if stream:
        save_stream(stream)
        print("SUCCESS")
    else:
        print("NO STREAM FOUND")

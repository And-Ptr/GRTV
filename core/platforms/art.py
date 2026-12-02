import asyncio
import os
from playwright.async_api import async_playwright

SITE_URL = "https://www.arttv.info/p/art.html"
OUTPUT_DIR = "streams"
OUTPUT_FILE = "art.m3u8"


async def fetch_stream():

    found = None

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox"]
        )

        page = await browser.new_page()

        def handle_request(request):
            nonlocal found

            url = request.url

            if ".m3u8" in url.lower():
                print("FOUND STREAM:")
                print(url)

                if found is None:
                    found = url

        page.on("request", handle_request)

        print("OPENING PAGE")
        print(SITE_URL)

        await page.goto(
            SITE_URL,
            wait_until="domcontentloaded",
            timeout=30000
        )

        for i in range(30):

            if found:
                print("STREAM DETECTED")
                print(found)

                await browser.close()

                return found

            print(f"WAITING {i+1}/30")

            await asyncio.sleep(1)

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

    print("WRITING FILE")
    print(path)

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    print("FILE CONTENT:")
    print(open(path, "r", encoding="utf-8").read())

    print("ABSOLUTE PATH:")
    print(os.path.abspath(path))


if __name__ == "__main__":

    stream = asyncio.run(fetch_stream())

    print("RESULT:")
    print(stream)

    if stream:
        save_stream(stream)
        print("SUCCESS")
    else:
        print("NO STREAM FOUND")

import asyncio
import os
import urllib.request
from urllib.parse import urljoin

from playwright.async_api import async_playwright

SITE_URL = "https://www.arttv.info/p/art.html"

OUTPUT_DIR = "streams"
OUTPUT_FILE = "art.m3u8"


async def fetch_master_playlist():
    found_stream = None

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox"
            ]
        )

        page = await browser.new_page()

        def handle_request(request):
            nonlocal found_stream

            url = request.url

            if ".m3u8" in url.lower():
                print(f"FOUND: {url}")

                if found_stream is None:
                    found_stream = url

        page.on("request", handle_request)

        print("Opening:", SITE_URL)

        await page.goto(
            SITE_URL,
            wait_until="domcontentloaded",
            timeout=30000
        )

        for _ in range(30):
            if found_stream:
                await browser.close()
                return found_stream

            await asyncio.sleep(1)

        await browser.close()
        return None


def get_final_chunklist(master_url):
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

    print("MASTER CONTENT:")
    print(content)

    lines = content.splitlines()

    for line in lines:
        line = line.strip()

        if not line:
            continue

        if 

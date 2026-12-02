def save_stream(master_url):

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    path = os.path.join(
        OUTPUT_DIR,
        OUTPUT_FILE
    )

    try:
        with urllib.request.urlopen(master_url, timeout=20) as r:
            content = r.read().decode("utf-8", errors="ignore")

        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        print("Saved master playlist content")
        print(path)

    except Exception as e:
        print("Download error:", e)


if __name__ == "__main__":

    stream = asyncio.run(fetch_stream())

    print("RESULT:", stream)

    if stream:
        save_stream(stream)
        print("SUCCESS")
    else:
        print("NO STREAM FOUND")

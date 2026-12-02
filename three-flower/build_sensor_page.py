"""Copy the shared flower scene into the Pico project with sensor mode enabled."""

from pathlib import Path


def build():
    root = Path(__file__).resolve().parent.parent
    source = root / "three-flower/index.html"
    target = root / "en/code/light-to-bloom-wifi/index.html"
    page = source.read_text().replace(
        '<html lang="en">', '<html lang="en" data-sensor-mode="true">', 1
    )
    target.write_text(page)
    print(f"Built {target} ({len(page.encode())} bytes)")


if __name__ == "__main__":
    build()

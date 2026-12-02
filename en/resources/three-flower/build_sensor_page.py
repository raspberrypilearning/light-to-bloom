"""Copy the shared flower scene into the Pico project with sensor mode enabled."""

from pathlib import Path


def build():
    source = Path(__file__).resolve().with_name("index.html")
    target = source.parents[2] / "code/light-to-bloom-wifi/index.html"
    page = source.read_text().replace(
        '<html lang="en">', '<html lang="en" data-sensor-mode="true">', 1
    )
    target.write_text(page)
    print(f"Built {target} ({len(page.encode())} bytes)")


if __name__ == "__main__":
    build()

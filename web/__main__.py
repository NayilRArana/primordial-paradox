"""python3 -m web: build out/web/game.html, then open it in any browser."""

from .build import build

if __name__ == "__main__":
    path = build()
    print(f"{path} ({path.stat().st_size / 1e6:.1f} MB): open it in a browser")

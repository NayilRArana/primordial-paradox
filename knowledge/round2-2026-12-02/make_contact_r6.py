# Contact sheet for run 6: the three fixed maps plus Percy on the pier,
# in game frames side by side, window chrome cropped off.
from PIL import Image

R2 = r"D:\AI Agent Automations\Shared\projects\primordial-paradox\knowledge\round2-2026-12-02"
FRAMES = [
    ("high_street_002_arrival.png", "high street: varied tiles"),
    ("drive_west_002_arrival.png", "drive west: readable road"),
    ("drive_east_002_arrival.png", "drive east: separate dashes"),
    ("quay_dock_office_002_arrival.png", "office: planks plus desks"),
    ("quay_pier_002_percy_arrival.png", "quay pier: Percy with trident"),
]

def crop_game(im):
    # Drop the Windows title bar (top ~24 px) and the thin black border.
    return im.crop((2, 26, im.width - 2, im.height - 2))

imgs = []
for name, label in FRAMES:
    im = Image.open(f"{R2}/r6-frames/{name}").convert("RGB")
    im = crop_game(im)
    imgs.append((im, label))

w = max(im.width for im, _ in imgs)
h = sum(im.height for im, _ in imgs) + 10 * (len(imgs) - 1)
sheet = Image.new("RGB", (w, h), (16, 16, 20))
y = 0
for im, label in imgs:
    sheet.paste(im, (0, y))
    y += im.height + 10
sheet.save(f"{R2}/contact-r6.png")
print("saved", sheet.size)

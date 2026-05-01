from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "sample"
IMAGE_DIR = DATA_DIR / "images"


REAL_TEXTS = [
    "City health department confirms new vaccination center opens after official review",
    "University researchers publish peer reviewed study on clean water monitoring",
    "Election commission releases verified turnout numbers from all districts",
    "Hospital officials report improved emergency response after new ambulance funding",
    "Weather agency issues verified rainfall forecast for coastal communities",
    "Central bank announces interest rate decision after scheduled policy meeting",
    "Education ministry publishes official exam schedule for public schools",
    "Court releases public statement after final hearing in consumer protection case",
    "Local council approves road repair plan following engineering assessment",
    "Scientists confirm climate data update using satellite measurements",
]

FAKE_TEXTS = [
    "Shocking secret cure doctors do not want you to know goes viral online",
    "Unverified post claims election machines changed thousands of votes overnight",
    "Celebrity rumor spreads after edited image appears on social media",
    "Viral message says drinking herbal mixture prevents all serious diseases",
    "Anonymous account claims government will close all banks tomorrow",
    "Fake screenshot says university cancelled exams with no official notice",
    "Misleading post claims old flood photo shows current disaster scene",
    "Conspiracy page says satellite image proves hidden city under the ocean",
    "Viral article claims free money is available by sharing a private link",
    "Edited image claims public leader attended event that never happened",
]


def make_real_image(path: Path, index: int) -> None:
    image = Image.new("RGB", (320, 220), (235, 242, 248))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 320, 46), fill=(34, 89, 145))
    draw.rectangle((24, 72, 296, 94), fill=(92, 142, 184))
    draw.rectangle((24, 112, 230, 128), fill=(117, 164, 199))
    draw.rectangle((24, 148, 278, 164), fill=(150, 184, 207))
    draw.ellipse((238, 72, 288, 122), fill=(69, 132, 89))
    draw.text((26, 14), f"OFFICIAL REPORT {index + 1}", fill=(255, 255, 255))
    image.save(path)


def make_fake_image(path: Path, index: int) -> None:
    image = Image.new("RGB", (320, 220), (58, 24, 42))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 320, 220), fill=(72, 26, 48))
    draw.polygon([(20, 190), (155, 28), (300, 190)], fill=(214, 42, 66))
    draw.rectangle((52, 148, 268, 178), fill=(255, 230, 80))
    draw.text((76, 154), "BREAKING!!!", fill=(18, 18, 18))
    draw.text((44, 18), f"VIRAL CLAIM {index + 1}", fill=(255, 234, 102))
    image = image.filter(ImageFilter.GaussianBlur(radius=0.4))
    image.save(path)


def main() -> None:
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    rows = []

    for index, text in enumerate(REAL_TEXTS):
        image_path = IMAGE_DIR / f"real_{index + 1:02d}.png"
        make_real_image(image_path, index)
        rows.append({"text": text, "image_path": str(image_path.relative_to(ROOT)), "label": "real"})

    for index, text in enumerate(FAKE_TEXTS):
        image_path = IMAGE_DIR / f"fake_{index + 1:02d}.png"
        make_fake_image(image_path, index)
        rows.append({"text": text, "image_path": str(image_path.relative_to(ROOT)), "label": "fake"})

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(DATA_DIR / "news.csv", index=False)
    print(f"Created {len(rows)} sample records in {DATA_DIR / 'news.csv'}")


if __name__ == "__main__":
    main()


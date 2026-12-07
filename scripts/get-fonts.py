#!/usr/bin/env python3
# This script downloads several Noto fonts from https://github.com/notofonts/noto-fonts
# That repo was archived in 2023 and is no longer updated.
# Additional fonts can be found on https://notofonts.github.io

import json
import os
import requests
import warnings

FONTDIR = os.environ.get("FONTDIR", "./fonts")

try:
    os.mkdir(FONTDIR)
except FileExistsError:
    warnings.warn("Font directory already exists")

# Fonts to download in regular, bold, and italic
REGULAR_BOLD_ITALIC = ["NotoSans"]

# Fonts to download in regular and bold
REGULAR_BOLD = [
    "NotoSansAdlamUnjoined",
    "NotoSansArabicUI",
    "NotoSansArmenian",
    "NotoSansBalinese",
    "NotoSansBamum",
    "NotoSansBengaliUI",
    "NotoSansCanadianAboriginal",
    "NotoSansCham",
    "NotoSansCherokee",
    "NotoSansDevanagariUI",
    "NotoSansEthiopic",
    "NotoSansGeorgian",
    "NotoSansGujaratiUI",
    "NotoSansGurmukhiUI",
    "NotoSansHebrew",
    "NotoSansJavanese",
    "NotoSansKannadaUI",
    "NotoSansKayahLi",
    "NotoSansKhmerUI",
    "NotoSansLaoUI",
    "NotoSansLisu",
    "NotoSansMalayalamUI",
    "NotoSansMyanmarUI",
    "NotoSansOlChiki",
    "NotoSansOriyaUI",
    "NotoSansSinhalaUI",
    "NotoSansSundanese",
    "NotoSansSymbols",
    "NotoSansTaiTham",
    "NotoSansTamilUI",
    "NotoSansTeluguUI",
    "NotoSansThaana",
    "NotoSansThaiUI",
    "NotoSerifTibetan",
]

# Fonts to download regular and black, but no bold
REGULAR_BLACK = ["NotoSansSyriac"]

# Fonts to download only regular
REGULAR = [
    "NotoSansBatak",
    "NotoSansBuginese",
    "NotoSansBuhid",
    "NotoSansChakma",
    "NotoSansCoptic",
    "NotoSansHanunoo",
    "NotoSansLepcha",
    "NotoSansLimbu",
    "NotoSansMandaic",
    "NotoSansMongolian",
    "NotoSansNewTaiLue",
    "NotoSansNKo",
    "NotoSansOsage",
    "NotoSansOsmanya",
    "NotoSansSamaritan",
    "NotoSansSaurashtra",
    "NotoSansShavian",
    "NotoSansSymbols2",
    "NotoSansTagalog",
    "NotoSansTagbanwa",
    "NotoSansTaiLe",
    "NotoSansTaiViet",
    "NotoSansTifinagh",
    "NotoSansVai",
    "NotoSansYi",
]


# Attempt to download the font from repos in this order
def findFontUrls(fontName, modifier):
    return [
        f"https://github.com/notofonts/noto-fonts/raw/main/hinted/ttf/{fontName}/{fontName}-{modifier}.ttf",
        # currently only sourcing from one repo
    ]


def downloadToFile(urls, destination, dir=FONTDIR):
    headers = {"User-Agent": "get-fonts.py/osm-carto"}

    for url in urls:
        try:
            r = requests.get(url, headers=headers, timeout=120)
            if r.status_code == 200:
                with open(os.path.join(dir, destination), "wb") as f:
                    f.write(r.content)
                return
            warnings.warn(f"Failed to download {url} (HTTP {r.status_code}), retrying with next font source")
        except requests.RequestException as e:
            warnings.warn(f"Failed to download {url} ({e}), retrying with next font source")

    raise Exception(f"Failed to download {destination} from {urls}")


for font in REGULAR_BOLD + REGULAR_BOLD_ITALIC + REGULAR_BLACK + REGULAR:
    regularFontUrls = findFontUrls(font, "Regular")
    downloadToFile(regularFontUrls, f"{font}-Regular.ttf")

    if (font in REGULAR_BOLD) or (font in REGULAR_BOLD_ITALIC):
        boldFontUrls = findFontUrls(font, "Bold")
        downloadToFile(boldFontUrls, f"{font}-Bold.ttf")

    if font in REGULAR_BOLD_ITALIC:
        italicFontUrls = findFontUrls(font, "Italic")
        downloadToFile(italicFontUrls, f"{font}-Italic.ttf")

    if font in REGULAR_BLACK:
        blackFontUrls = findFontUrls(font, "Black")
        downloadToFile(blackFontUrls, f"{font}-Black.ttf")

# Other noto fonts which don't follow the URL pattern above

# CJK fonts
downloadToFile(
    [
        "https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/Japanese/NotoSansCJKjp-Regular.otf"
    ],
    "NotoSansCJKjp-Regular.otf",
)
downloadToFile(
    [
        "https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/Japanese/NotoSansCJKjp-Bold.otf"
    ],
    "NotoSansCJKjp-Bold.otf",
)

# Noto Emoji B&W. These are the static files that used to be extracted from
# the Noto_Emoji.zip package on archive.org. Ask the Google Fonts download
# manifest for the current URLs and fall back to known-good ones.
NOTO_EMOJI_FALLBACK_URLS = {
    "NotoEmoji-Regular.ttf": "https://fonts.gstatic.com/s/notoemoji/v65/bMrnmSyK7YY-MEu6aWjPDs-ar6uWaGWuob-r0jwvS-FGJCMY.ttf",
    "NotoEmoji-Bold.ttf": "https://fonts.gstatic.com/s/notoemoji/v65/bMrnmSyK7YY-MEu6aWjPDs-ar6uWaGWuob9M1TwvS-FGJCMY.ttf",
}


def findGoogleFontsFileUrls(family):
    """Map filenames in a Google Fonts family download manifest to their URLs."""
    url = "https://fonts.google.com/download/list?family=" + requests.utils.quote(family)
    try:
        r = requests.get(url, headers={"User-Agent": "get-fonts.py/osm-carto"}, timeout=120)
        r.raise_for_status()
        # The manifest is JSON prefixed with `)]}'` to prevent JSON hijacking.
        manifest = json.loads(r.text[r.text.index("{"):])
        return {ref["filename"]: ref["url"] for ref in manifest["manifest"]["fileRefs"]}
    except (requests.RequestException, ValueError, KeyError, TypeError) as e:
        warnings.warn(f"Failed to read Google Fonts manifest for {family}: {e}")
        return {}


googleFontsUrls = findGoogleFontsFileUrls("Noto Emoji")
for file, fallbackUrl in NOTO_EMOJI_FALLBACK_URLS.items():
    manifestName = f"static/{file}"
    urls = [googleFontsUrls[manifestName]] if manifestName in googleFontsUrls else []
    urls.append(fallbackUrl)
    downloadToFile(urls, file)

# Hanazono Mincho, used as a CJK fallback. The original zip was hosted on a
# mirror that is no longer available, so fetch the TTFs directly from GitHub.
HANA_MIN_URLS = [
    "https://raw.githubusercontent.com/googlefonts/chinese/gh-pages/fonts/HanaMin",
    "https://raw.githubusercontent.com/tony/dot-fonts/master/Hanazono",
]
for file in ["HanaMinA.ttf", "HanaMinB.ttf"]:
    downloadToFile([f"{baseUrl}/{file}" for baseUrl in HANA_MIN_URLS], file)

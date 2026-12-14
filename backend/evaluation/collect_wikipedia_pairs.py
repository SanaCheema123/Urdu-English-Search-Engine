
import json
import time
from pathlib import Path

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIR = PROJECT_ROOT / "backend" / "data" / "corpus"

EN_DIR = CORPUS_DIR / "raw" / "en"
UR_DIR = CORPUS_DIR / "raw" / "ur"
METADATA_DIR = CORPUS_DIR / "metadata"

for folder in [EN_DIR, UR_DIR, METADATA_DIR]:
    folder.mkdir(parents=True, exist_ok=True)


HEADERS = {
    "User-Agent": (
        "UrduEnglishSearchEngine/0.1 "
        "(FYP research project; contact: umairumairali181@gmail.com)"
    )
}

EN_API = "https://en.wikipedia.org/w/api.php"
UR_API = "https://ur.wikipedia.org/w/api.php"


TOPICS = [
    ("artificial_intelligence", "Artificial intelligence"),
    ("climate_change", "Climate change"),
    ("agriculture", "Agriculture"),
    ("education", "Education"),
    ("health", "Health"),
    ("computer", "Computer"),
    ("internet", "Internet"),
    ("renewable_energy", "Renewable energy"),
    ("water", "Water"),
    ("solar_energy", "Solar energy"),
    ("biology", "Biology"),
    ("mathematics", "Mathematics"),
    ("environment", "Environment"),
    ("energy", "Energy"),
    ("science", "Science"),
    ("food", "Food"),
    ("history", "History"),
    ("machine_learning", "Machine learning"),
    ("university", "University"),
    ("human_body", "Human body"),
]


session = requests.Session()
session.headers.update(HEADERS)


def get_page(api_url, title, include_langlinks=False):

    params = {
        "action": "query",
        "format": "json",
        "formatversion": 2,
        "redirects": 1,
        "prop": "extracts|revisions",
        "titles": title,
        "explaintext": 1,
        "rvprop": "ids|timestamp",
    }

    if include_langlinks:
        params["prop"] = "extracts|revisions|langlinks"
        params["lllang"] = "ur"
        params["lllimit"] = 1

    response = session.get(
        api_url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()
    pages = data.get("query", {}).get("pages", [])

    if not pages or pages[0].get("missing"):
        return None

    return pages[0]


def get_revision_id(page):

    revisions = page.get("revisions", [])

    if revisions:
        return revisions[0].get("revid")

    return None


metadata_path = METADATA_DIR / "wikipedia_pairs.jsonl"

collected = 0
skipped = 0

print("Starting English-Urdu Wikipedia collection...")
print("Target: 10 valid article pairs")

with metadata_path.open("w", encoding="utf-8") as metadata_file:

    for topic_id, english_title in TOPICS:

        if collected >= 10:
            break

        try:

            en_page = get_page(
                EN_API,
                english_title,
                include_langlinks=True
            )

            if not en_page:
                print("SKIP: English article missing:", english_title)
                skipped += 1
                continue

            langlinks = en_page.get("langlinks", [])

            if not langlinks:
                print("SKIP: No Urdu counterpart:", english_title)
                skipped += 1
                continue

            urdu_title = langlinks[0]["title"]

            ur_page = get_page(UR_API, urdu_title)

            if not ur_page:
                print("SKIP: Urdu article unavailable:", urdu_title)
                skipped += 1
                continue

            en_text = en_page.get("extract", "").strip()
            ur_text = ur_page.get("extract", "").strip()

            if len(en_text) < 500 or len(ur_text) < 500:
                print("SKIP: Article text too short:", topic_id)
                skipped += 1
                continue

            pair_id = f"wiki_{topic_id}"

            en_file = EN_DIR / f"{pair_id}.txt"
            ur_file = UR_DIR / f"{pair_id}.txt"

            en_file.write_text(en_text, encoding="utf-8")
            ur_file.write_text(ur_text, encoding="utf-8")

            record = {
                "pair_id": pair_id,
                "topic_id": topic_id,
                "source": "Wikipedia",
                "english": {
                    "title": en_page["title"],
                    "language": "en",
                    "file": str(en_file.relative_to(PROJECT_ROOT)),
                    "url": (
                        "https://en.wikipedia.org/wiki/"
                        + requests.utils.quote(
                            en_page["title"].replace(" ", "_")
                        )
                    ),
                    "page_id": en_page.get("pageid"),
                    "revision_id": get_revision_id(en_page),
                    "character_count": len(en_text),
                },
                "urdu": {
                    "title": ur_page["title"],
                    "language": "ur",
                    "file": str(ur_file.relative_to(PROJECT_ROOT)),
                    "url": (
                        "https://ur.wikipedia.org/wiki/"
                        + requests.utils.quote(
                            ur_page["title"].replace(" ", "_")
                        )
                    ),
                    "page_id": ur_page.get("pageid"),
                    "revision_id": get_revision_id(ur_page),
                    "character_count": len(ur_text),
                },
                "license": "Wikipedia content; verify applicable license and attribution",
                "license_reference": (
                    "https://www.wikipedia.org/terms-of-use/"
                ),
            }

            metadata_file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

            collected += 1

            print(
                f"SUCCESS {collected}/10:",
                topic_id,
                "| English:", len(en_text),
                "characters | Urdu:", len(ur_text),
                "characters"
            )

        except requests.RequestException as error:
            print("NETWORK ERROR:", english_title, error)
            skipped += 1

        except (KeyError, ValueError) as error:
            print("DATA ERROR:", english_title, error)
            skipped += 1

        time.sleep(1)


print("\n========== COLLECTION SUMMARY ==========")
print("Valid pairs collected:", collected)
print("Skipped candidates:", skipped)
print("English documents:", len(list(EN_DIR.glob("*.txt"))))
print("Urdu documents:", len(list(UR_DIR.glob("*.txt"))))
print("Metadata:", metadata_path)

if collected < 10:
    print("NOTE: Fewer than 10 pairs found. More candidate topics are needed.")

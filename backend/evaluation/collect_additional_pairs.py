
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

MIN_CHARACTERS = 5000

ADDITIONAL_TOPICS = [
    ("energy", "Energy"),
    ("science", "Science"),
    ("history", "History"),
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

    pages = response.json().get("query", {}).get("pages", [])

    if not pages or pages[0].get("missing"):
        return None

    return pages[0]


def get_revision_id(page):

    revisions = page.get("revisions", [])

    if revisions:
        return revisions[0].get("revid")

    return None


def build_record(topic_id, en_page, ur_page, en_file, ur_file):

    en_title = en_page["title"]
    ur_title = ur_page["title"]

    en_text = en_page.get("extract", "").strip()
    ur_text = ur_page.get("extract", "").strip()

    return {
        "pair_id": f"wiki_{topic_id}",
        "topic_id": topic_id,
        "source": "Wikipedia",

        "english": {
            "title": en_title,
            "language": "en",
            "file": str(en_file.relative_to(PROJECT_ROOT)),
            "url": (
                "https://en.wikipedia.org/wiki/"
                + requests.utils.quote(en_title.replace(" ", "_"))
            ),
            "page_id": en_page.get("pageid"),
            "revision_id": get_revision_id(en_page),
            "character_count": len(en_text),
        },

        "urdu": {
            "title": ur_title,
            "language": "ur",
            "file": str(ur_file.relative_to(PROJECT_ROOT)),
            "url": (
                "https://ur.wikipedia.org/wiki/"
                + requests.utils.quote(ur_title.replace(" ", "_"))
            ),
            "page_id": ur_page.get("pageid"),
            "revision_id": get_revision_id(ur_page),
            "character_count": len(ur_text),
        },

        "license": "Wikipedia content; verify applicable license and attribution",
        "license_reference": "https://www.wikipedia.org/terms-of-use/",
    }


def collect_topic(topic_id, english_title):

    print("\n" + "=" * 60)
    print("Collecting:", topic_id)

    en_page = get_page(
        EN_API,
        english_title,
        include_langlinks=True
    )

    if not en_page:
        print("SKIP: English article missing")
        return None

    langlinks = en_page.get("langlinks", [])

    if not langlinks:
        print("SKIP: No Urdu counterpart")
        return None

    urdu_title = langlinks[0]["title"]

    ur_page = get_page(UR_API, urdu_title)

    if not ur_page:
        print("SKIP: Urdu article unavailable")
        return None

    en_text = en_page.get("extract", "").strip()
    ur_text = ur_page.get("extract", "").strip()

    print("English characters:", len(en_text))
    print("Urdu characters:", len(ur_text))

    if len(en_text) < MIN_CHARACTERS:
        print("SKIP: English article below minimum length")
        return None

    if len(ur_text) < MIN_CHARACTERS:
        print("SKIP: Urdu article below minimum length")
        return None

    pair_id = f"wiki_{topic_id}"

    en_file = EN_DIR / f"{pair_id}.txt"
    ur_file = UR_DIR / f"{pair_id}.txt"

    if en_file.exists() or ur_file.exists():
        print("SKIP: A file with this pair ID already exists")
        return None

    record = build_record(
        topic_id,
        en_page,
        ur_page,
        en_file,
        ur_file
    )

    # Save article files only after all checks pass.
    en_file.write_text(en_text, encoding="utf-8")
    ur_file.write_text(ur_text, encoding="utf-8")

    print("SUCCESS:", pair_id)

    return record


def main():

    metadata_path = METADATA_DIR / "wikipedia_pairs.jsonl"

    existing_records = []

    if metadata_path.exists():
        with metadata_path.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    existing_records.append(json.loads(line))

    existing_ids = {
        record.get("pair_id")
        for record in existing_records
    }

    new_records = []

    print("Starting additional Wikipedia collection...")
    print("Target:", len(ADDITIONAL_TOPICS), "additional pairs")

    for topic_id, english_title in ADDITIONAL_TOPICS:

        pair_id = f"wiki_{topic_id}"

        if pair_id in existing_ids:
            print("SKIP: Pair already exists:", pair_id)
            continue

        try:
            record = collect_topic(topic_id, english_title)

            if record:
                new_records.append(record)

        except requests.RequestException as error:
            print("NETWORK ERROR:", topic_id, error)

        except (KeyError, ValueError) as error:
            print("DATA ERROR:", topic_id, error)

        time.sleep(1)

    if new_records:
        with metadata_path.open("a", encoding="utf-8") as file:
            for record in new_records:
                file.write(
                    json.dumps(record, ensure_ascii=False) + "\n"
                )

    print("\n========== COLLECTION SUMMARY ==========")
    print("New pairs collected:", len(new_records))
    print("Total metadata records:", len(existing_records) + len(new_records))
    print("English documents:", len(list(EN_DIR.glob("*.txt"))))
    print("Urdu documents:", len(list(UR_DIR.glob("*.txt"))))
    print("Metadata:", metadata_path)


if __name__ == "__main__":
    main()

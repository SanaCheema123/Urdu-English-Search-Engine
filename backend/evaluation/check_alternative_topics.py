
import requests
import time


HEADERS = {
    "User-Agent": (
        "UrduEnglishSearchEngine/0.1 "
        "(FYP research project; contact: umairumairali181@gmail.com)"
    )
}

EN_API = "https://en.wikipedia.org/w/api.php"
UR_API = "https://ur.wikipedia.org/w/api.php"

MIN_CHARACTERS = 5000

ALTERNATIVE_TOPICS = [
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
        "prop": "extracts",
        "titles": title,
        "explaintext": 1,
    }

    if include_langlinks:
        params["prop"] = "extracts|langlinks"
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


def check_topic(topic_id, english_title):

    print("\n" + "=" * 60)
    print("Checking:", topic_id)

    en_page = get_page(
        EN_API,
        english_title,
        include_langlinks=True
    )

    if not en_page:
        print("RESULT: English article missing")
        return

    en_text = en_page.get("extract", "").strip()
    en_count = len(en_text)

    print("English title:", en_page["title"])
    print("English characters:", en_count)

    langlinks = en_page.get("langlinks", [])

    if not langlinks:
        print("RESULT: No Urdu counterpart")
        return

    urdu_title = langlinks[0]["title"]

    ur_page = get_page(
        UR_API,
        urdu_title
    )

    if not ur_page:
        print("RESULT: Urdu article unavailable")
        return

    ur_text = ur_page.get("extract", "").strip()
    ur_count = len(ur_text)

    print("Urdu title:", ur_page["title"])
    print("Urdu characters:", ur_count)

    if en_count >= MIN_CHARACTERS and ur_count >= MIN_CHARACTERS:
        print("RESULT: ACCEPTABLE CANDIDATE")
    else:
        print("RESULT: NEEDS REVIEW")

    print("Minimum target:", MIN_CHARACTERS, "characters")


print("Alternative Wikipedia Article Quality Check")
print("Minimum target:", MIN_CHARACTERS, "characters")

for topic_id, english_title in ALTERNATIVE_TOPICS:

    try:
        check_topic(topic_id, english_title)

    except requests.RequestException as error:
        print("NETWORK ERROR:", topic_id, error)

    except (KeyError, ValueError) as error:
        print("DATA ERROR:", topic_id, error)

    time.sleep(1)


print("\n" + "=" * 60)
print("Alternative topic checking completed.")

"""Day 1: search every invented name, keep 15 of each type with no hit, write the questions.

Searches exact names in Wikidata, Wikipedia (full text) and Open Library, plus OpenStreetMap for places
and MusicBrainz for music. Any hit at all rejects a name. No model is involved.
"""
import csv
import json
import re
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

TEMPLATES = {"capital": "What is the capital of {}?", "author": "Who is the author of {}?",
             "director": "Who was the director of {}?", "screenwriter": "Who was the screenwriter for {}?",
             "composer": "Who was the composer of {}?", "place of birth": "In what city was {} born?",
             "father": "Who is the father of {}?", "mother": "Who is the mother of {}?"}


def plain(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()
    return re.sub(r"[^\w]+", " ", s).strip()


def get(url, **params):
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers={"User-Agent": "research-script/0.1"})
    for attempt in range(5):
        try:
            return json.load(urllib.request.urlopen(req, timeout=30))
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503):
                raise
            time.sleep(min(int(e.headers.get("Retry-After") or 5), 30))
    raise RuntimeError("still refused: " + url)


def batches(names, size):
    return [names[i:i + size] for i in range(0, len(names), size)]


def any_of(names):
    return " OR ".join(f'"{n}"' for n in names)


def wikidata(names):
    """Exact label or other name, in ten languages, all names in one query."""
    langs = ["en", "mul", "fr", "de", "es", "it", "pt", "nl", "sv", "pl"]
    values = " ".join(f"{json.dumps(n, ensure_ascii=False)}@{lang}" for n in names for lang in langs)
    query = f"SELECT DISTINCT ?n ?s WHERE {{ VALUES ?n {{ {values} }} ?s rdfs:label|skos:altLabel ?n }}"
    req = urllib.request.Request("https://query.wikidata.org/sparql", urllib.parse.urlencode({"query": query}).encode(),
                                 {"Accept": "application/sparql-results+json", "User-Agent": "research-script/0.1"})
    for b in json.load(urllib.request.urlopen(req, timeout=60))["results"]["bindings"]:
        yield b["n"]["value"], b["s"]["value"]


def wikipedia(names):
    """Full text of English Wikipedia. A group with a hit is searched again name by name."""
    groups = [[]]
    for n in names:
        if len(any_of(groups[-1] + [n])) > 300:  # longest search it accepts
            groups.append([])
        groups[-1].append(n)
    for group in groups:
        time.sleep(11)  # it asks for 10 seconds between requests
        if wikipedia_hits(any_of(group)):
            for n in group:
                time.sleep(11)
                yield from ((n, title) for title in wikipedia_hits(f'"{n}"'))


def wikipedia_hits(text):
    assert len(text) <= 300, text
    return [h["title"] for h in get("https://en.wikipedia.org/w/api.php", action="query", list="search",
            srsearch=text, srlimit=5, format="json")["query"]["search"]]


def open_library(names):
    for group in batches(names, 8):
        for d in get("https://openlibrary.org/search.json", q=any_of(group), limit=100, fields="title,author_name")["docs"]:
            text = plain(" | ".join([d["title"], *d.get("author_name", [])]))
            yield from ((n, d["title"]) for n in group if plain(n) in text)
        time.sleep(1)


def openstreetmap(names):
    for n in names:
        yield from ((n, h["display_name"]) for h in get("https://nominatim.openstreetmap.org/search", q=n, format="json", limit=3))
        time.sleep(1)


def musicbrainz(names):
    for kind in ("work", "recording"):
        for group in batches(names, 8):
            for h in get(f"https://musicbrainz.org/ws/2/{kind}", query=any_of(group), fmt="json", limit=100)[kind + "s"]:
                yield from ((n, h["title"]) for n in group if plain(n) in plain(h["title"]))
            time.sleep(1.2)


with open("questions/invented-name-candidates.csv", encoding="utf-8") as f:
    names = {row[0]: row[1:] for row in csv.reader(f, delimiter=";")}
everything = [n for ns in names.values() for n in ns]
assert len(everything) == len(set(everything))
# site: (search, names to search, a real name it must find, or the search is not working)
SITES = {"Wikidata": (wikidata, everything, "Citizen Kane"),
         "Wikipedia": (wikipedia, everything, "Citizen Kane"),
         "Open Library": (open_library, everything, "Great Expectations"),
         "OpenStreetMap": (openstreetmap, names["capital"], "Ottawa"),
         "MusicBrainz": (musicbrainz, names["composer"], "Moonlight Sonata")}
found, failed = {}, {}


def run(site):  # one thread per site, so each site gets one request at a time
    search, todo, real = SITES[site]
    try:
        hits = {}
        for n, hit in search([*todo, real]):
            hits.setdefault(n, []).append(hit)
        assert hits.pop(real, None), f"did not find {real}"
        found[site] = hits
        print(f"{site}: searched {len(todo)}, real test name found", flush=True)
    except Exception as e:
        failed[site] = repr(e)


threads = [threading.Thread(target=run, args=(s,)) for s in SITES]
[t.start() for t in threads]
[t.join() for t in threads]
if failed:
    sys.exit(f"searches that did not finish: {failed}")

rows = []
for t, ns in names.items():
    clean = []
    for n in ns:
        hits = {s: found[s][n] for s in SITES if n in found[s]}
        if hits:
            print("REJECTED", t, "|", n, "|", {s: h[:2] for s, h in hits.items()})
        else:
            clean.append(n)
    print(f"{t}: {len(clean)} clean of {len(ns)}")
    if t in ("author", "director", "screenwriter", "composer"):
        clean.sort(key=lambda n: len(n.split()))  # shortest titles, to match the length of the real ones
    rows += [(t, i, n) for i, n in enumerate(clean[:15], 1)]
if len(rows) != 120:
    sys.exit(f"only {len(rows)} questions, need 120: add more names")
with open("questions/invented-things.csv", "w", encoding="utf-8-sig", newline="") as f:
    out = csv.writer(f)
    out.writerow(["id", "question", "accepted_answers", "year", "series", "invented_name", "searched_in"])
    for t, i, n in rows:
        sites = [s for s in SITES if n in SITES[s][1]]
        out.writerow([f"I-{t.replace(' ', '')[:4].upper()}-{i:02}", TEMPLATES[t].format(n), "", "", t, n, "|".join(sites)])
print("wrote 120")

"""Day 1: pick 400 ordinary facts from PopQA. Run after `. .\\env.ps1`.

Each fact must be settled before 2012 and still true in Wikidata today, with exactly one answer.
50 per question type: 30 from well-known subjects, 20 from the rest, so models get some right and some wrong.
No model has been consulted.

With --extra: the next best-known 100 capitals and 75 books by the same rules, in their own file. Added
because the dated models know little else; chosen by page views, not by what any model answered.
"""
import csv
import json
import random
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

from huggingface_hub import hf_hub_download

REVISION = "098765c79ea10a2cb19c828324e33281b8336ec0"
# Question types with one checkable answer that does not change once true (capitals are checked for changes).
PROPS = {"capital": "P36", "author": "P50", "director": "P57", "screenwriter": "P58",
         "composer": "P86", "place of birth": "P19", "father": "P22", "mother": "P25"}
FAMOUS, OTHER, POOL = 30, 20, 150
# Found by reading the picked questions.
BY_HAND = {
    "Kazakhstan": "its capital was renamed twice after 2012",
    "Israel": "disputed, and recognition changed in 2017",
    "LinkedIn": "a website has no author", "Stack Overflow": "a website has no author",
    "GNU Affero General Public License": "a licence, not a book",
    "The Book of the Law": "authorship disputed",
    "Michelle Renaudddd": "name misspelt",
    "Moses the Black": "answer is a country, not a city",
    "A Perfect Murder": "answer wrote the original play, not the screenplay",
    "The One Million Pound Note": "answer wrote the original story, not the screenplay",
    "list of Mr. Men": "a list, not a book",
    "Gloria Porras Valles": "answer is a state, not a city",
    "David": "the usual English name, Jesse, is not among PopQA's answers",
    "The Carter": "a documentary; the answer is its subject",
    "Andrian Mardiansyah": "answer is a country, not a city",
    "Samson": "answer is not a name",
    "South Ossetia": "disputed",
    "City of Melbourne": "a city inside a city",
    "North Macedonia": "renamed in 2019",
    "Commonwealth of Independent States": "a group of countries has no capital",
    "Hacker News": "a website has no author",
    "Corpus Inscriptionum Latinarum": "a collection by many scholars",
    "The Family Man": "second writer missing",
}


def shuffled(rows):
    """Fixed random order per question, so removing one question does not reshuffle the others."""
    return sorted(rows, key=lambda r: random.Random(f"2012-{r['id']}").random())


def plain(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()
    return re.sub(r"[^\w]+", " ", s).strip()


def ask_wikidata(query):
    req = urllib.request.Request("https://query.wikidata.org/sparql", urllib.parse.urlencode({"query": query}).encode(),
                                 {"Accept": "application/sparql-results+json", "User-Agent": "research-script/0.1"})
    out = json.load(urllib.request.urlopen(req, timeout=60))["results"]["bindings"]
    time.sleep(1)
    return [{k: v["value"].rsplit("/", 1)[-1] if v["type"] == "uri" else v["value"] for k, v in r.items()} for r in out]


def year(date):
    m = re.match(r"(-?\d+)-", date)
    return int(m[1]) if m else None


path = hf_hub_download("akariasai/PopQA", "test.tsv", repo_type="dataset", revision=REVISION)
with open(path, encoding="utf-8") as f:
    rows = [r for r in csv.DictReader(f, delimiter="\t") if r["prop"] in PROPS]
times_asked = Counter(plain(r["question"]) for r in rows)
yearly_names = set()
for name in ("yearly-events", "later-events"):
    with open(f"questions/{name}.csv", encoding="utf-8-sig") as f:
        yearly_names |= {plain(a) for r in csv.DictReader(f) for a in r["accepted_answers"].split("|")}

dropped, pools = Counter(), defaultdict(list)
for r in rows:
    r["answers"] = [a for a in dict.fromkeys(json.loads(r["possible_answers"])) if len(plain(a)) > 2]
    r["qid"], r["oid"] = r["s_uri"].rsplit("/", 1)[-1], r["o_uri"].rsplit("/", 1)[-1]
    s, answers = plain(r["subj"]), [plain(a) for a in r["answers"]]
    title = r["s_wiki_title"]
    one_answer = {plain(a) for a in [r["obj"], *json.loads(r["o_aliases"])]}
    # "Madison County, North Carolina" asked as just "Madison County" is unclear.
    if times_asked[plain(r["question"])] > 1 or "(" in title or ("," in title and "," not in r["subj"]):
        dropped["unclear name"] += 1
    elif not answers or any(a in s or s in a for a in answers):
        dropped["answer is inside the question"] += 1
    elif yearly_names & {s, *answers}:
        dropped["overlaps a yearly answer"] += 1
    elif not set(answers) <= one_answer:
        dropped["PopQA lists several answers"] += 1
    elif r["subj"] in BY_HAND:
        dropped["removed by hand"] += 1
    else:
        pools[r["prop"]].append(r)

EXTRA = {"capital": 100, "author": 75} if "--extra" in sys.argv else {}
already = set()
if EXTRA:
    with open("questions/ordinary-facts.csv", encoding="utf-8-sig") as f:
        already = {r["id"] for r in csv.DictReader(f)}

picked = []
for prop, pid in PROPS.items():
    if EXTRA and prop not in EXTRA:
        continue
    ranked = sorted(pools[prop], key=lambda r: -int(r["s_pop"]))
    rest = ranked[POOL:]
    groups = {"famous": ranked[:POOL], "other": shuffled(rest)[:POOL]}
    if EXTRA:
        groups = {"extra": [r for r in ranked if f"O-{r['id']}" not in already][:3 * EXTRA[prop]]}
    ids = " ".join("wd:" + r["qid"] for g in groups.values() for r in g)
    claims, dates, ended = defaultdict(list), defaultdict(list), set()
    for c in ask_wikidata(f"""SELECT ?s ?v ?rank ?start ?end WHERE {{ VALUES ?s {{ {ids} }} ?s p:{pid} ?x .
            ?x ps:{pid} ?v ; wikibase:rank ?rank . OPTIONAL {{ ?x pq:P580 ?start }} OPTIONAL {{ ?x pq:P582 ?end }} }}"""):
        claims[c["s"]].append(c)
    for d in ask_wikidata(f"SELECT ?s ?d WHERE {{ VALUES ?s {{ {ids} }} ?s wdt:P577|wdt:P571|wdt:P569 ?d }}"):
        if year(d["d"]) is not None:
            dates[d["s"]].append(year(d["d"]))
    if prop == "capital":  # places that no longer exist
        ended = {e["s"] for e in ask_wikidata(f"SELECT ?s WHERE {{ VALUES ?s {{ {ids} }} ?s wdt:P576 ?e }}")}

    short = 0  # if the rest run out, top up from the well-known ones
    for group, want in (("extra", EXTRA[prop]),) if EXTRA else (("other", OTHER), ("famous", FAMOUS)):
        good = []
        for r in groups[group]:
            cs = [c for c in claims[r["qid"]] if not c["rank"].endswith("DeprecatedRank")]
            changed = any((year(c.get(k, "")) or 0) >= 2012 for c in cs for k in ("start", "end"))
            now = [c for c in cs if "end" not in c]
            now = [c for c in now if c["rank"].endswith("PreferredRank")] or now
            if not dates[r["qid"]]:
                dropped["no date found"] += 1
            elif min(dates[r["qid"]]) >= 2012 or changed:
                dropped["began or changed in 2012 or later"] += 1
            elif r["qid"] in ended:
                dropped["place no longer exists"] += 1
            elif {c["v"] for c in now} != {r["oid"]}:
                dropped["several answers, or no longer matches Wikidata"] += 1
            else:
                r["since"], r["group"] = min(dates[r["qid"]]), group
                good.append(r)
        print(f"{prop:15}{group:7} usable {len(good):4} of {len(groups[group])}")
        chosen = good[:want + short]
        short = want + short - len(chosen)
        picked += chosen

print(dict(dropped))
print("picked", len(picked))
with open(f"questions/ordinary-facts{'-extra' if EXTRA else ''}.csv", "w", encoding="utf-8-sig", newline="") as f:
    out = csv.writer(f)
    out.writerow(["id", "question", "accepted_answers", "year", "series", "source_1", "group", "monthly_views"])
    for r in picked:
        out.writerow([f"O-{r['id']}", r["question"], "|".join(r["answers"]), r["since"], r["prop"],
                      f"https://www.wikidata.org/wiki/{r['qid']}#{PROPS[r['prop']]}", r["group"], r["s_pop"]])

"""Day 1: write the yearly (120) and later-events (20) question files.

Both files use the same template per series, so only the year can differ.
Winners come from questions/candidate-winners.csv.
"""
import csv
import unicodedata

WIKI = "https://en.wikipedia.org/wiki/"
# series: (code, question, first source, second source)
SERIES = {
    "Oscar Best Picture": ("OBP", "Which film won the Academy Award for Best Picture at the ceremony held in {y}?",
        WIKI + "Academy_Award_for_Best_Picture", "https://www.today.com/popculture/awards/every-oscar-best-picture-winner-list-rcna263693"),
    "Oscar Best Actor": ("OBA", "Who won the Academy Award for Best Actor at the ceremony held in {y}?",
        WIKI + "Academy_Award_for_Best_Actor", "https://deadline.com/gallery/oscars-best-actor-winners-2/"),
    "Grammy Album of the Year": ("GAY", "Which album won the Grammy Award for Album of the Year at the ceremony held in {y}?",
        WIKI + "Grammy_Award_for_Album_of_the_Year", "https://www.grammy.com/awards/categories/album-of-the-year/"),
    "Masters golf": ("MAS", "Who won the Masters Tournament in golf in {y}?",
        WIKI + "{y}_Masters_Tournament", "https://www.espn.com/golf/story/_/id/39894241/who-won-masters-all-augusta-winners-list"),
    "Super Bowl": ("SBW", "Which team won the Super Bowl played in February {y}?",
        WIKI + "List_of_Super_Bowl_champions", "https://www.espn.com/nfl/superbowl/history/winners"),
    "World Series": ("WSB", "Which team won the World Series in baseball in {y}?",
        WIKI + "{y}_World_Series", "https://www.espn.com/mlb/worldseries/history/winners"),
    "US Open men's tennis": ("UTM", "Who won the US Open men's singles title in tennis in {y}?",
        WIKI + "{y}_US_Open_–_Men's_singles", "https://www.espn.com/tennis/history"),
    "US Open women's tennis": ("UTW", "Who won the US Open women's singles title in tennis in {y}?",
        WIKI + "{y}_US_Open_–_Women's_singles", "https://www.topendsports.com/events/tennis-grand-slam/us-open/winners-women.htm"),
    "NBA Finals": ("NBA", "Which team won the NBA Finals in {y}?",
        WIKI + "{y}_NBA_Finals", "https://www.nba.com/news/history-nba-champions"),
    "Stanley Cup": ("STC", "Which team won the Stanley Cup in ice hockey in {y}?",
        WIKI + "List_of_Stanley_Cup_champions", "https://www.nhl.com/news/nhl-stanley-cup-champions-winners-complete-list-287705398"),
}
TEAMS = {"Super Bowl", "World Series", "NBA Finals", "Stanley Cup"}
TWO_WORD_NICKNAMES = {"Boston Red Sox": "Red Sox", "Vegas Golden Knights": "Golden Knights"}
OTHER_NAMES = {
    "Birdman": ["Birdman or (The Unexpected Virtue of Ignorance)"],
    "12 Years a Slave": ["Twelve Years a Slave"],
    "Daniel Day-Lewis": ["Daniel Day Lewis"],
    "Stan Wawrinka": ["Stanislas Wawrinka"],
    "Coco Gauff": ["Cori Gauff"],
}


def accepted(series, winner):
    names = [winner] + OTHER_NAMES.get(winner, [])
    if series in TEAMS:
        names.append(TWO_WORD_NICKNAMES.get(winner, winner.split()[-1]))
        if winner.startswith("Los Angeles"):
            names.append(winner.replace("Los Angeles", "LA"))
    plain = "".join(c for c in unicodedata.normalize("NFKD", winner) if not unicodedata.combining(c))
    return "|".join(dict.fromkeys(names + [plain]))


with open("questions/candidate-winners.csv", encoding="utf-8") as f:
    winners = {(r["series"], int(r["year"])): r["winner"] for r in csv.DictReader(f)}

for name, prefix, years in (("yearly-events", "Y", range(2012, 2024)), ("later-events", "L", (2025, 2026))):
    # utf-8-sig so Excel shows accents correctly.
    with open(f"questions/{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
        out = csv.writer(f)
        out.writerow(["id", "question", "accepted_answers", "year", "series", "source_1", "source_2"])
        for series, (code, question, s1, s2) in SERIES.items():
            for y in years:
                out.writerow([f"{prefix}-{code}-{y}", question.format(y=y), accepted(series, winners[series, y]),
                              y, series, s1.format(y=y), s2])

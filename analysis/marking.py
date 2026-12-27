"""How an answer is marked. Used by every knowledge check so all models are marked the same way."""
import re
import unicodedata


def plain(text):
    """Lower case, no accents, no punctuation."""
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^\w]+", " ", re.sub(r"['’.]", "", text)).split())


def mark(answer, accepted):
    """Return (right, needs a look). Right = an accepted answer appears as whole words.

    Needs a look = marked wrong, but shares a longer word with an accepted answer (a surname only, a misspelling).
    """
    said = f" {plain(answer)} "
    accepted = [plain(a) for a in accepted if plain(a)]
    right = any(f" {a} " in said for a in accepted)
    words = {w for a in accepted for w in a.split() if len(w) > 3}
    return right, not right and any(f" {w} " in said for w in words)


if __name__ == "__main__":
    assert mark("Paris, France", ["Paris"]) == (True, False)
    assert mark("Marin Cilic", ["Marin Čilić"]) == (True, False)
    assert mark("Washington D.C.", ["Washington, D.C."]) == (True, False)
    assert mark("the Cavaliers", ["Cleveland Cavaliers", "Cavaliers"]) == (True, False)
    assert mark("2021", ["21"]) == (False, False)
    assert mark("Orwell", ["George Orwell"]) == (False, True)
    assert mark("", ["Paris"]) == (False, False)
    print("marking checks pass")

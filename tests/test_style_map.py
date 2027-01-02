"""The style maps only grow (owner, 2027-01-02: "we only progress, we don't delete unless it is required")."""
import json
import re

J = lambda p: json.load(open(p, encoding="utf8"))


def test_nothing_is_ever_lost():
    two, three = ({s["id"] for s in x} for x in (J("channel/atlas/style_atlas.json")["styles"], J("ved3d/atlas/styles3d.json")))
    special = J("ved3d/atlas/special.json")
    assert len(two) >= 920 and two <= three                      # raise these numbers when styles are added, never lower them
    assert len(three) + len(special) >= 921 and "special:home" in {s["id"] for s in special}


def test_the_page_shows_them_all():
    page = open("ved3d/map/index.html", encoding="utf8").read()
    shown = json.loads(re.search(r",S=(\[.*?\]),IM=", page, re.S).group(1))
    assert len(shown) == len(J("ved3d/atlas/styles3d.json")) + len(J("ved3d/atlas/special.json"))

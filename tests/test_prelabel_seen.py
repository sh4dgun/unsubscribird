import time

from wbs import main
from wbs.config import settings
from wbs.prelabel import Prelabeler, build_prompt

IDS = []


def teardown_module():
    with main.db.tx() as c:
        for t in IDS:
            c.execute("DELETE FROM labels WHERE trace_id=?", (t,))
            c.execute("DELETE FROM visits WHERE trace_id=?", (t,))


def labelled(trace, species, train=True):
    IDS.append(trace)
    main.db.upsert_visit({"trace_id": trace, "serial": "cam", "timestamp": time.time() - 60, "time": "t", "bird": "x"})
    main.db.set_label(trace, species, [], None, "confirmed", train=train)


def test_prompt_without_species_is_unchanged():
    p = build_prompt("Ottawa County, Ohio")
    assert "in Ottawa County, Ohio. Identify the animal(s)" in p
    assert "seen at this feeder" not in p


def test_prompt_lists_feeder_species():
    p = build_prompt("Ottawa County, Ohio", ["Northern Cardinal", "House Finch"])
    assert "Birds seen at this feeder so far: Northern Cardinal, House Finch." in p
    assert p.index("seen at this feeder") < p.index("Identify the animal(s)")
    assert '"Unknown bird"' in p and "Reply with ONLY a JSON object" in p


def test_seen_species_from_confirmed_labels():
    for i in range(3):
        labelled(f"ps-car{i}", "Northern Cardinal")
    labelled("ps-fin", "House Finch", train=False)     # count-only still means seen here
    labelled("ps-emp1", "Empty")
    labelled("ps-unk", "Unknown bird")
    p = Prelabeler(settings, main.db)
    seen = p.seen_species()
    assert "Northern Cardinal" in seen and "House Finch" in seen
    assert seen.index("Northern Cardinal") < seen.index("House Finch")
    assert "Empty" not in seen and "Unknown bird" not in seen
    assert p.lm.seen_species == p.seen_species      # the prompt asks the database each time


def test_ask_sends_the_species_list(monkeypatch):
    p = Prelabeler(settings, main.db)
    monkeypatch.setattr(settings, "lmstudio_url", "http://lm.invalid")
    sent = {}

    class R:
        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": [{"message": {"content": '{"bird_present": false}'}}]}

    def post(url, json, timeout):
        sent["text"] = json["messages"][0]["content"][0]["text"]
        return R()
    monkeypatch.setattr(p.lm.http, "post", post)
    p.lm.seen_species = lambda: ["Blue Jay"]
    p.lm.ask("m", b"jpg")
    assert "Birds seen at this feeder so far: Blue Jay." in sent["text"]

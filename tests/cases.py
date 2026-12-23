import urllib.parse

REPLACE = {"https://app.arabybot.com": "{here}", "https://arabybot.com/api": "{here}/api"}
USES = {"https://app.arabybot.com": ["whatsapp-alert"], "https://arabybot.com/api": ["clean-phone-numbers"]}
KEY = {"ARABYBOT_KEY": " abk_test ", "ALERT_TO": "+20 100 123 4567"}


def answer(asked, everything):
    if asked["path"].startswith("/api/v1/phone?"):
        number = urllib.parse.parse_qs(asked["path"].split("?")[1])["number"][0]
        if "999" in number:
            return 200, {"valid": False, "reason": "not_in_numbering_plan"}
        return 200, {"valid": True, "type": "mobile", "country": {"name": "Egypt"}, "e164": "+201001234567", "network": "Vodafone",
                     "whatsapp_link": "https://wa.me/201001234567"}
    if asked["key"] != "Bearer abk_test":
        return 401, {"error_code": "INVALID_KEY", "message_en": "wrong key"}
    to = asked["body"]["to"]
    if to.endswith("503"):       # busy twice, then sent
        return (503, {"error_code": "TRY_AGAIN", "message_en": "busy"}) if len(everything) < 3 else (200, {"id": 1})
    if to.endswith("500"):       # never recovers
        return 500, {"error_code": "SERVER", "message_en": "a failure on our side"}
    if to.endswith("202"):
        return 202, {"error_code": "UNCERTAIN"}
    if to.endswith("404"):
        return 404, {"error_code": "TEMPLATE_NOT_FOUND", "message_en": "no such template"}
    return 200, {"id": 1}


def a_test_alert_is_sent_as_the_api_wants_it(run):
    out, asked = run("whatsapp-alert", KEY, "Disk full\non web-1\t\tnow", 1)
    assert out["Sent"]["sent"] is True, out
    assert len(asked) == 1
    body = asked[0]["body"]
    assert asked[0]["path"] == "/api/v1/messages/template"
    assert body["to"] == "201001234567" and body["template"] == "server_alert" and body["language"] == "en"
    assert body["variables"] == ["Node-RED", "Disk full; on web-1 now"], body
    assert body["reference"].startswith("node-red-") and len(body["reference"]) <= 100


def a_long_alert_is_cut_without_breaking_a_letter(run):
    _, asked = run("whatsapp-alert", KEY, "🚨" * 900, 1)
    assert asked[0]["body"]["variables"][1] == "🚨" * 599 + "…"


def a_busy_moment_is_tried_again_with_the_same_reference(run):
    out, asked = run("whatsapp-alert", KEY | {"ALERT_TO": "201000000503"}, None, 1)
    assert out["Sent"]["sent"] is True and len(asked) == 3, (out, len(asked))
    assert len({one["body"]["reference"] for one in asked}) == 1 and all(one["key"] == "Bearer abk_test" for one in asked)


def it_gives_up_after_three_attempts(run):
    out, asked = run("whatsapp-alert", KEY | {"ALERT_TO": "201000000500"}, None, 1)
    assert out["Refused"]["reason"] == "SERVER: a failure on our side" and len(asked) == 3, (out, len(asked))


def an_unconfirmed_message_never_goes_again(run):
    out, asked = run("whatsapp-alert", KEY | {"ALERT_TO": "201000000202"}, None, 1)
    assert out["Sent"]["sent"] is False and len(asked) == 1


def a_refusal_says_why_and_is_not_repeated(run):
    out, asked = run("whatsapp-alert", KEY | {"ALERT_TO": "201000000404"}, None, 1)
    assert out["Refused"]["reason"] == "TEMPLATE_NOT_FOUND: no such template" and len(asked) == 1


def nothing_goes_out_without_a_key_or_a_number(run):
    for settings in ({"ALERT_TO": "201001234567"}, KEY | {"ALERT_TO": "123"}):
        out, asked = run("whatsapp-alert", settings, None, 0)
        assert not out and not asked, (out, asked)


def the_key_never_leaves_in_the_output(run):
    for to in ("201001234567", "201000000404", "201000000500"):
        out, _ = run("whatsapp-alert", KEY | {"ALERT_TO": to}, None, 1)
        assert "abk_" not in str(out), out


def numbers_are_read_once_and_sorted(run):
    out, asked = run("clean-phone-numbers", {}, "0100 123 4567\n+20 100 123 4567\n0100 123 4567\n\n999", 2)
    assert len(asked) == 3 and all("country=EG" in one["path"] for one in asked), asked
    assert [n["number"] for n in out["Good"]] == ["+201001234567"] and out["To fix"][0]["reason"] == "not_in_numbering_plan", out


def the_real_api_refuses_a_made_up_key(run):
    out, _ = run("whatsapp-alert", {"ARABYBOT_KEY": "abk_a_made_up_key_for_this_test", "ALERT_TO": "201001234567"}, None, 1, live=True)
    assert "INVALID_KEY" in out["Refused"]["reason"], out


def the_real_api_reads_the_example_numbers(run):
    out, _ = run("clean-phone-numbers", {}, None, 2, live=True)
    good = [n["number"] for n in out["Good"]]
    assert good[:2] == ["+201001234567", "+966501234567"], out
    assert len(out["Good"]) + len(out["To fix"]) == 4, out      # the third line is the first number in Arabic digits


TESTS = [value for name, value in list(globals().items()) if callable(value) and name not in ("answer",) and value.__module__ == __name__]

"""Builds the flows from the programs in src."""
import hashlib, json, pathlib
H = pathlib.Path(__file__).parent
def flow(slug, label, info, env, nodes):
    """nodes: (key, type, name, x, y, [[targets of output 1], …], extra)"""
    i = lambda k: hashlib.sha256((slug + k).encode()).hexdigest()[:16]
    out = [{"id": i("tab"), "type": "tab", "label": label, "disabled": False, "info": info,
            "env": [{"name": n, "value": v, "type": t} for n, v, t in env]}]
    for key, kind, name, x, y, wires, extra in nodes:
        node = {"id": i(key), "type": kind, "z": i("tab"), "name": name}
        node.update({k: ([i(x) for x in v] if k == "scope" and v else v) for k, v in extra.items()})
        node.update({"x": x, "y": y, "wires": [[i(t) for t in o] for o in wires]})
        out.append(node)
    (H / "flows" / f"{slug}.json").write_text(json.dumps(out, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
code = lambda path, outputs=1: {"func": (H / path).read_text(encoding="utf-8").rstrip("\n"), "outputs": outputs, "timeout": 0,
                                "noerr": 0, "initialize": "", "finalize": "", "libs": []}
ask = lambda method="GET": {"method": method, "ret": "obj", "paytoqs": "ignore", "url": "", "tls": "", "persist": False, "proxy": "",
                            "insecureHTTPParser": False, "authType": "", "senderr": False, "headers": []}
def inject(payload, repeat="", crontab="", kind="str"):
    return {"props": [{"p": "payload"}], "repeat": repeat, "crontab": crontab, "once": False, "onceDelay": 0.1, "topic": "",
            "payload": payload, "payloadType": kind}
show = {"active": True, "tosidebar": True, "console": False, "tostatus": False, "complete": "payload", "targetType": "msg",
        "statusVal": "", "statusType": "auto"}
note = {"info": ""}
def wait(kind, seconds=1, rate=1, units="second"):
    return {"pauseType": kind, "timeout": str(seconds), "timeoutUnits": "seconds", "rate": str(rate), "nbRateUnits": "1", "rateUnits": units,
            "randomFirst": "1", "randomLast": "5", "randomUnits": "seconds", "drop": False, "allowrate": False, "outputs": 1}
join = {"mode": "auto", "build": "object", "property": "payload", "propertyType": "msg", "key": "topic", "joiner": "\\n", "joinerType": "str",
        "useparts": False, "accumulate": False, "timeout": "", "count": "", "reduceRight": False, "reduceExp": "", "reduceInit": "",
        "reduceInitType": "", "reduceFixup": ""}

flow("whatsapp-alert", "WhatsApp alert",
     "Double-click this tab and fill ARABYBOT_KEY and ALERT_TO. The template needs two variables: the title and the details.",
     [("ARABYBOT_KEY", "", "cred"), ("ALERT_TO", "", "str"), ("TEMPLATE", "server_alert", "str"), ("TEMPLATE_LANGUAGE", "en", "str")], [
    ("n1", "comment", "1. Double-click the tab: send key, number, template", 230, 60, [], note),
    ("n2", "comment", "2. Any flow can send here with a link out node: msg.payload, and if you like msg.title and msg.to", 370, 100, [], note),
    ("test", "inject", "Send a test", 130, 180, [["write"]], inject("The shop does not answer")),
    ("in", "link in", "Send a WhatsApp alert", 125, 240, [["write"]], {"links": []}),
    ("write", "function", "Write the message", 310, 180, [["send"]], code("src/write.js")),
    ("send", "http request", "ArabyBot", 500, 180, [["answer"]], ask("POST") | {"url": "https://app.arabybot.com/api/v1/messages/template"}),
    ("answer", "function", "What came back", 680, 180, [["ok"], ["wait"], ["no"]], code("src/answer.js", 3)),
    ("wait", "delay", "One minute", 500, 260, [["send"]], wait("delay", 60)),
    ("ok", "debug", "Sent", 870, 140, [], show),
    ("no", "debug", "Refused", 880, 220, [], show)])

flow("clean-phone-numbers", "Clean phone numbers",
     "Put your numbers in the first node, one in a line. COUNTRY is used for numbers written without a country code.",
     [("COUNTRY", "EG", "str")], [
    ("n1", "comment", "Numbers as people write them. COUNTRY in the tab is for numbers without a country code", 330, 60, [], note),
    ("list", "inject", "The numbers", 130, 140, [["split"]], inject("0100 123 4567\n+966 50 123 4567\n٠١٠٠١٢٣٤٥٦٧\n0501234567\n02 2794 1234")),
    ("split", "function", "One by one", 310, 140, [["slow"]], code("src/list.js")),
    ("slow", "delay", "50 a minute", 490, 140, [["ask"]], wait("rate", 5, 50, "minute")),
    ("ask", "http request", "Read the number", 680, 140, [["read"]], ask()),
    ("read", "function", "What it is", 310, 220, [["join"]], code("src/read.js")),
    ("join", "join", "All together", 490, 220, [["report"]], join),
    ("report", "function", "Good and to fix", 680, 220, [["good"], ["bad"]], code("src/report.js", 2)),
    ("good", "debug", "Good", 870, 200, [], show),
    ("bad", "debug", "To fix", 870, 240, [], show)])

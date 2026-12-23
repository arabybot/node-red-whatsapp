# Node-RED flows for WhatsApp and phone numbers

[![Tests](https://github.com/arabybot/node-red-whatsapp/actions/workflows/tests.yml/badge.svg)](https://github.com/arabybot/node-red-whatsapp/actions/workflows/tests.yml)

Two flows made only of the nodes [Node-RED](https://nodered.org/) already has. Nothing to install: copy a file, then *Menu → Import* and paste. Every change is tested on a running Node-RED 4.1 and 5.0.

## 1. WhatsApp alert

[`flows/whatsapp-alert.json`](flows/whatsapp-alert.json) sends an alert to WhatsApp from your own business number, through [ArabyBot](https://arabybot.com/integrations/node-red?lang=en) and Meta's official WhatsApp Business API. There is no phone to keep connected.

1. In ArabyBot, connect your WhatsApp number and create a send key under *Developer tools*. ArabyBot is a paid service, and Meta charges template messages by the recipient's country.
2. WhatsApp delivers a business message at any hour only when it uses a template Meta approved. Create one named `server_alert` in the *utility* category, with two variables:

   > Server alert: {{1}}
   > Details: {{2}}
   > Sent by your monitoring system.

3. Double-click the flow's tab in Node-RED and fill:

| | |
|---|---|
| `ARABYBOT_KEY` | The send key. Node-RED keeps it as a credential, so it is not in the flow when you export it |
| `ALERT_TO` | The number that gets the alert, with its country code |
| `TEMPLATE`, `TEMPLATE_LANGUAGE` | `server_alert` and `en`, or your own |

4. Press **Send a test**. From any other flow, connect a *link out* node to **Send a WhatsApp alert**: `msg.payload` is the text, and `msg.title` and `msg.to` are optional.

When WhatsApp is busy the flow waits a minute and tries again, three times in all, with the same reference. ArabyBot recognises it, so nobody gets the alert twice.

## 2. Clean phone numbers

[`flows/clean-phone-numbers.json`](flows/clean-phone-numbers.json) takes numbers as people write them (`0100 123 4567`, `+966 50 123 4567`, `٠١٠٠١٢٣٤٥٦٧`) and gives two lists: the good ones in international form, each once, with country, type and network, and the ones to fix with the reason.

It covers the 22 Arab countries and asks [ArabyBot's phone number API](https://arabybot.com/phone-api?lang=en), which needs no key or account and does not store the numbers. The API checks a number against its country's numbering plan. It does not know whether the line is in service or on WhatsApp.

## Change a flow

The programs inside the nodes are in `src`. `python3 build.py` puts them in `flows`, and `python3 tests/run.py` tests them on the Node-RED at `http://127.0.0.1:1880`. It replaces the flows there, so use an empty one.

MIT licence. Questions: support@arabybot.com

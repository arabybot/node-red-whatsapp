const n = msg.payload;
if (msg.statusCode !== 200 || typeof n !== 'object') {
    msg.payload = { written: msg.written, ok: false, reason: 'no answer (' + msg.statusCode + ')' };
} else if (!n.valid) {
    msg.payload = { written: msg.written, ok: false, reason: n.reason };
} else {
    msg.payload = {
        written: msg.written, ok: true, number: n.e164, type: n.type, country: n.country.name,
        network: n.network || null, whatsapp: n.whatsapp_link || null
    };
}
delete msg.headers;
return msg;

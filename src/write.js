// Takes msg.payload (the text), and if you like msg.title and msg.to.
const key = String(env.get('ARABYBOT_KEY') || '').trim();
const to = String(msg.to || env.get('ALERT_TO') || '').replace(/\D/g, '').replace(/^00/, '');

if (!key) {
    node.error('Double-click the tab and paste your ArabyBot send key in ARABYBOT_KEY', msg);
    return null;
}
if (to.length < 8) {
    node.error('Write the number in ALERT_TO or msg.to with its country code, such as 201001234567', msg);
    return null;
}

// WhatsApp refuses line breaks, tabs and long runs of spaces inside a template's variable.
function line(value, max) {
    const text = (typeof value === 'object' ? JSON.stringify(value) : String(value))
        .trim().replace(/\s*[\r\n]+\s*/g, '; ').replace(/\s+/g, ' ');
    const letters = Array.from(text);
    return letters.length > max ? letters.slice(0, max - 1).join('') + '…' : text || '-';
}

const body = {
    to: to,
    template: env.get('TEMPLATE'),
    variables: [line(msg.title || msg.topic || 'Node-RED', 120), line(msg.payload, 600)],
    // The same reference is never sent twice, so trying again after a failure is safe.
    reference: msg.reference || 'node-red-' + msg._msgid
};
if (env.get('TEMPLATE_LANGUAGE')) {
    body.language = env.get('TEMPLATE_LANGUAGE');
}

msg.attempt = 1;
msg.alert = body;
msg.payload = body;
msg.headers = { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' };
return msg;

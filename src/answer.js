// Outputs: 1 sent, 2 try again in a minute, 3 refused.
const status = Number(msg.statusCode) || 0;
const answer = typeof msg.payload === 'object' && msg.payload ? msg.payload : {};
delete msg.headers;

if (status === 200 || status === 202) {
    // 202: WhatsApp did not confirm in time. The message may have arrived, so it must not go again.
    node.status({ fill: 'green', shape: 'dot', text: status === 200 ? 'sent' : 'not confirmed yet' });
    msg.payload = { sent: status === 200, to: msg.alert.to, reference: msg.alert.reference };
    return [msg, null, null];
}
if ((status === 0 || status === 429 || status >= 500) && msg.attempt < 3) {
    node.status({ fill: 'yellow', shape: 'ring', text: 'attempt ' + msg.attempt + ' failed' });
    msg.attempt += 1;
    msg.payload = msg.alert;
    msg.headers = { Authorization: 'Bearer ' + String(env.get('ARABYBOT_KEY')).trim(), 'Content-Type': 'application/json' };
    return [null, msg, null];
}
const reason = answer.error_code ? answer.error_code + ': ' + answer.message_en : 'no answer (' + (msg.statusCode || 'network') + ')';
node.status({ fill: 'red', shape: 'dot', text: answer.error_code || 'failed' });
msg.payload = { sent: false, to: msg.alert.to, reference: msg.alert.reference, reason: reason };
return [null, null, msg];

const seen = new Set();
const good = [], bad = [];
for (const n of msg.payload) {
    if (!n.ok) {
        bad.push(n);
    } else if (!seen.has(n.number)) {
        seen.add(n.number);
        good.push(n);
    }
}
node.status({ fill: bad.length ? 'yellow' : 'green', shape: 'dot', text: good.length + ' good, ' + bad.length + ' to fix' });
return [{ payload: good }, { payload: bad }];

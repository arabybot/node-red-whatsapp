// One number in a line, as people write them: 0100 123 4567, +966 50 123 4567, ٠٥٠١٢٣٤٥٦٧
const lines = String(msg.payload).split(/\r?\n|,|;/).map(line => line.trim()).filter(Boolean);
const seen = new Set();
const numbers = lines.filter(line => !seen.has(line) && seen.add(line));

numbers.forEach((written, index) => node.send({
    written: written,
    url: 'https://arabybot.com/api/v1/phone?number=' + encodeURIComponent(written) +
        '&country=' + encodeURIComponent(env.get('COUNTRY')),
    parts: { id: msg._msgid, index: index, count: numbers.length, type: 'array' }
}));
return null;

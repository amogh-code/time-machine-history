// Pull five faces out of the portrait file, so that the start page can draw them without loading anything else.
import { readFileSync, writeFileSync } from 'node:fs';
const all = readFileSync('public/data/portraits.bin'), ids = JSON.parse(readFileSync('data/people.json', 'utf8')).map((p: any) => p.id), size = 104 * 168 / 2, who = ['lincoln', 'joan', 'galileo', 'darwin', 'curie'];
writeFileSync('src/app/startfaces.json', JSON.stringify(who.map(w => { const i = ids.indexOf(w); return all.subarray(i * size, (i + 1) * size).toString('base64'); })));

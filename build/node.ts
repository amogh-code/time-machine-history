import { readFileSync } from 'node:fs'; import { WordPiece, Finder, Reader } from '../src/core/model.ts';
export const ab = (f: string) => { const b = readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer; };
export async function models() { const wp = new WordPiece(readFileSync('public/words.txt', 'utf8').split('\n')), wasm = readFileSync('public/engine.wasm'); return { wp, finder: await Finder.load(wasm, ab('public/finder.bin'), wp), reader: await Reader.load(wasm, ab('public/reader.bin'), wp) }; }

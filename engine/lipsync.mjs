// usage: node lipsync.mjs <16k mono s16le pcm> <script text> <out.json>
import { createRequire } from 'module'; import { pathToFileURL } from 'url'; import fs from 'fs'; import path from 'path';
const base = path.resolve(import.meta.dirname, '../.studio/node/package.json');
const m = await import(pathToFileURL(createRequire(base).resolve('rhubarb-lip-sync-wasm')));
const [pcm, text, out] = process.argv.slice(2);
const r = await m.Rhubarb.getLipSync(fs.readFileSync(pcm), { dialogText: text });
fs.writeFileSync(out, JSON.stringify(r.mouthCues)); process.exit(0);

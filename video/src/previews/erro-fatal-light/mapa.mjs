// Extrai os dois caminhos do mapa aprovado (data/episodes/erro-fatal-light/mapas/mapa-kanto.svg: o Japão e Kanto, Natural
// Earth, domínio público) para mapa-kanto.paths.json. A camada redesenha a mesma geometria em cores claras.
//   node src/previews/erro-fatal-light/mapa.mjs
import {readFileSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const svg = readFileSync(path.resolve(here, '../../../../data/episodes/erro-fatal-light/mapas/mapa-kanto.svg'), 'utf8');
const paths = [...svg.matchAll(/<path ([^>]*)>/g)].map((m) => Object.fromEntries([...m[1].matchAll(/([\w-]+)="([^"]*)"/g)].map((a) => [a[1], a[2]])));
const land = paths.find((p) => p.fill === '#2a2f3a');
const kanto = paths.find((p) => p.fill === '#e0a33a');
if (!land || !kanto) throw new Error('o SVG do mapa mudou: esperava o Japão (#2a2f3a) e Kanto (#e0a33a)');
writeFileSync(path.join(here, 'mapa-kanto.paths.json'), JSON.stringify({fonte: 'mapas/mapa-kanto.svg (ativo mapa-kanto, aprovado no gate 3)',
  viewBox: [1920, 1080], japao: land.d, kanto: kanto.d}) + '\n');
console.log('mapa-kanto.paths.json:', land.d.length, '+', kanto.d.length, 'caracteres');

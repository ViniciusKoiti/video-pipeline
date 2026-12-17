// Trilha de visemas offline a partir dos tempos de palavra (tempos-fala.json), com o módulo pt-BR do TalkingHead.
// Mesma conta do TalkingHead.speakAudio (talkinghead.mjs, commit e3facf9, linhas 3135-3150): cada palavra vira
// visemas espalhados na duração dela (no máximo 200 ms por visema), cada um com subida, pico e descida.
// Uso: node visemas.js tempos-fala.json visemas.json
import { readFileSync, writeFileSync } from "node:fs";
import { LipsyncPt_br } from "./lipsync-pt_br.js";

const [entrada, saida] = process.argv.slice(2);
const tempos = JSON.parse(readFileSync(entrada, "utf8"));
const ls = new LipsyncPt_br();
const chaves = [];
for (const cena of tempos.cenas) {
  for (const p of cena.palavras) {
    const val = ls.wordsToVisemes(ls.preProcessText(p.text));
    const n = val.visemes.length;
    if (!n) continue;
    let dur = p.end_ms - p.start_ms;
    const dTotal = val.times[n - 1] + val.durations[n - 1];
    const overdrive = Math.min(dur, Math.max(0, dur - n * 150));
    const nivel = 0.6 + (overdrive / dur) * 0.4;
    dur = Math.min(dur, n * 200);
    for (let j = 0; j < n; j++) {
      const t = p.start_ms + (val.times[j] / dTotal) * dur;
      const d = (val.durations[j] / dTotal) * dur;
      const v = val.visemes[j];
      chaves.push({
        palavra: p.text, v: `viseme_${v}`,
        ts: [t - Math.min(60, (2 * d) / 3), t + Math.min(25, d / 2), t + d + Math.min(60, d / 2)].map((x) => +(x / 1000).toFixed(4)),
        val: +(v === "PP" || v === "FF" ? 0.9 : nivel).toFixed(3),
      });
    }
  }
}
writeFileSync(saida, JSON.stringify(chaves, null, 1));
console.log(`${chaves.length} visemas em ${saida}`);

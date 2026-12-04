// rig (genérico): leitor de deixas por palavra. Uma deixa é {word, scene?, after?}: a primeira vez que a palavra é dita
// (dentro da cena, se houver, e depois da deixa `after`, se houver). `word` pode ser uma lista de grafias (o Whisper
// escreve "40" para "quarenta"). Com os tempos por palavra do Whisper, o tempo é exato; sem eles, `cueFromText` reparte a
// fala da cena pelos caracteres do texto (provisório, marcado como estimado).
export const norm = (w) => w.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().replace(/[^a-z0-9]/g, '');
const forms = (word) => (Array.isArray(word) ? word : [word]).map(norm);

export function cueFromWords(words, spec, {from = -Infinity, to = Infinity, after = -Infinity} = {}) {
  const want = forms(spec.word);
  const hit = words.find((w) => want.includes(norm(w.text)) && w.from >= from && w.from < to && w.from > after
    && (!spec.scene || !w.scene || w.scene === spec.scene));
  if (!hit) throw new Error(`palavra da deixa não encontrada: ${spec.word}`);
  return hit.from;
}

// Âncora de frase (o `anchor` dos planos do roteiro): onde a sequência de palavras começa, tolerando uma palavra trocada a
// cada quatro (o Whisper escreve "pois" por "pôs", "feito" por "efeito").
export function anchorFromWords(words, anchor, {from = -Infinity, to = Infinity} = {}) {
  const want = anchor.split(/\s+/).map(norm).filter(Boolean);
  const pool = words.filter((w) => w.from >= from && w.from < to);
  const slack = Math.max(1, Math.floor(want.length / 4));
  for (let i = 0; i + want.length <= pool.length; i++) {
    const miss = want.filter((w, k) => norm(pool[i + k].text) !== w).length;
    const starts = norm(pool[i].text) === want[0] || norm(pool[i + 1]?.text ?? '') === want[1];
    if (miss <= slack && starts) return pool[i].from;
  }
  throw new Error(`âncora não encontrada: ${anchor}`);
}

// Estimativa: a fala ocupa a cena menos `lead` no começo e `tail` no fim; cada palavra começa na fração de caracteres antes dela.
export function cueFromText(text, spec, {from, to, after = -Infinity, lead = 0.15, tail = 0.6}) {
  const clean = text.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
  const tokens = [...clean.matchAll(/\S+/g)].map((m) => ({text: m[0], index: m.index}));
  const span = Math.max(0.5, to - from - lead - tail);
  const want = forms(spec.word);
  for (const t of tokens) {
    const at = from + lead + (t.index / clean.length) * span;
    if (want.includes(norm(t.text)) && at > after) return +at.toFixed(2);
  }
  throw new Error(`palavra da deixa não está no texto da cena: ${spec.word}`);
}

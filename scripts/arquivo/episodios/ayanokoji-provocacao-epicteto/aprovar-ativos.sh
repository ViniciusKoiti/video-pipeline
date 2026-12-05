#!/bin/bash
# Gate 3 do ayanokoji-provocacao-epicteto: aprova os 53 ativos em uso, um por um (vp approve --step assets --asset).
# NÃO foi rodado. O parecer do verificador sobre as imagens foi REJEITADO (parecer-imagens-1.json); B5 e B6 foram corrigidos; em B1 a B4 o dono decidiu aprovar o risco em 2026-11-04 (opção c: imagem de outro episódio sob fala que cita o episódio). Leia os grupos, apague as linhas dos ativos que você não quer e rode: bash data/episodes/ayanokoji-provocacao-epicteto/aprovar-ativos.sh
# Cada aprovação grava o seu nome (VP_REVIEWER) no review.json.
cd "$(dirname "$0")/../../.."
E=ayanokoji-provocacao-epicteto

# --- 8 gravuras e bustos do Commons (domínio público; Platão é CC-BY-2.5 e leva crédito) ---
uv run vp approve $E --step assets --asset commons-epicteto-1653
uv run vp approve $E --step assets --asset commons-epicteto-oxford-1715
uv run vp approve $E --step assets --asset commons-seneca-thevet-1584-gravura
uv run vp approve $E --step assets --asset commons-seneca-vorsterman-1638
uv run vp approve $E --step assets --asset commons-diogenes-laercio-vite-1611
uv run vp approve $E --step assets --asset commons-platao-busto-capitolini
uv run vp approve $E --step assets --asset commons-socrates-busto-pio-clementino

# --- 31 texturas de banco (Pexels e Pixabay; ilustração, nunca registro) e quadros de trailer ---
uv run vp approve $E --step assets --asset pexels-video-32716063
uv run vp approve $E --step assets --asset pexels-video-16478020
uv run vp approve $E --step assets --asset pexels-video-5234909
uv run vp approve $E --step assets --asset pexels-video-13008039
uv run vp approve $E --step assets --asset pexels-video-853819
uv run vp approve $E --step assets --asset pexels-video-2069138
uv run vp approve $E --step assets --asset pixabay-video-185096
uv run vp approve $E --step assets --asset pexels-video-7344846
uv run vp approve $E --step assets --asset pexels-video-11866140
uv run vp approve $E --step assets --asset pexels-video-8259628
uv run vp approve $E --step assets --asset pixabay-video-11722
uv run vp approve $E --step assets --asset pexels-video-4584722
uv run vp approve $E --step assets --asset pexels-video-8899427
uv run vp approve $E --step assets --asset pexels-video-5972653
uv run vp approve $E --step assets --asset pixabay-video-223266
uv run vp approve $E --step assets --asset pexels-video-28309287
uv run vp approve $E --step assets --asset pexels-video-33806161
uv run vp approve $E --step assets --asset pexels-video-15161525
uv run vp approve $E --step assets --asset pexels-video-33760951
uv run vp approve $E --step assets --asset pexels-video-11869178
uv run vp approve $E --step assets --asset pexels-video-17843646
uv run vp approve $E --step assets --asset pexels-video-7399315
uv run vp approve $E --step assets --asset pexels-video-36989632
uv run vp approve $E --step assets --asset pexels-video-9574129
uv run vp approve $E --step assets --asset pexels-video-8612112
uv run vp approve $E --step assets --asset pexels-video-6719225
uv run vp approve $E --step assets --asset pexels-video-39257121
uv run vp approve $E --step assets --asset pixabay-video-181916
uv run vp approve $E --step assets --asset pexels-video-6279429
uv run vp approve $E --step assets --asset pexels-video-9945032
uv run vp approve $E --step assets --asset pexels-video-8981833

# --- 16 citações (clipes e quadros de obra): você assume o risco de reivindicação ---
uv run vp approve $E --step assets --asset crunchyroll-trailer-ayanokoji-retrato --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-trailer-ayanokoji-parede --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-sudo-sala-ep1-s24 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono. Imagem de outro episódio sob fala sobre este trecho, por decisão do dono em 2026-11-04."
uv run vp approve $E --step assets --asset crunchyroll-video-ryuen-koenji-pos-quebra-s25 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono. Imagem de outro episódio sob fala sobre este trecho, por decisão do dono em 2026-11-04."
uv run vp approve $E --step assets --asset crunchyroll-video-koenji-esfria-s25 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-koenji-continuacao-s26 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-kushida-segredo-ep3-s27 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-chabashira-ayanokoji-terraco-s27 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono. Imagem de outro episódio sob fala sobre este trecho, por decisão do dono em 2026-11-04."
uv run vp approve $E --step assets --asset crunchyroll-video-kushida-ayanokoji-deck-s28 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono. Imagem de outro episódio sob fala sobre este trecho, por decisão do dono em 2026-11-04."
uv run vp approve $E --step assets --asset crunchyroll-video-kushida-aposta-ep8-t2-s28 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-trailer-ayanokoji-noite --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-yukimura-corredor-s30 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-cafe-horikita-kushida-ayanokoji-s31 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono. Imagem de outro episódio sob fala sobre este trecho, por decisão do dono em 2026-11-04."
uv run vp approve $E --step assets --asset crunchyroll-video-ayanokoji-confronto-ep12-t2-s31 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-trailer-ilha-escola --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."

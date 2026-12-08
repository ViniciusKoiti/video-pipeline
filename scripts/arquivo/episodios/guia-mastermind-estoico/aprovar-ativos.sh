#!/bin/bash
# Gate 3 do guia-mastermind-estoico: aprova os 65 ativos em uso, um por um (vp approve --step assets --asset).
# NÃO foi rodado. Leia os grupos, apague as linhas dos ativos que você não quer e rode: bash data/episodes/guia-mastermind-estoico/aprovar-ativos.sh
# Cada aprovação grava o seu nome (VP_REVIEWER) no review.json. Para citações, a nota registra que o risco é seu (emenda de 2026-11-03).
cd "$(dirname "$0")/../../.."
E=guia-mastermind-estoico

# --- 7 gravuras e bustos do Commons (domínio público ou CC0) ---
uv run vp approve $E --step assets --asset commons-diogenes-laercio-vite-1611
uv run vp approve $E --step assets --asset commons-seneca-thevet-1584-gravura
uv run vp approve $E --step assets --asset commons-epicteto-1653
uv run vp approve $E --step assets --asset commons-marco-aurelio-louvre
uv run vp approve $E --step assets --asset commons-marco-aurelio-cornalina-1712
uv run vp approve $E --step assets --asset commons-epicteto-oxford-1715
uv run vp approve $E --step assets --asset commons-seneca-vorsterman-1638

# --- 18 citações (clipes e quadro de obras): você assume o risco de reivindicação ---
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s01a --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s01b --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s02 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s05 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s11 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-cote-s12 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset cbs-video-mentalist-s13a --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset cbs-video-mentalist-s13b --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset cbs-video-mentalist-s13c --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset cbs-video-mentalist-s13d --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset cbs-video-mentalist-s14 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s15 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset cbs-video-mentalist-s16 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s19 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s20 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s21 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-cote-quadro-s21 --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."
uv run vp approve $E --step assets --asset crunchyroll-video-dn-trailer-s30b --notes "Citação para crítica (emenda de 2026-11-03 da ADR 007): risco de reivindicação ou strike assumido pelo dono."

# --- 40 texturas de banco (Pexels e Pixabay, ilustração) ---
uv run vp approve $E --step assets --asset pexels-video-9945032
uv run vp approve $E --step assets --asset pexels-video-7598737
uv run vp approve $E --step assets --asset pexels-video-5120399
uv run vp approve $E --step assets --asset pexels-video-10425839
uv run vp approve $E --step assets --asset pixabay-video-32384
uv run vp approve $E --step assets --asset pexels-video-2069138
uv run vp approve $E --step assets --asset pexels-video-852222
uv run vp approve $E --step assets --asset pexels-video-26569064
uv run vp approve $E --step assets --asset pexels-video-5234909
uv run vp approve $E --step assets --asset pexels-video-19150812
uv run vp approve $E --step assets --asset pexels-video-36017452
uv run vp approve $E --step assets --asset pixabay-video-26452
uv run vp approve $E --step assets --asset pexels-video-5732088
uv run vp approve $E --step assets --asset pexels-video-6711444
uv run vp approve $E --step assets --asset pexels-video-39425735
uv run vp approve $E --step assets --asset pexels-video-7756989
uv run vp approve $E --step assets --asset pexels-video-5712753
uv run vp approve $E --step assets --asset pexels-video-34581107
uv run vp approve $E --step assets --asset pexels-video-13008039
uv run vp approve $E --step assets --asset pexels-video-6032576
uv run vp approve $E --step assets --asset pixabay-video-11722
uv run vp approve $E --step assets --asset pixabay-video-3152
uv run vp approve $E --step assets --asset pexels-video-7235016
uv run vp approve $E --step assets --asset pexels-video-4320605
uv run vp approve $E --step assets --asset pexels-video-32411198
uv run vp approve $E --step assets --asset pexels-video-8903477
uv run vp approve $E --step assets --asset pexels-video-6182810
uv run vp approve $E --step assets --asset pexels-video-854162
uv run vp approve $E --step assets --asset pexels-video-19290651
uv run vp approve $E --step assets --asset pexels-video-31592458
uv run vp approve $E --step assets --asset pexels-video-34771084
uv run vp approve $E --step assets --asset pexels-video-7492695
uv run vp approve $E --step assets --asset pexels-video-8431825
uv run vp approve $E --step assets --asset pexels-video-38754631
uv run vp approve $E --step assets --asset pexels-video-6377185
uv run vp approve $E --step assets --asset pexels-video-37825698
uv run vp approve $E --step assets --asset pexels-video-4622325
uv run vp approve $E --step assets --asset pixabay-video-11186
uv run vp approve $E --step assets --asset pexels-video-15032278
uv run vp approve $E --step assets --asset pexels-video-7830742

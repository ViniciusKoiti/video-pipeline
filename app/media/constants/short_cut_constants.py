"""Constantes da montagem de um Short cortado de um longo (ADR 066); dados fixos sem I/O."""

from __future__ import annotations

from typing import Final

from app.media.models.ass_style import AssStyle


class ShortCutConstants:
    # tela inteira: a fala termina em y=1420 (base 500) e fica fora da coluna de botões (ADR 014)
    FULL_STYLES: Final = (
        AssStyle("Fala", "Inter SemiBold", 62, 5, 90, 140, 500, from_bottom=True),
        AssStyle("Pergunta", "Inter ExtraBold", 92, 6, 70, 70, 330),
    )
    # tela dividida: tudo na metade de cima, a fala logo abaixo da faixa (176 a 784) e a pergunta menor,
    # acima da cabeça do personagem
    SPLIT_STYLES: Final = (
        AssStyle("Fala", "Inter SemiBold", 62, 5, 90, 90, 800),
        AssStyle("Pergunta", "Inter ExtraBold", 64, 6, 70, 70, 50),
    )
    SPLIT_BODY: Final = (
        "[0:v]split[a][b];"
        "[a]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,boxblur=40:5,"
        "eq=brightness=-0.35:saturation=0.8[fundo];"
        "[b]scale=1080:608[faixa];"
        "[fundo][faixa]overlay=0:176,fps=30,format=yuv420p[v]"
    )
    FULL_BODY: Final = (
        "[0:v]split[a][b];"
        "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:5,"
        "eq=brightness=-0.5:saturation=0.8[fundo];"
        "[b]{band}[faixa];"
        "[fundo][faixa]overlay=(W-w)/2:(H-h)/2-120,fps=30,format=yuv420p[v]"
    )
    WIDENED_BAND: Final = "scale=-2:810,crop=1080:810"  # amplia o quadro e corta os lados
    WHOLE_BAND: Final = "scale=1080:-2"  # a largura toda do longo
    NORM: Final = "scale=in_range=auto:out_range=tv,format=yuv420p,setsar=1,fps=30"
    SOUND: Final = "aformat=sample_rates=48000:channel_layouts=stereo"
    SPLIT_CHARACTER: Final = ",crop=1080:960:0:560"  # a cabeça do personagem abaixo da pergunta
    SPLIT_SATISFYING: Final = "crop=1080:960:0:480"
    FADE_IN_S: Final = 0.12
    FADE_OUT_S: Final = 0.4
    FONTS_DIR: Final = "/usr/share/fonts/opentype/inter"
    FFMPEG: Final = ("ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-y")
    VIDEO: Final = ("-c:v", "libx264", "-crf", "18", "-preset", "medium")

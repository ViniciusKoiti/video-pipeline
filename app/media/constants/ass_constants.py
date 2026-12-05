"""Constantes da legenda ASS vertical (1080×1920); dados fixos sem I/O."""

from __future__ import annotations

from typing import Final


class AssConstants:
    HEADER: Final = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
        "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
        "MarginV,Encoding\n"
    )
    EVENTS: Final = "\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    TOP_CENTER: Final = 8  # alinhamentos do ASS, no teclado numérico
    BOTTOM_CENTER: Final = 2
    # texto branco, contorno quase preto, sombra translúcida
    COLOURS: Final = "&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1"
    ACCENT_MARK: Final = "{A}"
    WHITE_MARK: Final = "{B}"
    WHITE: Final = r"{\c&HFFFFFF&}"

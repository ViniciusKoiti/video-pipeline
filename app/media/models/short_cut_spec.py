from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ShortCutSpec:
    """O que o ffmpeg precisa para montar um Short cortado: o longo (só leitura), o trecho e o personagem
    (abertura e fecho em sequência no mesmo arquivo). Com `satisfying`, a tela é dividida."""

    source: Path
    start_s: float
    end_s: float
    character: Path
    opening_s: float
    closing_s: float
    whole_width: bool = False  # tela inteira: a largura toda do longo, em vez de ampliar e cortar os lados
    bottom_crop: float = 0.0  # fração de baixo do longo fora do quadro (legenda já queimada nele)
    satisfying: str | None = None  # vídeo da metade de baixo, relativo à pasta do Short

    @property
    def body_s(self) -> float:
        return self.end_s - self.start_s

    @property
    def total_s(self) -> float:
        return self.opening_s + self.body_s + self.closing_s

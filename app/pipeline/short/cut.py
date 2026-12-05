"""As entradas do Short cortado de um longo, conferidas antes de montar (ADR 066).

O longo é só leitura. `fonte: final` exige o gate 4 dele aprovado e ainda válido; `previa` pede o motivo no
`corte.json`. O vídeo satisfatório precisa de licença registrada e do gate 3 na pasta do Short (§2.3). A
saída nunca sobrescreve um arquivo.
"""

from __future__ import annotations

from pathlib import Path

from app.media.models.short_cut_spec import ShortCutSpec
from app.media.probe import duration_ms
from app.pipeline.constants.short_cut_constants import ShortCutInputConstants as Constants
from app.pipeline.file_hash import sha256_file
from app.pipeline.governance.gate_stamps import current_hash, legacy_hashes
from app.pipeline.models.gate_status import GateStatus
from app.pipeline.models.short_cut import ShortCut
from app.pipeline.motion_inputs import load_content
from app.pipeline.ports import ManifestStore, ReviewGate
from app.pipeline.schemas import Asset, Decision, EpisodeManifest, Step
from app.pipeline.short.cut_error import ShortCutInputError


def short_id(store: ManifestStore, folder: Path) -> str:
    resolved = folder.resolve()
    if store.path(resolved.name, "").resolve() != resolved:
        raise ShortCutInputError(f"{folder}: a pasta do Short precisa estar em data/episodes/")
    return resolved.name


def cut_window(episode: EpisodeManifest, cut: ShortCut) -> tuple[float, float]:
    """Do começo da primeira cena ao fim da última, em segundos."""
    ids = [scene.id for scene in episode.scenes]
    first, last = cut.first_and_last
    missing = [name for name in (first, last) if name not in ids]
    if missing:
        raise ShortCutInputError(f"{cut.longo}: não há cena {', '.join(missing)} no episode.json")
    if ids.index(last) < ids.index(first):
        raise ShortCutInputError(f"cenas {cut.cenas}: {last} vem antes de {first} no longo")
    return episode.scenes[ids.index(first)].start_ms / 1000, episode.scenes[ids.index(last)].end_ms / 1000


def long_render(store: ManifestStore, review: ReviewGate, cut: ShortCut) -> Path:
    name = "renders/final.mp4" if cut.fonte == "final" else "renders/preview.mp4"
    source = store.path(cut.longo, name)
    if not source.is_file():
        raise ShortCutInputError(f"{cut.longo}: falta {name}")
    if cut.fonte == "final" and not _approved(store, review, cut.longo, Step.PREVIEW, None):
        raise ShortCutInputError(
            f"{cut.longo}: o gate 4 do longo não está aprovado para o render atual (vp status {cut.longo}); "
            "para cortar da prévia, use fonte 'previa' com motivo_da_previa"
        )
    return source


def check_satisfying(store: ManifestStore, review: ReviewGate, episode_id: str, relative: str) -> None:
    asset_id = Path(relative).stem
    asset = store.read(episode_id, f"assets/{asset_id}.json", Asset)
    media = store.path(episode_id, relative)
    if not media.is_file() or asset.sha256 != sha256_file(media):
        raise ShortCutInputError(f"{relative}: o arquivo falta ou não bate com o sha256 do registro")
    if asset.license_id is None:
        raise ShortCutInputError(f"{relative}: sem licença registrada (ADR 007)")
    if not _approved(store, review, episode_id, Step.ASSETS, asset_id):
        raise ShortCutInputError(
            f"{relative}: falta o gate 3 na pasta do Short "
            f"(vp approve {episode_id} --step assets --asset {asset_id})"
        )


def character_times(folder: Path) -> tuple[float, float]:
    """Quanto duram a abertura e o fecho do personagem, conferindo que o vídeo dele cobre os dois."""
    content = load_content(folder / Constants.CONTENT_FILE)
    seconds = {scene["id"]: float(scene["durationSec"]) for scene in content.raw["scenes"]}
    names = (Constants.OPENING_SCENE, Constants.CLOSING_SCENE)
    if any(name not in seconds for name in names):
        raise ShortCutInputError(f"{Constants.CONTENT_FILE}: faltam as cenas {' e '.join(names)}")
    opening, closing = (seconds[name] for name in names)
    character = folder / Constants.CHARACTER_FILE
    if not character.is_file():
        raise ShortCutInputError(f"falta {Constants.CHARACTER_FILE} na pasta do Short (vp short juntar)")
    if duration_ms(character) / 1000 < opening + closing - Constants.TOLERANCE_S:
        raise ShortCutInputError(f"{Constants.CHARACTER_FILE} é mais curto que abertura + fecho")
    return opening, closing


def cut_spec(
    store: ManifestStore, review: ReviewGate, episode_id: str, cut: ShortCut, episode: EpisodeManifest
) -> ShortCutSpec:
    folder = store.path(episode_id, "")
    start, end = cut_window(episode, cut)
    source = long_render(store, review, cut)
    if duration_ms(source) / 1000 < end - Constants.TOLERANCE_S:
        raise ShortCutInputError(f"{cut.longo}: o render acaba antes do fim de {cut.cenas}")
    if cut.satisfatorio:
        check_satisfying(store, review, episode_id, cut.satisfatorio)
    opening, closing = character_times(folder)
    return ShortCutSpec(
        source=source.resolve(), start_s=start, end_s=end,
        character=(folder / Constants.CHARACTER_FILE).resolve(), opening_s=opening, closing_s=closing,
        whole_width=cut.enquadramento == "inteiro", bottom_crop=cut.corte_de_baixo,
        satisfying=cut.satisfatorio,
    )


def _approved(
    store: ManifestStore, review: ReviewGate, episode_id: str, step: Step, asset_id: str | None
) -> bool:
    status = GateStatus(
        step, asset_id, review.log(episode_id).latest(step, asset_id=asset_id),
        current_hash(store, episode_id, step, asset_id),
        legacy_hashes(store, episode_id, step),
    )
    return status.entry is not None and status.entry.decision is Decision.APPROVED and status.valid

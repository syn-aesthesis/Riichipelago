from dataclasses import dataclass

from ..game.choices import tile_label

@dataclass(frozen=True)
class TableSnapshot:
    round_label: str
    remaining: int
    dora: tuple[str, ...]
    names: tuple[str, ...]
    scores: tuple[int, ...]
    ponds: tuple[tuple[str, ...], ...]
    my_hand: tuple[tuple[int, str], ...]
    current_player: int


def take_snapshot(game, round_state, my_seat):
    return TableSnapshot(
        round_label=f"{game.round_wind.name} {game.round_number + 1}, honba {game.honba}",
        remaining=round_state.wall.remaining,
        dora=tuple(tile_label(t) for t in round_state.wall.dora_indicators),
        names=tuple(p.name for p in game.players),
        scores=tuple(p.score for p in game.players),
        ponds=tuple(tuple(tile_label(t) for t in p.hand.discard_pool) for p in game.players),
        my_hand=tuple((t.id, tile_label(t)) for t in game.players[my_seat].hand.closed_tiles),
        current_player=round_state.current_player,
    )
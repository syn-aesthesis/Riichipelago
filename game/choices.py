from .engine.action import Action, ActionType

HONOR_LABELS = ("E", "S", "W", "N", "Wh", "Gr", "Rd")  # index34 27 to 33

def tile_label(tile):
    """Remaps CJK ideographs to ASCII labels"""
    if tile.is_honor:
        return HONOR_LABELS[tile.index34 - 27]
    return tile.name

def list_choices(available):
    """Lists player's available actions"""
    player = available.player
    choices = []
    for t in available.can_discard:
        choices.append(Action(ActionType.DISCARD, player, tile=t))
    if available.can_riichi:
        for t in available.riichi_candidates:
            choices.append(Action(ActionType.RIICHI, player, riichi_discard=t))
    if available.can_tsumo:
        choices.append(Action(ActionType.TSUMO, player))
    if available.can_ron:
        choices.append(Action(ActionType.RON, player))
    for m in available.can_pon:
        choices.append(Action(ActionType.PON, player, meld=m))
    for m in available.can_chi:
        choices.append(Action(ActionType.CHI, player, meld=m))
    for m in available.can_daiminkan:
        choices.append(Action(ActionType.DAIMINKAN, player, meld=m))
    for tiles in available.can_ankan:
        choices.append(Action(ActionType.ANKAN, player, tile=tiles[0]))
    for t in available.can_shouminkan:
        choices.append(Action(ActionType.SHOUMINKAN, player, tile=t))
    if available.can_kyuushu:
        choices.append(Action(ActionType.KYUUSHU, player))
    if not available.can_discard:  # in response, player can always pass
        choices.append(Action(ActionType.SKIP, player))
    return choices

def describe(action):
    parts = [action.action_type.value]
    if action.tile is not None:
        parts.append(tile_label(action.tile))
    if action.riichi_discard is not None:
        parts.append(tile_label(action.riichi_discard))
    if action.meld is not None:
        parts.append(" ".join(tile_label(t) for t in action.meld.tiles))
    return " ".join(parts)
"""Tsumogiri player - always discards last drawn tile, never calls."""

from ..engine.action import Action, ActionType
from .base import Player


class TsumogiriBot(Player):
    def choose_action(self, view, available):
        if not available.can_discard:
            return Action(ActionType.SKIP, available.player)
        drawn = view.my_hand.draw_tile
        tile = drawn if drawn in available.can_discard else available.can_discard[-1]
        return Action(ActionType.DISCARD, available.player, tile=tile)
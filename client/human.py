import queue

from ..game.player.base import Player
from ..game.choices import list_choices

class MatchAborted(Exception):
    """Raised on the worker to end a match early."""

class QueuePlayer(Player):
    def __init__(self, name, loop, on_decision):
        super().__init__(name)
        self.loop = loop
        self.on_decision = on_decision
        self.answers = queue.Queue()

    def choose_action(self, view, available):
        choices = list_choices(available)
        hand = [t.name for t in view.my_hand.closed_tiles]
        self.loop.call_soon_threadsafe(self.on_decision, hand, choices)
        action = self.answers.get()
        if action is None:
            raise MatchAborted()
        return action
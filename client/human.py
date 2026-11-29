import queue

from ..game.player.base import Player
from ..game.choices import list_choices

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
        return self.answers.get()
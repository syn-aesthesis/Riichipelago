import threading
import time

from ..game.engine.game import GameConfig, GameState
from ..game.engine.event import EventBus, EventType
from ..game.engine.round import run_round
from ..game.player.base import build_game_view

class MatchRunner:
    def __init__(self, players, loop, on_event, is_tonpuu=True):
        self.players = players
        self.loop = loop
        self.on_event = on_event
        self.is_tonpuu = is_tonpuu
        self.thread = None
        self.game = None
        self.round_state = None

    def start(self):
        self.thread = threading.Thread(target=self._run, name="match", daemon=True)
        self.thread.start()

    def is_running(self):
        return self.thread is not None and self.thread.is_alive()

    def _run(self):
        config = GameConfig(is_tonpuu=self.is_tonpuu)
        player_names = [p.name for p in self.players]
        event_bus = EventBus()

        self.game = GameState(config, player_names, event_bus)

        event_bus.subscribe(EventType.TSUMO, self._on_win)
        event_bus.subscribe(EventType.RON, self._on_win)

        while not self.game.is_finished:
            self.round_state = self.game.setup_round()
            result = run_round(self.round_state, self._get_action)
            self.game.advance_round(result)

    def _get_action(self, player_idx, available):
        view = build_game_view(
            player_idx,
            self.game.players,
            self.round_state.round_wind,
            self.round_state.honba,
            self.round_state.riichi_sticks,
            self.round_state.wall.remaining,
            self.round_state.wall.dora_indicators,
            "",
            self.round_state.last_discard,
            self.round_state.last_discard_player
        )
        time.sleep(0.5)
        return self.players[player_idx].choose_action(view, available)

    def _on_win(self, event):
        self.loop.call_soon_threadsafe(self.on_event, event)


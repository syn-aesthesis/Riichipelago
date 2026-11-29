import threading

from .human import QueuePlayer, MatchAborted
from .snapshot import take_snapshot
from ..game.engine.game import GameConfig, GameState
from ..game.engine.event import EventBus, EventType
from ..game.engine.round import run_round
from ..game.player.base import build_game_view

TABLE_EVENTS = (EventType.DEAL, EventType.DRAW, EventType.DISCARD,
                EventType.CHI, EventType.PON, EventType.KAN,
                EventType.TSUMO, EventType.RON,
                EventType.EXHAUSTIVE_DRAW, EventType.ABORTIVE_DRAW)


class MatchRunner:
    def __init__(self, players, loop, on_event, on_snapshot, is_tonpuu=True):
        self.players = players
        self.loop = loop
        self.on_event = on_event
        self.on_snapshot = on_snapshot
        self.is_tonpuu = is_tonpuu
        self.thread = None
        self.game = None
        self.round_state = None
        self.stop_event = threading.Event()

    def start(self):
        self.thread = threading.Thread(target=self._run, name="match", daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        for player in self.players:
            if isinstance(player, QueuePlayer):
                player.answers.put(None)

    def is_running(self):
        return self.thread is not None and self.thread.is_alive()

    def _run(self):
        try:
            config = GameConfig(is_tonpuu=self.is_tonpuu)
            player_names = [p.name for p in self.players]
            event_bus = EventBus()

            for event_type in TABLE_EVENTS:
                event_bus.subscribe(event_type, self._post_snapshot)
            event_bus.subscribe(EventType.TSUMO, self._on_win)
            event_bus.subscribe(EventType.RON, self._on_win)

            self.game = GameState(config, player_names, event_bus)

            while not self.game.is_finished and not self.stop_event.is_set():
                self.round_state = self.game.setup_round()
                result = run_round(self.round_state, self._get_action)
                self.game.advance_round(result)
        except MatchAborted:
            return

    def _get_action(self, player_idx, available):
        if self.stop_event.is_set():
            raise MatchAborted()

        player = self.players[player_idx]
        if isinstance(player, QueuePlayer):
            self._post_snapshot()
        else:
            self.stop_event.wait(0.5)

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
        return player.choose_action(view, available)

    def _on_win(self, event):
        self.loop.call_soon_threadsafe(self.on_event, event)

    def _post_snapshot(self, event=None):
        snapshot = take_snapshot(self.game, self.round_state, 0)
        self.loop.call_soon_threadsafe(self.on_snapshot, snapshot)
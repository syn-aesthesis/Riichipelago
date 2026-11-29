from .engine.game import GameConfig, GameState
from .engine.event import EventBus, EventType
from .engine.round import run_round
from .player.greedy_ai import GreedyAI
from .player.base import build_game_view


def main():
    config = GameConfig(is_tonpuu=True)
    bus = EventBus()
    player_names = [f"Bot {i}" for i in range(1, 5)]
    players = [GreedyAI(p) for p in player_names]
    game = GameState(config, player_names, bus)

    def on_win(event):
        seat = event.data["player"]
        result = event.data["score_result"]
        print(seat, result.yaku, result.total_points)

    bus.subscribe(EventType.TSUMO, on_win)
    bus.subscribe(EventType.RON, on_win)

    def get_action(player_idx, available):
        view = build_game_view(
            player_idx,
            game.players,
            round_state.round_wind,
            round_state.honba,
            round_state.riichi_sticks,
            round_state.wall.remaining,
            round_state.wall.dora_indicators,
            "",
            round_state.last_discard,
            round_state.last_discard_player
        )
        return players[player_idx].choose_action(view, available)

    round_state = None
    while not game.is_finished:
        print(game.round_wind.name, game.round_number + 1, game.honba)
        round_state = game.setup_round()
        result = run_round(round_state, get_action)
        print("Winners:", result.winners, " | Loser:", result.loser)
        print("Draw?", result.is_draw, result.draw_type)
        print("Scores (net):", result.score_changes)
        print()
        game.advance_round(result)

    print("Scores (final):", game.final_scores)


if __name__ == "__main__":
    main()

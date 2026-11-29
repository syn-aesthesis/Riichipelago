from kvui import GameManager

from kivy.lang import Builder

from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.label import MDLabel
from kivymd.uix.scrollview import MDScrollView
from kivy.uix.image import Image

from ..game.engine.action import ActionType
from ..game.choices import describe
from .assets import read_bytes, tile_texture

class ProgressView(MDScrollView):
    def refresh(self, lines: list[str]) -> None:
        rows = self.ids.rows
        rows.clear_widgets()
        for line in lines:
            rows.add_widget(MDLabel(text=line, size_hint_y=None, height=28))

class TableView(MDBoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.on_choose = None
        self.on_new_match = None

    def new_match(self):
        if self.on_new_match is not None:
            self.on_new_match()

    def show(self, snapshot, choices):
        if snapshot is None:
            self.ids.info.text = "No match yet."
            for box in (self.ids.ponds, self.ids.hand, self.ids.actions):
                box.clear_widgets()
            return

        self.ids.info.text = f"{snapshot.round_label} | wall {snapshot.remaining} | dora {','.join(snapshot.dora)}"

        self.ids.ponds.clear_widgets()
        for i in range(4):
            marker = "> " if i == snapshot.current_player else "  "
            text = f"{marker}{snapshot.names[i]} ({snapshot.scores[i]}): {' '.join(snapshot.ponds[i])}"
            self.ids.ponds.add_widget(MDLabel(text=text, adaptive_height=True))

        self.ids.hand.clear_widgets()
        discards = {a.tile.id: a for a in choices if a.action_type == ActionType.DISCARD}
        for tile_id, name in snapshot.my_hand:
            button = MDButton(MDButtonText(text=name), style="outlined")
            if tile_id not in discards:
                button.disabled = True
            else:
                button.bind(on_release=lambda _button, action=discards[tile_id]: self.on_choose(action))
            self.ids.hand.add_widget(button)

        self.ids.actions.clear_widgets()
        for choice in choices:
            if choice.action_type != ActionType.DISCARD:
                button = MDButton(MDButtonText(text=describe(choice)), style="filled")
                button.bind(on_release=lambda _button, action=choice: self.on_choose(action))
                self.ids.actions.add_widget(button)


Builder.load_string(read_bytes("assets/riichi.kv").decode("utf-8"))


class RiichiManager(GameManager):
    base_title = "Riichipelago Client"
    logging_pairs = GameManager.logging_pairs + [
        ("Riichipelago", "Game Log")
    ]
    progress_view: ProgressView

    def build(self):
        container = super().build()

        self.progress_view = ProgressView()
        self.add_client_tab("Progress", self.progress_view)

        self.table_view = TableView()
        self.table_view.on_choose = self.ctx.choose
        self.table_view.on_new_match = self.ctx.start_match
        self.add_client_tab("Table", self.table_view)

        self.ctx.refresh_ui()

        return container
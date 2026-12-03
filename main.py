import json
from pathlib import Path
from datetime import datetime

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.core.window import Window
from kivy.utils import get_color_from_hex

BG = get_color_from_hex("#F4F6F8")
PANEL = get_color_from_hex("#FFFFFF")
INK = get_color_from_hex("#202A35")
MUTED = get_color_from_hex("#718096")
ACCENT = get_color_from_hex("#167D8D")
ACCENT_DARK = get_color_from_hex("#116675")
LINE = get_color_from_hex("#E4E9ED")
GREEN = get_color_from_hex("#2D8A68")


class MijnLijstApp(App):
    title = "Mijn lijst"

    def build(self):
        Window.clearcolor = BG
        self.items = []
        self.show_done = False
        self.data_file = Path(self.user_data_dir) / "mijn_lijst.json"
        self.load_data()

        root = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(12))
        header = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(88), spacing=dp(2))
        header.add_widget(Label(text="[b]MIJN LIJST[/b]", markup=True, color=ACCENT,
                                font_size="13sp", halign="left", valign="middle"))
        header.add_widget(Label(text="[b]Alles op een rij.[/b]", markup=True, color=INK,
                                font_size="25sp", halign="left", valign="middle"))
        header.add_widget(Label(text="Een rustige plek voor taken, aandachtspunten en ideeën.",
                                color=MUTED, font_size="12sp", halign="left", valign="middle"))
        for w in header.children:
            w.bind(size=lambda obj, val: setattr(obj, "text_size", (val[0], None)))
        root.add_widget(header)

        add_row = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        self.entry = TextInput(hint_text="Nieuwe taak of aandachtspunt…", multiline=False,
                               size_hint_x=1, padding=(dp(12), dp(14)),
                               background_normal="", background_active="",
                               background_color=PANEL, foreground_color=INK,
                               cursor_color=ACCENT, hint_text_color=MUTED)
        self.entry.bind(on_text_validate=lambda *_: self.add_item())
        add_row.add_widget(self.entry)
        add_btn = self.make_button("＋", ACCENT, width=dp(54))
        add_btn.bind(on_release=lambda *_: self.add_item())
        add_row.add_widget(add_btn)
        root.add_widget(add_row)

        bar = BoxLayout(size_hint_y=None, height=dp(42))
        self.count_label = Label(color=INK, font_size="13sp", halign="left", valign="middle")
        self.count_label.bind(size=lambda obj, val: setattr(obj, "text_size", val))
        bar.add_widget(self.count_label)
        self.filter_btn = self.make_button("Toon afgerond", BG, text_color=ACCENT, width=dp(142))
        self.filter_btn.bind(on_release=lambda *_: self.toggle_filter())
        bar.add_widget(self.filter_btn)
        root.add_widget(bar)

        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        self.rows = GridLayout(cols=1, spacing=dp(2), size_hint_y=None, padding=(dp(10), dp(8)))
        self.rows.bind(minimum_height=self.rows.setter("height"))
        self.scroll.add_widget(self.rows)
        root.add_widget(self.scroll)

        self.status = Label(text="Gegevens worden automatisch op deze telefoon bewaard.",
                            color=MUTED, font_size="10sp", size_hint_y=None, height=dp(24),
                            halign="left", valign="middle")
        self.status.bind(size=lambda obj, val: setattr(obj, "text_size", val))
        root.add_widget(self.status)

        self.render()
        return root

    def make_button(self, text, bg, text_color=(1, 1, 1, 1), width=None):
        btn = Button(text=text, size_hint_x=None if width else 1,
                     width=width or 0, size_hint_y=None, height=dp(44),
                     background_normal="", background_down="",
                     background_color=bg, color=text_color,
                     font_size="14sp")
        return btn

    def load_data(self):
        try:
            if self.data_file.exists():
                raw = json.loads(self.data_file.read_text(encoding="utf-8"))
                self.items = raw if isinstance(raw, list) else []
        except Exception:
            self.items = []

    def save_data(self):
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        temp = self.data_file.with_suffix(".tmp")
        temp.write_text(json.dumps(self.items, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(self.data_file)
        self.status.text = "Automatisch opgeslagen op deze telefoon."

    def add_item(self):
        value = self.entry.text.strip()
        if not value:
            return
        self.items.insert(0, {
            "text": value, "done": False,
            "created": datetime.now().isoformat(timespec="seconds")
        })
        self.entry.text = ""
        self.save_data()
        self.render()

    def toggle_filter(self):
        self.show_done = not self.show_done
        self.filter_btn.text = "Toon openstaand" if self.show_done else "Toon afgerond"
        self.render()

    def set_done(self, item, value):
        item["done"] = value
        self.save_data()
        self.render()

    def confirm_delete(self, item):
        content = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(12))
        content.add_widget(Label(text="Wil je dit item definitief verwijderen?",
                                 color=INK, halign="center"))
        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        popup = Popup(title="Verwijderen", content=content, size_hint=(0.86, None),
                      height=dp(170), auto_dismiss=True)
        cancel = self.make_button("Annuleren", BG, text_color=INK)
        cancel.bind(on_release=popup.dismiss)
        delete = self.make_button("Verwijderen", ACCENT)
        def do_delete(*_):
            if item in self.items:
                self.items.remove(item)
                self.save_data()
                self.render()
            popup.dismiss()
        delete.bind(on_release=do_delete)
        actions.add_widget(cancel)
        actions.add_widget(delete)
        content.add_widget(actions)
        popup.open()

    def render(self):
        self.rows.clear_widgets()
        open_count = sum(not bool(x.get("done", False)) for x in self.items)
        done_count = len(self.items) - open_count
        self.count_label.text = f"{open_count} openstaand  ·  {done_count} afgerond"
        shown = [x for x in self.items if bool(x.get("done")) == self.show_done]
        if not shown:
            message = "Nog geen afgeronde items." if self.show_done else "Je lijst is nog leeg.\nVoeg hierboven je eerste item toe."
            self.rows.add_widget(Label(text=message, color=MUTED, halign="center",
                                       valign="middle", size_hint_y=None, height=dp(130)))
            return

        for item in shown:
            row = BoxLayout(size_hint_y=None, height=dp(66), spacing=dp(7), padding=(dp(2), dp(5)))
            done = bool(item.get("done"))
            check = self.make_button("✓" if done else "○", PANEL,
                                     text_color=GREEN if done else ACCENT, width=dp(42))
            check.bind(on_release=lambda _btn, it=item, v=not done: self.set_done(it, v))
            row.add_widget(check)

            label = Label(text=item.get("text", ""), color=MUTED if done else INK,
                          font_size="14sp", halign="left", valign="middle",
                          markup=False, shorten=False)
            label.bind(size=lambda obj, val: setattr(obj, "text_size", (val[0], None)))
            row.add_widget(label)

            delete = self.make_button("×", PANEL, text_color=MUTED, width=dp(38))
            delete.bind(on_release=lambda _btn, it=item: self.confirm_delete(it))
            row.add_widget(delete)
            self.rows.add_widget(row)


if __name__ == "__main__":
    MijnLijstApp().run()

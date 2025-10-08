import sys
import traceback
from pathlib import Path
import secrets
import random

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.togglebutton import ToggleButton
from kivy.graphics import Color, Rectangle
from kivy.core.audio import SoundLoader
from kivy.uix.widget import Widget

# Ensure local src folder is on sys.path so core.generator imports reliably
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

try:
    from core.generator import PasswordGenerator
except Exception as e:
    print("Failed to import core.generator:", e)
    traceback.print_exc()
    sys.exit(1)


class PasswordGeneratorApp(App):
    def build(self):
        self.title = "Password Generator"

        # larger padding/spacing so UI elements are bigger and easier to tap/read
        root = BoxLayout(orientation="vertical", padding=16, spacing=12)

        # Blue full-window background
        with root.canvas.before:
            Color(0.04, 0.12, 0.26, 1)
            self._bg_rect = Rectangle(pos=root.pos, size=root.size)

        def _update_bg(*_):
            self._bg_rect.pos = root.pos
            self._bg_rect.size = root.size

        root.bind(pos=_update_bg, size=_update_bg)

        # Anchor content to center so UI is vertically centered
        from kivy.uix.anchorlayout import AnchorLayout
        anchor = AnchorLayout(anchor_x="center", anchor_y="center")

        # content box will size to fit controls and stay near top
        content = BoxLayout(orientation="vertical", size_hint=(0.98, None), spacing=12)
        # compute a reasonable height that keeps everything together near the top
        content.height = 64 + 28 + 80 + 140 + 28 + 24  # header + label + result + controls + status + padding

        # Header (bigger)
        header = Label(text="Password Generator By Gooning", size_hint=(1, None), height=64, font_size=26)
        header.color = (0.86, 0.95, 1, 1)
        content.add_widget(header)

        # Result label + output
        label = Label(text="Generated Password:", size_hint=(1, None), height=28, font_size=16)
        label.color = (0.78, 0.93, 1, 1)
        content.add_widget(label)

        # Result TextInput: bigger and more readable
        self.result_output = TextInput(readonly=True, multiline=False, size_hint=(1, None), height=80, font_size=20)
        try:
            self.result_output.background_normal = 'atlas://data/images/defaulttheme/textinput'
            self.result_output.background_active = 'atlas://data/images/defaulttheme/textinput_focus'
        except Exception:
            self.result_output.background_normal = None
            self.result_output.background_active = None
        self.result_output.background_color = (0.92, 0.97, 1, 1)
        self.result_output.foreground_color = (0.04, 0.08, 0.18, 1)
        content.add_widget(self.result_output)

        # Controls row: larger to give space for bigger buttons/inputs
        controls = BoxLayout(orientation="horizontal", size_hint=(1, None), height=140, spacing=12)

        # Left: length square options - use size_hint_x so layout adapts
        lengths = [8, 12, 16, 20, 24]
        self.length_buttons = {}
        self.selected_length = 20

        left = BoxLayout(orientation="vertical", size_hint_x=0.46, spacing=8)
        left_title = Label(text="Select length", size_hint=(1, None), height=28, font_size=14)
        left_title.color = (0.86, 0.95, 1, 1)
        left.add_widget(left_title)

        # grid fills left area; buttons expand equally and are larger
        length_grid = GridLayout(cols=len(lengths), spacing=10, size_hint=(1, None), height=100)
        def on_length_toggle(instance):
            try:
                self.selected_length = int(instance.text)
                for n, b in self.length_buttons.items():
                    b.state = 'down' if b is instance else 'normal'
                    if b.state == 'down':
                        b.background_color = (0.06, 0.6, 0.95, 1); b.color = (0, 0, 0, 1)
                    else:
                        b.background_color = (0.14, 0.18, 0.28, 1); b.color = (0.9, 0.95, 1, 1)
            except Exception:
                pass

        for n in lengths:
            state = 'down' if n == self.selected_length else 'normal'
            btn = ToggleButton(text=str(n), group='length', state=state,
                               size_hint=(1, None), height=100, font_size=18)
            btn.background_normal = ''
            btn.background_down = ''
            if state == 'down':
                btn.background_color = (0.06, 0.6, 0.95, 1); btn.color = (0, 0, 0, 1)
            else:
                btn.background_color = (0.14, 0.18, 0.28, 1); btn.color = (0.9, 0.95, 1, 1)
            btn.bind(on_release=on_length_toggle)
            self.length_buttons[n] = btn
            length_grid.add_widget(btn)

        left.add_widget(length_grid)
        controls.add_widget(left)

        # Middle: favorite word input (bigger)
        middle = BoxLayout(orientation="vertical", size_hint_x=0.34, spacing=8)
        mid_label = Label(text="Type your favorite word", size_hint=(1, None), height=28, font_size=14)
        mid_label.color = (0.86, 0.95, 1, 1)
        middle.add_widget(mid_label)
        self.prefill_input = TextInput(hint_text="favorite word", multiline=False, size_hint=(1, None), height=100, font_size=18)
        self.prefill_input.background_color = (0.96, 0.98, 1, 1)
        self.prefill_input.foreground_color = (0.04, 0.08, 0.18, 1)
        middle.add_widget(self.prefill_input)
        controls.add_widget(middle)

        # Right: lock options (including 'Lock front') + generate button - larger and stacked
        right = BoxLayout(orientation="vertical", size_hint_x=0.20, spacing=10)

        # spacer to push the lock controls down so "Lock front" doesn't overflow vertically
        right.add_widget(Widget(size_hint_y=0.12))

        # Lock front toggle — when down, favorite word is locked at the front (position 0)
        self.front_toggle = ToggleButton(
            text="Lock front",
            state="normal",
            size_hint=(1, None),
            height=24,
            font_size=16
        )
        self.front_toggle.background_normal = ''
        self.front_toggle.background_down = ''
        self.front_toggle.background_color = (0.12, 0.3, 0.56, 1)
        self.front_toggle.color = (1, 1, 1, 1)
        def _update_front_bg(instance, value):
            instance.background_color = (0.06, 0.45, 0.85, 1) if value == 'down' else (0.12, 0.3, 0.56, 1)
        self.front_toggle.bind(state=_update_front_bg)
        right.add_widget(self.front_toggle)

        # Existing: contiguous block lock toggle (keep letters together)
        self.lock_toggle = ToggleButton(text="Lock word", state="down", size_hint=(1, None), height=56, font_size=16)
        self.lock_toggle.background_normal = ''; self.lock_toggle.background_down = ''
        self.lock_toggle.background_color = (0.06, 0.45, 0.85, 1) if self.lock_toggle.state == 'down' else (0.12, 0.3, 0.56, 1)
        self.lock_toggle.color = (1, 1, 1, 1)
        def _update_lock_bg(instance, value):
            instance.background_color = (0.06, 0.45, 0.85, 1) if value == 'down' else (0.12, 0.3, 0.56, 1)
        self.lock_toggle.bind(state=_update_lock_bg)
        right.add_widget(self.lock_toggle)

        # Generate button
        gen_btn = Button(text="Generate", size_hint=(1, None), height=56, font_size=18)
        gen_btn.background_normal = ''; gen_btn.background_color = (0.06, 0.6, 0.95, 1); gen_btn.color = (0.02, 0.02, 0.02, 1)
        gen_btn.bind(on_press=self.generate_password)
        right.add_widget(gen_btn)

        controls.add_widget(right)

        content.add_widget(controls)

        # Status line (bigger)
        self.status = Label(text="Ready", size_hint=(1, None), height=28, font_size=14)
        self.status.color = (0.86, 0.95, 1, 1)
        content.add_widget(self.status)

        anchor.add_widget(content)
        root.add_widget(anchor)

        # load two optional sounds from src folder:
        # - click.wav         (plays every time)
        # - special.wav       (plays with ~10% chance)
        self.primary_sound = None
        self.bonus_sound = None
        try:
            primary_path = SRC_DIR / "click.wav"
            if primary_path.exists():
                self.primary_sound = SoundLoader.load(str(primary_path))
        except Exception:
            self.primary_sound = None
        try:
            bonus_path = SRC_DIR / "special.wav"
            if bonus_path.exists():
                self.bonus_sound = SoundLoader.load(str(bonus_path))
        except Exception:
            self.bonus_sound = None

        return root

    def generate_password(self, *args):
        # play primary sound and occasionally play bonus sound (10% chance)
        try:
            if getattr(self, "primary_sound", None):
                try:
                    self.primary_sound.stop()
                    self.primary_sound.play()
                except Exception:
                    pass
            # 10% chance for bonus sound
            if getattr(self, "bonus_sound", None) and random.random() < 0.10:
                try:
                    self.bonus_sound.stop()
                    self.bonus_sound.play()
                except Exception:
                    pass
        except Exception:
            # don't block generation on sound errors
            pass

        try:
            # get length from the square options
            length = getattr(self, "selected_length", None)
            if not isinstance(length, int):
                # fallback: find the button in down state
                length = None
                for n, b in getattr(self, "length_buttons", {}).items():
                    if getattr(b, "state", None) == "down":
                        length = n
                        break
            if not isinstance(length, int):
                length = 20

            generator = PasswordGenerator()

            prefill_raw = (self.prefill_input.text or "").strip()
            # keep only allowed characters
            prefill = ''.join(ch for ch in prefill_raw if ch in generator.alphabet)
            removed = len(prefill_raw) - len(prefill)

            lock_front = getattr(self, "front_toggle", None) and self.front_toggle.state == "down"
            lock_block = getattr(self, "lock_toggle", None) and self.lock_toggle.state == "down"

            # If lock_front enabled -> place favorite word at front (start)
            if lock_front:
                if len(prefill) == 0:
                    pwd = ''.join(secrets.choice(generator.alphabet) for _ in range(length))
                    self.result_output.text = pwd
                    self.status.text = "Generated (random)"
                    return
                if len(prefill) > length:
                    self.result_output.text = "Prefill too long"
                    self.status.text = "Error"
                    return
                remaining = length - len(prefill)
                extras = [secrets.choice(generator.alphabet) for _ in range(remaining)]
                combined = list(prefill) + extras
                pwd = ''.join(combined)
                self.result_output.text = pwd
                self.status.text = f"Generated ({length}) [locked front]"
                if removed:
                    self.status.text += f" — {removed} invalid char(s) removed"
                return

            # contiguous block lock (existing behavior, insert at random position)
            if lock_block:
                if len(prefill) == 0:
                    pwd = ''.join(secrets.choice(generator.alphabet) for _ in range(length))
                    self.result_output.text = pwd
                    self.status.text = "Generated (random)"
                    return
                if len(prefill) > length:
                    self.result_output.text = "Prefill too long"
                    self.status.text = "Error"
                    return
                remaining = length - len(prefill)
                extras = [secrets.choice(generator.alphabet) for _ in range(remaining)]
                insert_pos = secrets.randbelow(len(extras) + 1)
                combined = extras[:insert_pos] + list(prefill) + extras[insert_pos:]
                pwd = ''.join(combined)
                self.result_output.text = pwd
                self.status.text = f"Generated ({length})"
                if removed:
                    self.status.text += f" — {removed} invalid char(s) removed"
                return

            # non-locked: include prefill letters, fill remaining and shuffle
            if len(prefill) > length:
                self.result_output.text = "Prefill too long"
                self.status.text = "Error"
                return
            remaining = length - len(prefill)
            extras = [secrets.choice(generator.alphabet) for _ in range(remaining)]
            combined = list(prefill) + extras
            random.SystemRandom().shuffle(combined)
            pwd = ''.join(combined)
            self.result_output.text = pwd
            self.status.text = f"Generated ({length})"
            if removed:
                self.status.text += f" — {removed} invalid char(s) removed"

        except Exception as e:
            self.result_output.text = f"Error: {e}"
            self.status.text = "Error"
            print("Error generating password:", e)
            traceback.print_exc()


if __name__ == "__main__":
    PasswordGeneratorApp().run()
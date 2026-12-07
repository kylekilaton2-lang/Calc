from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle
from kivy.properties import ListProperty, StringProperty
from kivy.core.image import Image as CoreImage
import random, os, math, wave, struct

# --- SOUND FILE - tiny click ---
try:
    if not os.path.exists("click.wav"):
        with wave.open("click.wav", "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
            for i in range(1500):
                val = int(8000 * math.sin(2 * math.pi * 1200 * i / 44100) * (1 - i/1500))
                w.writeframes(struct.pack('<h', val))
except:
    pass

try:
    from kivy.core.audio import SoundLoader
    click_sound = SoundLoader.load("click.wav")
except:
    click_sound = None

try:
    from plyer import vibrator
    def vibrate():
        try: vibrator.vibrate(0.02)
        except: pass
except:
    def vibrate(): pass

# --- TEXTURES ---
try:
    from PIL import Image as PILImage, ImageDraw
    def make_texture(filename, base, line_color, style):
        img = PILImage.new("RGB", (256, 256), base)
        draw = ImageDraw.Draw(img)
        for _ in range(800):
            x, y = random.randint(0, 255), random.randint(0, 255)
            draw.point((x, y), fill=(max(0, base[0]-20), max(0, base[1]-20), max(0, base[2]-20)))
        if style == "paper":
            for y in range(0, 256, 32):
                draw.line([(0, y), (256, y)], fill=line_color, width=2)
            draw.line([(40, 0), (40, 256)], fill=(255, 150, 150), width=2)
        elif style == "grid":
            for x in range(0, 256, 32):
                draw.line([(x, 0), (x, 256)], fill=line_color, width=1)
            for y in range(0, 256, 32):
                draw.line([(0, y), (256, y)], fill=line_color, width=1)
        elif style == "leather":
            for _ in range(300):
                x, y = random.randint(0,255), random.randint(0,255)
                draw.ellipse([x, y, x+6, y+3], fill=line_color)
        img.save(filename)
    make_texture("paper.png", (255, 250, 235), (180, 210, 255), "paper")
    make_texture("neon.png", (15, 15, 35), (0, 255, 255), "grid")
    make_texture("noir.png", (40, 0, 0), (80, 0, 0), "leather")
except:
    pass

class RoundedButton(Button):
    bg_color = ListProperty((0.2, 0.2, 0.2, 1))
    radius = ListProperty([20])
    tex_path = StringProperty("")
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0, 0, 0, 0)
        self.draw_bg()
        self.bind(pos=self.draw_bg, size=self.draw_bg, bg_color=self.draw_bg, tex_path=self.draw_bg)
    def draw_bg(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(1, 1, 1, 1)
            tex = None
            if self.tex_path and os.path.exists(self.tex_path):
                try: tex = CoreImage(self.tex_path).texture
                except: tex = None
            Color(*self.bg_color)
            RoundedRectangle(pos=self.pos, size=self.size, radius=self.radius, texture=tex)

class Calculator(App):
    def build(self):
        self.muted = False
        self.history = []
        self.sci_mode = False
        self.raw_expr = "0"
        self.themes = {
            "Cyber Neon": {"display_bg": (0.08, 0.08, 0.15, 1), "display_fg": (0, 1, 1, 1),
                "num_bg": (0.4, 0.4, 0.6, 1), "num_fg": (1, 0.2, 0.8, 1),
                "op_bg": (0.3, 0.9, 0.9, 1), "op_fg": (0, 0, 0, 1),
                "util_bg": (0.7, 0.4, 1, 1), "util_fg": (1, 1, 1, 1),
                "radius": [18], "tex": "neon.png"},
            "Cream / Pastel": {"display_bg": (1, 0.98, 0.92, 1), "display_fg": (0.3, 0.3, 0.35, 1),
                "num_bg": (1, 0.9, 0.9, 1), "num_fg": (0.3, 0.3, 0.3, 1),
                "op_bg": (0.8, 0.9, 1, 1), "op_fg": (0.2, 0.2, 0.2, 1),
                "util_bg": (1, 0.95, 0.6, 1), "util_fg": (0.3, 0.3, 0.3, 1),
                "radius": [28], "tex": "paper.png"},
            "Blood / Noir Red": {"display_bg": (0.05, 0, 0, 1), "display_fg": (1, 1, 1, 1),
                "num_bg": (0.6, 0.2, 0.2, 1), "num_fg": (1, 1, 1, 1),
                "op_bg": (0.9, 0.2, 0.2, 1), "op_fg": (1, 1, 1, 1),
                "util_bg": (0.3, 0.3, 0.3, 1), "util_fg": (1, 0, 0, 1),
                "radius": [12], "tex": "noir.png"},
        }
        self.buttons_dict = {}
        main = BoxLayout(orientation='vertical', padding=8, spacing=8)

        # TOP BAR: settings, history, sci, sound
        top_bar = BoxLayout(orientation='horizontal', size_hint=(1, 0.08), spacing=6)
        self.settings_btn = Button(text="...", font_size=36, bold=True, size_hint=(None, None), size=(72, 72),
            background_normal='', background_color=(0.5, 0.5, 0.5, 0.5), color=(1, 1, 1, 1))
        self.settings_btn.bind(on_press=self.open_settings)
        top_bar.add_widget(self.settings_btn)
        self.hist_btn = Button(text="HIST", font_size=22, bold=True, size_hint=(None, None), size=(110, 72),
            background_normal='', background_color=(0.4, 0.4, 0.4, 0.7), color=(1, 1, 1, 1))
        self.hist_btn.bind(on_press=self.open_history)
        top_bar.add_widget(self.hist_btn)
        self.sci_btn = Button(text="SCI", font_size=22, bold=True, size_hint=(None, None), size=(90, 72),
            background_normal='', background_color=(0.4, 0.4, 0.4, 0.7), color=(1, 1, 1, 1))
        self.sci_btn.bind(on_press=self.toggle_sci)
        top_bar.add_widget(self.sci_btn)
        self.sound_btn = Button(text="🔊", font_size=28, size_hint=(None, None), size=(72, 72),
            background_normal='', background_color=(0.4, 0.4, 0.4, 0.7), color=(1, 1, 1, 1))
        self.sound_btn.bind(on_press=self.toggle_sound)
        top_bar.add_widget(self.sound_btn)
        top_bar.add_widget(Label(text="", size_hint=(1, 1)))
        main.add_widget(top_bar)

        self.display = TextInput(text='0', font_size=120, halign='right', size_hint=(1, 0.30), readonly=True,
            background_color=(1, 0.98, 0.92, 1), foreground_color=(0.3, 0.3, 0.35, 1), padding=[10, 20, 10, 20])
        main.add_widget(self.display)

        # SCIENTIFIC GRID - hidden at first
        self.sci_grid = GridLayout(cols=5, spacing=6, size_hint=(1, 0.12), opacity=0, disabled=True)
        sci_buttons = ["sin", "cos", "tan", "√", "^", "π", "(", ")", "!", "ln"]
        self.sci_dict = {}
        for b in sci_buttons:
            btn = RoundedButton(text=b, font_size=36, bold=True, bg_color=(0.5, 0.5, 0.5, 1))
            btn.bind(on_press=self.on_sci)
            self.sci_dict[b] = btn
            self.sci_grid.add_widget(btn)
        main.add_widget(self.sci_grid)

        grid = GridLayout(cols=4, spacing=8, size_hint=(1, 0.50))
        buttons = ["C", "DEL", "%", "/", "7", "8", "9", "×", "4", "5", "6", "-", "1", "2", "3", "+", "0", ".", "±", "="]
        for b in buttons:
            btn = RoundedButton(text=b, font_size=76, bold=True, bg_color=(0.5, 0.5, 0.5, 1))
            btn.bind(on_press=self.on_press)
            self.buttons_dict[b] = btn
            grid.add_widget(btn)
        main.add_widget(grid)
        self.apply_theme("Cream / Pastel")
        return main

    def play_click(self, is_equal=False):
        if self.muted: return
        try:
            if click_sound: click_sound.play()
        except: pass
        if is_equal:
            vibrate()

    def format_number(self, text):
        # Add commas to numbers: 1000000 -> 1,000,000
        try:
            if "." in text:
                whole, dec = text.split(".", 1)
                whole_clean = whole.replace(",", "").replace("-", "")
                formatted = f"{int(whole_clean):,}" if whole_clean.isdigit() else whole
                if whole.startswith("-"): formatted = "-" + formatted
                return formatted + "." + dec
            else:
                clean = text.replace(",", "")
                if clean.lstrip("-").isdigit():
                    return f"{int(clean):,}"
        except: pass
        return text

    def update_display(self):
        # Show formatted version
        expr = self.raw_expr
        # format only if it's a plain number
        if expr.replace(".", "").replace("-", "").replace(",", "").isdigit():
            self.display.text = self.format_number(expr.replace(",", ""))
        else:
            # format numbers inside expression
            self.display.text = expr

    def toggle_sci(self, instance):
        self.play_click()
        self.sci_mode = not self.sci_mode
        self.sci_grid.opacity = 1 if self.sci_mode else 0
        self.sci_grid.disabled = not self.sci_mode
        self.sci_btn.text = "SCI ON" if self.sci_mode else "SCI"
        self.sci_btn.background_color = (0, 0.8, 0, 0.7) if self.sci_mode else (0.4, 0.4, 0.4, 0.7)

    def toggle_sound(self, instance):
        self.muted = not self.muted
        self.sound_btn.text = "🔇" if self.muted else "🔊"
        self.play_click()

    def open_history(self, instance):
        self.play_click()
        box = BoxLayout(orientation='vertical', spacing=8, padding=10)
        if not self.history:
            box.add_widget(Label(text="No history yet", font_size=32, color=(1,1,1,1)))
        else:
            scroll = ScrollView(size_hint=(1, 1))
            inner = BoxLayout(orientation='vertical', spacing=8, size_hint_y=None)
            inner.bind(minimum_height=inner.setter('height'))
            for h in reversed(self.history[-20:]):
                b = Button(text=h, font_size=32, size_hint_y=None, height=70,
                           background_normal='', background_color=(0.3,0.3,0.3,1), color=(1,1,1,1))
                b.bind(on_press=lambda x, val=h: self.use_history(val))
                inner.add_widget(b)
            scroll.add_widget(inner)
            box.add_widget(scroll)
        clear = Button(text="CLEAR HISTORY", font_size=32, size_hint=(1, 0.15), background_normal='', background_color=(0.8,0,0,1), color=(1,1,1,1))
        clear.bind(on_press=self.clear_history)
        box.add_widget(clear)
        self.hist_popup = Popup(title="History", title_size=36, content=box, size_hint=(0.9, 0.8))
        self.hist_popup.open()

    def use_history(self, val):
        try: self.hist_popup.dismiss()
        except: pass
        result = val.split("=")[-1].strip().replace(",", "")
        self.raw_expr = result
        self.update_display()

    def clear_history(self, instance):
        self.history = []
        try: self.hist_popup.dismiss()
        except: pass

    def apply_theme(self, name):
        t = self.themes[name]
        self.display.background_color = t["display_bg"]
        self.display.foreground_color = t["display_fg"]
        for b, btn in self.buttons_dict.items():
            btn.radius = t["radius"]; btn.tex_path = t["tex"]
            if b in ["/", "×", "-", "+", "="]: btn.bg_color = t["op_bg"]; btn.color = t["op_fg"]
            elif b in ["C", "DEL", "%", "±"]: btn.bg_color = t["util_bg"]; btn.color = t["util_fg"]
            else: btn.bg_color = t["num_bg"]; btn.color = t["num_fg"]
        for b, btn in self.sci_dict.items():
            btn.radius = t["radius"]; btn.tex_path = t["tex"]; btn.bg_color = t["util_bg"]; btn.color = t["util_fg"]

    def open_settings(self, instance):
        self.play_click()
        box = BoxLayout(orientation='vertical', spacing=12, padding=15)
        for name in self.themes.keys():
            b = Button(text=name, font_size=48, bold=True, size_hint=(1, 0.33),
                       background_normal='', background_color=(0.3, 0.3, 0.3, 1), color=(1, 1, 1, 1))
            b.bind(on_press=lambda x, n=name: self.choose_theme(n))
            box.add_widget(b)
        self.popup = Popup(title="Choose Theme", title_size=36, content=box, size_hint=(0.9, 0.7))
        self.popup.open()

    def choose_theme(self, name):
        self.apply_theme(name)
        self.popup.dismiss()

    def on_sci(self, instance):
        self.play_click()
        t = instance.text
        cur = self.raw_expr
        if cur == "0": cur = ""
        try:
            if t == "sin": self.raw_expr = str(math.sin(math.radians(float(cur)))) if cur else "0"
            elif t == "cos": self.raw_expr = str(math.cos(math.radians(float(cur)))) if cur else "0"
            elif t == "tan": self.raw_expr = str(math.tan(math.radians(float(cur)))) if cur else "0"
            elif t == "√": self.raw_expr = str(math.sqrt(float(cur))) if cur else "0"
            elif t == "π": self.raw_expr = cur + str(math.pi)
            elif t == "!": self.raw_expr = str(math.factorial(int(float(cur)))) if cur else "0"
            elif t == "ln": self.raw_expr = str(math.log(float(cur))) if cur else "0"
            elif t == "^": self.raw_expr = cur + "**"
            else: self.raw_expr = cur + t
        except:
            self.raw_expr = "Error"
        self.update_display()

    def on_press(self, instance):
        text = instance.text
        is_equal = (text == "=")
        self.play_click(is_equal)
        cur = self.raw_expr.replace(",", "")
        if text == "DEL":
            self.raw_expr = cur[:-1] if len(cur) > 1 else "0"
            self.update_display(); return
        if cur == "0" and text not in [".", "%", "±"]:
            cur = ""
        if text == "C":
            self.raw_expr = "0"
        elif text == "=":
            try:
                expr_clean = cur.replace("×", "*")
                result = eval(expr_clean)
                # Format result with commas
                if isinstance(result, float) and result.is_integer():
                    result = int(result)
                result_str = str(result)
                self.history.append(f"{cur} = {self.format_number(result_str)}")
                self.raw_expr = result_str
            except:
                self.raw_expr = "Error"
        elif text == "±":
            self.raw_expr = cur[1:] if cur.startswith("-") else "-" + cur
        else:
            self.raw_expr = cur + text
        self.update_display()

Calculator().run()
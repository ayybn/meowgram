from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle

BG = (0.025, 0.045, 0.075, 1)
PANEL = (0.055, 0.085, 0.125, 1)
PANEL2 = (0.075, 0.115, 0.16, 1)
BLUE = (0.10, 0.62, 0.83, 1)
TEXT = (0.92, 0.96, 1, 1)
MUTED = (0.55, 0.66, 0.75, 1)

class Card(BoxLayout):
    def __init__(self, color=PANEL, radius=18, **kwargs):
        super().__init__(**kwargs)
        self._bg = color
        self._radius = radius
        with self.canvas.before:
            Color(*self._bg)
            self.rect = RoundedRectangle(radius=[dp(radius)])
        self.bind(pos=self._update, size=self._update)
    def _update(self, *_):
        self.rect.pos = self.pos
        self.rect.size = self.size

def label(text, size=14, color=TEXT, bold=False, **kwargs):
    return Label(text=text, font_size=sp(size), color=color,
                 bold=bold, halign="left", valign="middle", **kwargs)

def sp(value):
    return dp(value)

class MeowgramApp(App):
    def build(self):
        self.title = "Meowgram"
        Window.clearcolor = BG
        self.root_box = BoxLayout(orientation="vertical", spacing=0)
        self.show_chats()
        return self.root_box

    def base(self, title, subtitle=""):
        self.root_box.clear_widgets()
        header = BoxLayout(size_hint_y=None, height=dp(76), padding=[dp(20), dp(10)])
        header.add_widget(label("meowgram", 23, BLUE, True))
        header.add_widget(Widget())
        self.root_box.add_widget(header)
        if title:
            block = BoxLayout(orientation="vertical", size_hint_y=None,
                              height=dp(64), padding=[dp(20), 0], spacing=dp(2))
            block.add_widget(label(title, 22, TEXT, True))
            if subtitle:
                block.add_widget(label(subtitle, 12, MUTED))
            self.root_box.add_widget(block)

    def make_button(self, text, callback, filled=False, height=46):
        btn = Button(text=text, size_hint_y=None, height=dp(height),
                     background_normal="", background_down="",
                     background_color=BLUE if filled else PANEL2,
                     color=(1,1,1,1), font_size=dp(14), bold=filled)
        btn.bind(on_release=lambda *_: callback())
        return btn

    def show_chats(self):
        self.base("Chats", "Your conversations, all in one place")
        search = TextInput(hint_text="⌕  Search", multiline=False,
                           size_hint_y=None, height=dp(44), padding=[dp(14),dp(11)],
                           background_normal="", background_active="",
                           background_color=PANEL, foreground_color=TEXT,
                           hint_text_color=MUTED, cursor_color=BLUE)
        wrap = BoxLayout(padding=[dp(18), dp(4)], size_hint_y=None, height=dp(54))
        wrap.add_widget(search)
        self.root_box.add_widget(wrap)
        scroll = ScrollView()
        items = BoxLayout(orientation="vertical", spacing=dp(9),
                          padding=[dp(16), dp(8)], size_hint_y=None)
        items.bind(minimum_height=items.setter("height"))
        demo = [
            ("M","Meowgram News","Welcome to the new messenger","12:40"),
            ("A","Alex","Hey! How are you?","11:28"),
            ("S","Study group","Mila: sent the notes","Yesterday"),
            ("✦","Saved messages","Your personal cloud space","Mon"),
        ]
        for avatar, name, preview, time in demo:
            row = Card(orientation="horizontal", size_hint_y=None,
                       height=dp(76), padding=dp(12), spacing=dp(12))
            circle = Card(color=PANEL2, size_hint=(None,None), size=(dp(48),dp(48)),
                          radius=24)
            circle.add_widget(label(avatar, 19, BLUE, True, halign="center"))
            row.add_widget(circle)
            details = BoxLayout(orientation="vertical", spacing=dp(2))
            details.add_widget(label(name, 15, TEXT, True))
            details.add_widget(label(preview, 12, MUTED))
            row.add_widget(details)
            row.add_widget(label(time, 10, MUTED, size_hint_x=None, width=dp(58)))
            row.bind(on_touch_up=lambda obj, touch, n=name: self.open_chat(n)
                     if obj.collide_point(*touch.pos) else None)
            items.add_widget(row)
        scroll.add_widget(items)
        self.root_box.add_widget(scroll)
        self.navigation("chats")

    def open_chat(self, name):
        self.base(name, "online")
        messages = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(16))
        messages.add_widget(Widget())
        for text, mine in [
            ("Hey! Welcome to Meowgram.", False),
            ("Thanks! The design looks great.", True),
            ("We are just getting started ✨", False),
        ]:
            bubble = Card(color=(0.07,0.19,0.27,1) if mine else PANEL2,
                          size_hint=(0.88,None), height=dp(58), padding=dp(12))
            bubble.add_widget(label(text, 13))
            line = BoxLayout()
            if mine:
                line.add_widget(Widget())
            line.add_widget(bubble)
            if not mine:
                line.add_widget(Widget())
            messages.add_widget(line)
        messages.add_widget(Widget())
        self.root_box.add_widget(messages)
        composer = BoxLayout(size_hint_y=None, height=dp(62), padding=dp(10), spacing=dp(8))
        field = TextInput(hint_text="Message…", multiline=False, padding=dp(12),
                          background_normal="", background_active="",
                          background_color=PANEL2, foreground_color=TEXT,
                          hint_text_color=MUTED, cursor_color=BLUE)
        composer.add_widget(field)
        composer.add_widget(self.make_button("➤", lambda: None, True, 44))
        self.root_box.add_widget(composer)
        self.navigation("")

    def show_profile(self):
        self.base("Your profile", "Make Meowgram yours")
        body = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(12))
        avatar = Card(color=PANEL2, size_hint=(None,None), size=(dp(90),dp(90)),
                      radius=45, pos_hint={"center_x":.5})
        avatar.add_widget(label("🐱", 34, BLUE, True, halign="center"))
        body.add_widget(avatar)
        body.add_widget(label("Meowgram user", 19, TEXT, True, halign="center"))
        body.add_widget(label("@your_username", 13, MUTED, halign="center"))
        for item in ["Edit profile", "Privacy and security", "Notifications",
                     "Meowgram Premium", "Settings"]:
            body.add_widget(self.make_button(item, lambda: self.show_notice(item)))
        self.root_box.add_widget(body)
        self.navigation("profile")

    def show_notice(self, item):
        self.base(item, "This section will be connected in a later development stage")
        self.root_box.add_widget(Widget())
        self.root_box.add_widget(self.make_button("Back to chats", self.show_chats, True))
        self.root_box.add_widget(Widget())

    def navigation(self, active):
        nav = BoxLayout(size_hint_y=None, height=dp(66), padding=[dp(10),dp(8)], spacing=dp(8))
        for key, title in [("chats","Chats"),("calls","Calls"),("gifts","Gifts"),("profile","Profile")]:
            btn = Button(text=title, background_normal="", background_down="",
                         background_color=PANEL2 if active == key else PANEL,
                         color=BLUE if active == key else MUTED, font_size=dp(11))
            if key == "chats":
                btn.bind(on_release=lambda *_: self.show_chats())
            elif key == "profile":
                btn.bind(on_release=lambda *_: self.show_profile())
            else:
                btn.bind(on_release=lambda *_ , k=title: self.show_notice(k))
            nav.add_widget(btn)
        self.root_box.add_widget(nav)

if __name__ == "__main__":
    MeowgramApp().run()

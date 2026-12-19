from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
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

def sp(value):
    return dp(value)

def label(text, size=14, color=TEXT, bold=False, **kwargs):
    return Label(text=text, font_size=sp(size), color=color, bold=bold,
                 halign="left", valign="middle", **kwargs)

class Card(BoxLayout):
    def __init__(self, color=PANEL, radius=18, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*color)
            self.rect = RoundedRectangle(radius=[dp(radius)])
        self.bind(pos=self._update, size=self._update)
    def _update(self, *_):
        self.rect.pos = self.pos
        self.rect.size = self.size

class MeowgramApp(App):
    def build(self):
        self.title = "Meowgram"
        Window.clearcolor = BG
        self.accounts = [{"phone": "+888 888 88 88", "name": "Developer account", "role": "Owner"}]
        self.active_account = 0
        self.owner_settings = {"premium": False, "verified": False, "verification_type": "blue", "stars": 0}
        self.root_box = BoxLayout(orientation="vertical", spacing=0)
        self.show_chats()
        return self.root_box

    def base(self, title, subtitle=""):
        self.root_box.clear_widgets()
        header = BoxLayout(size_hint_y=None, height=dp(72), padding=[dp(20), dp(10)])
        header.add_widget(label("meowgram", 23, BLUE, True))
        header.add_widget(Widget())
        self.root_box.add_widget(header)
        if title:
            block = BoxLayout(orientation="vertical", size_hint_y=None,
                              height=dp(62), padding=[dp(20), 0], spacing=dp(2))
            block.add_widget(label(title, 21, TEXT, True))
            if subtitle:
                block.add_widget(label(subtitle, 11, MUTED))
            self.root_box.add_widget(block)

    def button(self, text, callback, filled=False, height=46):
        btn = Button(text=text, size_hint_y=None, height=dp(height),
                     background_normal="", background_down="",
                     background_color=BLUE if filled else PANEL2,
                     color=(1,1,1,1), font_size=dp(14), bold=filled)
        btn.bind(on_release=lambda *_: callback())
        return btn

    def scroll_body(self):
        scroll = ScrollView()
        body = BoxLayout(orientation="vertical", spacing=dp(10),
                         padding=[dp(16), dp(10)], size_hint_y=None)
        body.bind(minimum_height=body.setter("height"))
        scroll.add_widget(body)
        self.root_box.add_widget(scroll)
        return body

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
        body = self.scroll_body()
        demo = [("M","Meowgram News","Welcome to the new messenger","12:40"),
                ("A","Alex","Hey! How are you?","11:28"),
                ("S","Study group","Mila: sent the notes","Yesterday"),
                ("✦","Saved messages","Your personal cloud space","Mon")]
        for avatar, name, preview, time in demo:
            row = Card(orientation="horizontal", size_hint_y=None, height=dp(76),
                       padding=dp(12), spacing=dp(12))
            circle = Card(color=PANEL2, size_hint=(None,None), size=(dp(48),dp(48)), radius=24)
            circle.add_widget(label(avatar, 19, BLUE, True, halign="center"))
            row.add_widget(circle)
            details = BoxLayout(orientation="vertical", spacing=dp(2))
            details.add_widget(label(name, 15, TEXT, True))
            details.add_widget(label(preview, 12, MUTED))
            row.add_widget(details)
            row.add_widget(label(time, 10, MUTED, size_hint_x=None, width=dp(58)))
            row.bind(on_touch_up=lambda obj, touch, n=name:
                     self.open_chat(n) if obj.collide_point(*touch.pos) else None)
            body.add_widget(row)
        self.navigation("chats")

    def open_chat(self, name):
        self.base(name, "Chat preview · messages are sample content")
        body = self.scroll_body()
        body.add_widget(Widget(size_hint_y=None, height=dp(90)))
        for text, mine in [("Hey! Welcome to Meowgram.", False),
                           ("Thanks! The design looks great.", True),
                           ("We are just getting started ✨", False)]:
            bubble = Card(color=(0.07,0.19,0.27,1) if mine else PANEL2,
                          size_hint=(0.88,None), height=dp(58), padding=dp(12))
            bubble.add_widget(label(text, 13))
            line = BoxLayout(size_hint_y=None, height=dp(62))
            if mine:
                line.add_widget(Widget())
            line.add_widget(bubble)
            if not mine:
                line.add_widget(Widget())
            body.add_widget(line)
        composer = BoxLayout(size_hint_y=None, height=dp(62), padding=dp(10), spacing=dp(8))
        composer.add_widget(TextInput(hint_text="Message…", multiline=False, padding=dp(12),
                          background_normal="", background_active="", background_color=PANEL2,
                          foreground_color=TEXT, hint_text_color=MUTED, cursor_color=BLUE))
        composer.add_widget(self.button("➤", lambda: self.show_notice("Messaging backend"), True, 44))
        self.root_box.add_widget(composer)
        self.navigation("")

    def show_profile(self):
        account = self.accounts[self.active_account]
        self.base("Your profile", "Account and security")
        body = self.scroll_body()
        avatar = Card(color=PANEL2, size_hint=(None,None), size=(dp(82),dp(82)),
                      radius=41, pos_hint={"center_x":.5})
        avatar.add_widget(label("🐱", 32, BLUE, True, halign="center"))
        body.add_widget(avatar)
        body.add_widget(label(account["name"], 18, TEXT, True, halign="center"))
        body.add_widget(label(account["phone"], 13, MUTED, halign="center"))
        if account.get("role") == "Owner":
            body.add_widget(label("OWNER · DEVELOPER", 11, BLUE, True, halign="center"))
            if self.owner_settings["verified"]:
                badge_name = {"blue": "✓ VERIFIED", "hold": "✓ HOLD", "major": "✓ MAJOR"}.get(self.owner_settings["verification_type"], "✓ VERIFIED")
                body.add_widget(label(badge_name, 12, BLUE, True, halign="center"))
            if self.owner_settings["premium"]:
                body.add_widget(label("✦ MEOWGRAM PREMIUM", 12, BLUE, True, halign="center"))
            body.add_widget(label("Stars: " + str(self.owner_settings["stars"]), 12, MUTED, halign="center"))
        for item in ["Switch / add accounts", "Edit profile", "Privacy and security",
                     "Notifications", "Meowgram Premium", "Developer console"]:
            body.add_widget(self.button(item, lambda x=item: self.profile_action(x)))
        self.navigation("profile")

    def profile_action(self, item):
        if item == "Switch / add accounts":
            self.show_accounts()
        elif item == "Developer console":
            self.show_admin_login()
        else:
            self.show_notice(item)

    def show_accounts(self):
        self.base("Accounts", "Multiple account interface preview")
        body = self.scroll_body()
        for i, account in enumerate(self.accounts):
            title = account["name"] + ("  ✓" if i == self.active_account else "")
            body.add_widget(self.button(title + "\n" + account["phone"],
                         lambda n=i: self.switch_account(n)))
        body.add_widget(label("Add another account", 16, TEXT, True))
        phone = TextInput(hint_text="Phone number", multiline=False, size_hint_y=None,
                          height=dp(48), padding=dp(12), background_normal="",
                          background_active="", background_color=PANEL2,
                          foreground_color=TEXT, hint_text_color=MUTED)
        body.add_widget(phone)
        body.add_widget(self.button("Add account", lambda: self.add_account(phone.text), True))
        body.add_widget(label("Demo only: account data is not yet synced or securely stored.", 11, MUTED))
        body.add_widget(self.button("Back to profile", self.show_profile))
        self.navigation("profile")

    def add_account(self, phone):
        phone = phone.strip()
        if not phone:
            self.show_notice("Enter a phone number to add an account")
            return
        if any(a["phone"] == phone for a in self.accounts):
            self.show_notice("This account is already on this device")
            return
        self.accounts.append({"phone": phone, "name": "Additional account", "role": "User"})
        self.active_account = len(self.accounts) - 1
        self.show_accounts()

    def switch_account(self, index):
        self.active_account = index
        self.show_chats()

    def show_admin_login(self):
        self.base("Developer access", "Owner console · secure server sign-in required")
        body = self.scroll_body()
        body.add_widget(label("Developer account", 15, TEXT, True))
        body.add_widget(label("Owner phone: +888 888 88 88", 13, MUTED))
        body.add_widget(label("The owner console is included in this first UI version. Its controls will only work after server-side owner authentication is connected.", 12, MUTED))
        self.admin_password = TextInput(hint_text="Owner password", password=True,
                          multiline=False, size_hint_y=None, height=dp(48), padding=dp(12),
                          background_normal="", background_active="", background_color=PANEL2,
                          foreground_color=TEXT, hint_text_color=MUTED)
        body.add_widget(self.admin_password)
        body.add_widget(self.button("Continue", self.admin_auth_notice, True))
        body.add_widget(self.button("Preview owner console", self.show_admin_panel_preview))
        body.add_widget(self.button("Back", self.show_profile))
        self.navigation("profile")

    def admin_auth_notice(self):
        if self.admin_password.text == "meowowner":
            self.show_admin_panel_preview()
        else:
            self.show_notice("Incorrect owner password")

    def show_admin_panel_preview(self):
        self.base("Owner console", "Local developer controls · this device only")
        body = self.scroll_body()
        body.add_widget(label("Your owner account", 15, TEXT, True))
        body.add_widget(label("+888 888 88 88", 12, MUTED))
        body.add_widget(label("These switches change your local app preview. They are not synced to a server yet.", 11, MUTED))
        body.add_widget(self.button("Premium: " + ("ON ✓" if self.owner_settings["premium"] else "OFF"), self.toggle_premium, self.owner_settings["premium"]))
        body.add_widget(self.button("Verification: " + ("ON ✓" if self.owner_settings["verified"] else "OFF"), self.toggle_verified, self.owner_settings["verified"]))
        body.add_widget(label("Verification badge type", 13, TEXT, True))
        for key, title in [("blue", "Blue check ✓"), ("hold", "Hold check ✓"), ("major", "Major check ✓")]:
            prefix = "● " if self.owner_settings["verification_type"] == key else "○ "
            body.add_widget(self.button(prefix + title, lambda k=key: self.set_badge_type(k)))
        body.add_widget(label("Stars balance: " + str(self.owner_settings["stars"]), 14, TEXT, True))
        stars_row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        stars_row.add_widget(self.button("− 100", lambda: self.change_stars(-100)))
        stars_row.add_widget(self.button("+ 100", lambda: self.change_stars(100), True))
        body.add_widget(stars_row)
        body.add_widget(self.button("Refresh my profile", self.show_profile))
        body.add_widget(label("Local prototype only: settings reset when the app is restarted. Server saving and other-user management are not connected yet.", 11, MUTED))
        self.navigation("profile")

    def toggle_premium(self):
        self.owner_settings["premium"] = not self.owner_settings["premium"]
        self.show_admin_panel_preview()

    def toggle_verified(self):
        self.owner_settings["verified"] = not self.owner_settings["verified"]
        self.show_admin_panel_preview()

    def set_badge_type(self, badge_type):
        self.owner_settings["verification_type"] = badge_type
        self.owner_settings["verified"] = True
        self.show_admin_panel_preview()

    def change_stars(self, amount):
        self.owner_settings["stars"] = max(0, self.owner_settings["stars"] + amount)
        self.show_admin_panel_preview()

    def show_notice(self, item):
        self.base(item, "This feature is planned for the backend milestone")
        self.root_box.add_widget(Widget())
        self.root_box.add_widget(self.button("Back to chats", self.show_chats, True))
        self.root_box.add_widget(Widget())

    def navigation(self, active):
        nav = BoxLayout(size_hint_y=None, height=dp(64), padding=[dp(10),dp(8)], spacing=dp(8))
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

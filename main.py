import os
import threading
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.progressbar import ProgressBar
from kivy.clock import Clock

import downloader
import pipeline

class AnimatorApp(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', padding=16, spacing=10, **kwargs)
        self.storage = downloader.get_app_storage_dir()
        self.engine = pipeline.MasterAnimationEngine(self.storage)

        self.add_widget(Label(text="Modular Video Animator", font_size='18sp', size_hint_y=0.08))

        self.prompt_in = TextInput(
            text="Manhwa warrior action scene in the rain with sword clash.",
            multiline=True,
            size_hint_y=0.22
        )
        self.add_widget(self.prompt_in)

        self.voice_spin = Spinner(
            text="Tamil - Female",
            values=("Tamil - Female", "Tamil - Male", "English - Female", "English - Male"),
            size_hint_y=0.10
        )
        self.add_widget(self.voice_spin)

        self.res_spin = Spinner(
            text="480p",
            values=("360p", "480p", "720p"),
            size_hint_y=0.10
        )
        self.add_widget(self.res_spin)

        self.pbar = ProgressBar(max=100, size_hint_y=0.05)
        self.add_widget(self.pbar)

        self.status = Label(text="System ready.", font_size='13sp', size_hint_y=0.08)
        self.add_widget(self.status)

        self.btn_dl = Button(text="1. Download & Verify Models", size_hint_y=0.14)
        self.btn_dl.bind(on_press=self.dl_click)
        self.add_widget(self.btn_dl)

        self.btn_run = Button(text="2. Render Video", size_hint_y=0.14)
        self.btn_run.bind(on_press=self.run_click)
        self.add_widget(self.btn_run)

    def set_txt(self, msg, val=None):
        def _u(dt):
            self.status.text = msg
            if val is not None:
                self.pbar.value = val
        Clock.schedule_once(_u)

    def dl_click(self, _):
        self.btn_dl.disabled = True
        threading.Thread(target=self._dl).start()

    def _dl(self):
        self.set_txt("Fetching weights...", 10)
        for k in downloader.MODELS:
            m = downloader.MODELS[k]
            self.set_txt(f"Downloading {m['file']}...", 40)
            downloader.download_file(m["url"], os.path.join(self.storage, m["file"]))
        self.set_txt("Models ready.", 100)
        Clock.schedule_once(lambda dt: setattr(self.btn_dl, 'disabled', False))

    def run_click(self, _):
        p = self.prompt_in.text.strip()
        if not p:
            self.set_txt("Enter a prompt.")
            return
        self.btn_run.disabled = True
        threading.Thread(target=self._run, args=(p,)).start()

    def _run(self, p):
        v = self.voice_spin.text
        r = self.res_spin.text
        try:
            out = self.engine.render(p, voice_key=v, res=r, status_cb=self.set_txt)
            self.set_txt(f"Success: {out}", 100)
        except Exception as e:
            self.set_txt(f"Error: {e}", 0)
        Clock.schedule_once(lambda dt: setattr(self.btn_run, 'disabled', False))

class MainApp(App):
    def build(self):
        return AnimatorApp()

if __name__ == '__main__':
    MainApp().run()

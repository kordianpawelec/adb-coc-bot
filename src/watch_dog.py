import time
import threading
import numpy as np

from utils.utils import detect_object, timer

class RaiseReload(Exception):
    pass

class WatchDog:
    @timer
    def __init__(self, api, bot):
        self.timeout_max = 220
        self.start_time = time.monotonic()
        self.reload = False
        self.api = api
        self.reload_pos = None
        self.imgs = bot.imgs
        self.to_detect = [
            self.imgs.get('reload.png'),
            self.imgs.get('try_again.png')
        ]
    def sleep(self, duration, steps=0.2):
        end_at = time.monotonic() + duration
        while end_at > time.monotonic():
            now = time.monotonic()
            self.is_reload()
            if end_at - now > 0:
                time.sleep(min(steps, end_at - now))

    def is_reload(self):
        if self.reload:
            self.reset()
            raise RaiseReload('reloading game')

    def watch_dog(self, imgs):
        while True:
            screen = self.api.get_screenshot()
            if screen is None or not isinstance(screen, np.ndarray):
                time.sleep(1)
                continue
            for img in imgs:
                if coord:=detect_object(img, screen):
                    self.reload = True
                self.reload_pos = coord
            time.sleep(1)

    def check_timeout(self):
        if abs(self.start_time - time.monotonic()) >  self.timeout_max:
            self.reload = True
    
    def reset(self):
        self.start_time = time.monotonic()
        self.reload = False
        self.reload_pos = None
    
    def start_watchdog(self):
        threading.Thread(target=self.watch_dog, daemon=True, args=(self.to_detect,)).start()
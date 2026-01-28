from src.controller import Controller
from src.watch_dog import WatchDog, RaiseReload
from utils.utils import imgs, detect_object, timer
from utils.coords import GameData
import numpy as np

import random
import os


class Bot:
    @timer
    def __init__(self):
        self.bluestacs_controller = Controller()
        self.adb_api = self.bluestacs_controller.setup()
        self.coords = GameData()
        self.imgs = imgs()
        self.sequance_evnets = [
            'attack_img.png',
            'find_match.png',
            'attack_2_img.png',
            'start_army.png'
        ]
        self.end_event = 'return.png'
        self.watcher = WatchDog(self.adb_api, self)

    @timer
    def battle_sequance(self):
        for event in self.sequance_evnets:
            self.detect_for(event)
            
        print('army sequance staring...')
        self.air_defences()
        self.watcher.sleep(random.uniform(3, 5))
        self.funnel(self.coords.dragon)
        self.spawn_army(self.coords.dragon, 13)
        self.spawn_heroes()
        self.detect_for(self.end_event)

    @timer
    def funnel(self, troop):
        self.adb_api.tap(*troop)
        for coord in self.coords.funnel:
            self.adb_api.tap(*coord)
            self.watcher.sleep(random.uniform(0.06, 0.12))
        self.watcher.sleep(random.uniform(10, 17))

    @timer
    def spawn_heroes(self):
        for hero in self.coords.heroes:
            self.adb_api.tap(*hero)
            self.watcher.sleep(random.uniform(0.06, 0.12))
            self.adb_api.tap(*random.choice(self.coords.spawn_area))
            self.watcher.sleep(random.uniform(0.06, 0.12))

        self.adb_api.tap(*self.coords.royal_champ)
        self.watcher.sleep(random.uniform(5, 10))
        
        for hero in self.coords.heroes:
                    self.adb_api.tap(*hero)
                    self.watcher.sleep(random.uniform(0.06, 0.12))

    @timer
    def spawn_army(self, troop, size):
        self.adb_api.tap(*troop)
        for _ in range(size):
            self.adb_api.tap(*random.choice(self.coords.spawn_area))
            self.watcher.sleep(random.uniform(0.06, 0.12))

    def detect_for(self, img_path):
        while True:
            print(img_path)
            screenshot = self.adb_api.get_screenshot()
            if screenshot is None or type(screenshot) is str:
                self.watcher.sleep(0.5)
                continue
            img = self.imgs.get(img_path)

            if coords:=detect_object(img, screenshot):
                for coord in coords:
                    self.adb_api.tap(*coord)
                break
            self.watcher.sleep(0.5)
            
    @timer
    def air_defences(self):
        deffences = [deffence for deffence in self.imgs.keys() if 'def' in deffence]
        
        coords = []
        for deffence in deffences:
            result = detect_object(self.imgs.get(deffence), self.adb_api.get_screenshot(), 3)
            self.watcher.sleep(random.uniform(0.06, 0.12))
            if result:
                coords.extend(result)

        if coords:
            self.adb_api.tap(*self.coords.lighting_spell)
            print(coords)
            for coord in self.normalize_coords(coords):
                self.adb_api.tap(*coord)
                self.watcher.sleep(random.uniform(0.06, 0.12))
    
    @timer
    def normalize_coords(self, arr: list, tolerance=10):
        unique = []
        for x, y in arr:
            if any(abs(x-ux) <= tolerance and abs(y - uy) <= tolerance for ux, uy in unique):
                continue
            unique.append((x, y))
        return unique
    
    @timer
    def run(self):
        self.watcher.start_watchdog()

        while True:
            try:
                self.watcher.reset()
                self.battle_sequance()
        
            except RaiseReload:
                self.bluestacs_controller.restart_app()
                self.watcher.reset()
                continue
from bluestacks_adb import BlueStacksManager, ADBController
from utils.utils import timer
import time

class Controller:
    def __init__(self):
        self.bluestacks_manager = BlueStacksManager()
        self.instance_controller = ADBController()
        self.app_name = 'com.supercell.clashofclans'
    
    @timer
    def restart_app(self):
        self.instance_controller.stop_app(self.app_name)
        time.sleep(20)
        self.instance_controller.start_app(self.app_name)

    @timer
    def start_app(self):
        self.instance_controller.start_app(self.app_name)

    @timer
    def start_instance(self):
        self.bluestacks_manager.start()
        self.timeout()

    @timer
    def clean_up(self):
        self.bluestacks_manager.stop()

    @timer
    def connect_to_instance(self):
        print('connect_to_instance', self.instance_controller.connect_bluestack())
        if not self.instance_controller.connect_bluestack():
            raise Exception('connected to instance')
        
    @timer
    def setup(self) -> ADBController:
        self.start_instance()
        self.connect_to_instance()
        time.sleep(3)
        self.start_app()
        return self.instance_controller

    def timeout(self):
        for _ in range(30):
            if self.bluestacks_manager.is_running():
                return
            time.sleep(1)
        raise Exception('Timeout building bluestacks')
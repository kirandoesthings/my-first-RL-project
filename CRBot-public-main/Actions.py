from inference_sdk import InferenceHTTPClient
import os
import sys
from datetime import datetime
import time
import platform
import keyboard
import pyautogui

pyautogui.FAILSAFE = True  # slam mouse to top-left to emergency stop


class Actions:
    def __init__(self):
        self.os_type = platform.system()
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.images_folder = os.path.join(self.script_dir, 'main_images')

        if self.os_type == "Darwin":  # macOS
            self.TOP_LEFT_X = 1013
            self.TOP_LEFT_Y = 120
            self.BOTTOM_RIGHT_X = 1480
            self.BOTTOM_RIGHT_Y = 683

        elif self.os_type == "Windows":
            self.TOP_LEFT_X = 1376
            self.TOP_LEFT_Y = 120
            self.BOTTOM_RIGHT_X = 1838
            self.BOTTOM_RIGHT_Y = 769

            self.CARD_BAR_X = 1450
            self.CARD_BAR_Y = 847
            self.CARD_BAR_WIDTH = 1862 - 1450
            self.CARD_BAR_HEIGHT = 971 - 847

        self.WIDTH = self.BOTTOM_RIGHT_X - self.TOP_LEFT_X
        self.HEIGHT = self.BOTTOM_RIGHT_Y - self.TOP_LEFT_Y
        self.FIELD_AREA = (
            self.TOP_LEFT_X,
            self.TOP_LEFT_Y,
            self.WIDTH,
            self.HEIGHT
        )

        self.card_keys = {
            0: '1',
            1: '2',
            2: '3',
            3: '4'
        }

        self.current_card_positions = {}

    # ------------------------
    # SAFE STOP HANDLER
    # ------------------------
    def check_stop(self):
        if keyboard.is_pressed("q"):
            print("Stop key 'Q' pressed. Exiting bot safely.")
            sys.exit(0)

        stop_file = os.path.join(self.script_dir, "STOP_BOT")
        if os.path.exists(stop_file):
            print("STOP_BOT file detected. Exiting bot safely.")
            sys.exit(0)

    # ------------------------
    # SCREEN CAPTURE
    # ------------------------
    def capture_area(self, save_path):
        self.check_stop()
        screenshot = pyautogui.screenshot(region=self.FIELD_AREA)
        screenshot.save(save_path)

    def capture_card_area(self, save_path):
        self.check_stop()
        screenshot = pyautogui.screenshot(region=(
            self.CARD_BAR_X,
            self.CARD_BAR_Y,
            self.CARD_BAR_WIDTH,
            self.CARD_BAR_HEIGHT
        ))
        screenshot.save(save_path)

    def capture_individual_cards(self):
        self.check_stop()
        screenshot = pyautogui.screenshot(region=(
            self.CARD_BAR_X,
            self.CARD_BAR_Y,
            self.CARD_BAR_WIDTH,
            self.CARD_BAR_HEIGHT
        ))

        card_width = self.CARD_BAR_WIDTH // 4
        cards = []

        for i in range(4):
            left = i * card_width
            card_img = screenshot.crop(
                (left, 0, left + card_width, self.CARD_BAR_HEIGHT)
            )
            save_path = os.path.join(
                self.script_dir, 'screenshots', f"card_{i + 1}.png"
            )
            card_img.save(save_path)
            cards.append(save_path)

        return cards

    # ------------------------
    # GAME STATE
    # ------------------------
    def count_elixir(self):
        self.check_stop()

        if self.os_type == "Darwin":
            for i in range(10, 0, -1):
                image_file = os.path.join(self.images_folder, f"{i}elixir.png")
                try:
                    location = pyautogui.locateOnScreen(
                        image_file, confidence=0.5, grayscale=True
                    )
                    if location:
                        return i
                except:
                    pass
            return 0

        elif self.os_type == "Windows":
            target = (225, 128, 229)
            tolerance = 80
            count = 0

            for x in range(1512, 1892, 38):
                r, g, b = pyautogui.pixel(x, 989)
                if (
                    abs(r - target[0]) <= tolerance
                    and abs(g - target[1]) <= tolerance
                    and abs(b - target[2]) <= tolerance
                ):
                    count += 1
            return count

        return 0

    def update_card_positions(self, detections):
        self.check_stop()
        sorted_cards = sorted(detections, key=lambda x: x['x'])
        self.current_card_positions = {
            card['class']: idx
            for idx, card in enumerate(sorted_cards)
        }

    # ------------------------
    # ACTION EXECUTION
    # ------------------------
    def card_play(self, x, y, card_index):
        self.check_stop()

        if card_index not in self.card_keys:
            print(f"Invalid card index: {card_index}")
            return

        pyautogui.press(self.card_keys[card_index])
        time.sleep(0.2)
        pyautogui.moveTo(x, y, duration=0.2)
        pyautogui.click()

    # ------------------------
    # UI HANDLING
    # ------------------------
    def click_battle_start(self):
        button_image = os.path.join(self.images_folder, "battlestartbutton.png")
        confidences = [0.8, 0.7, 0.6]
        region = (1486, 755, 1730 - 1486, 900 - 755)

        while True:
            self.check_stop()

            for confidence in confidences:
                try:
                    location = pyautogui.locateOnScreen(
                        button_image,
                        confidence=confidence,
                        region=region
                    )
                    if location:
                        x, y = pyautogui.center(location)
                        pyautogui.moveTo(x, y, duration=0.2)
                        pyautogui.click()
                        return True
                except:
                    pass

            pyautogui.moveTo(1705, 331, duration=0.2)
            pyautogui.click()
            time.sleep(1)

    # ------------------------
    # MATCH END DETECTION
    # ------------------------
    def detect_game_end(self):
        self.check_stop()

        winner_img = os.path.join(self.images_folder, "Winner.png")
        confidences = [0.8, 0.7, 0.6]
        region = (1510, 121, 1678 - 1510, 574 - 121)

        for confidence in confidences:
            try:
                location = pyautogui.locateOnScreen(
                    winner_img, confidence=confidence,
                    grayscale=True, region=region
                )
                if location:
                    _, y = pyautogui.center(location)
                    result = "victory" if y > 402 else "defeat"
                    time.sleep(3)
                    pyautogui.moveTo(1522, 913, duration=0.2)
                    pyautogui.click()
                    return result
            except:
                pass

        return None

    def detect_match_over(self):
        self.check_stop()

        matchover_img = os.path.join(self.images_folder, "matchover.png")
        confidences = [0.8, 0.6, 0.4]
        region = (1378, 335, 1808 - 1378, 411 - 335)

        for confidence in confidences:
            try:
                location = pyautogui.locateOnScreen(
                    matchover_img,
                    confidence=confidence,
                    grayscale=True,
                    region=region
                )
                if location:
                    return True
            except:
                pass

        return False

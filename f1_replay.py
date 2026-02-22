import arcade
import f1_data_loader as loader 
from datetime import timedelta
import numpy as np

# --- 1. CONFIGURATION ---
TITLE = "F1 Race Replay (Arcade)"
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 900
BACKGROUND_COLOR = arcade.color.BLACK

# Track scaling for Monaco (2023)
TRACK_SCALE = 0.05
TRACK_OFFSET_X = 500
TRACK_OFFSET_Y = 400

YEAR = 2023
GP_NAME = 'Monaco'
SESSION_NAME = 'R'

class F1Replay(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, TITLE)
        arcade.set_background_color(BACKGROUND_COLOR)
        
        self.is_paused = False
        self.playback_speed = 1.0 
        self.current_frame_index = 0
        self.max_frames = 0
        self.time_per_frame = loader.FRAME_INTERVAL_MS / 1000 
        
        self.frames = []
        self.track_coords = []
        self.initial_standings = None
        
        self.load_data()

    def load_data(self):
        print(f"Loading data for {YEAR} {GP_NAME} {SESSION_NAME}...")
        self.frames, self.track_coords, self.initial_standings = loader.generate_frames(
            YEAR, GP_NAME, SESSION_NAME
        )
        
        if self.frames is None or not self.frames:
            print("Failed to load data.")
            return

        self.max_frames = len(self.frames) - 1
        print(f"Data Loaded. Total frames: {self.max_frames}")

    def on_draw(self):
        self.clear()
        if not self.frames:
            arcade.draw_text("Loading race data...", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 
                             arcade.color.WHITE, 24, anchor_x="center")
            return

        self.draw_track()
        self.draw_info_and_controls()
        self.draw_dynamic_elements()

    def draw_track(self):
        if not self.track_coords: return
        scaled_points = [(x * TRACK_SCALE + TRACK_OFFSET_X, -y * TRACK_SCALE + TRACK_OFFSET_Y) 
                         for x, y in self.track_coords]
        arcade.draw_line_strip(scaled_points, arcade.color.GRAY, line_width=2)

    def draw_info_and_controls(self):
        current_frame = self.frames[self.current_frame_index]
        arcade.draw_text(f"Lap: {current_frame['lap']}", 20, SCREEN_HEIGHT - 40, arcade.color.RED_ORANGE, 18, font_name="Arial Bold")
        arcade.draw_text(f"Race Time: {current_frame['time_str']}", 20, SCREEN_HEIGHT - 70, arcade.color.WHITE, 16)
        
        control_y = SCREEN_HEIGHT - 450
        controls = [
            f"[SPACE]: {'Resume' if self.is_paused else 'Pause'}",
            "[←/→]: +/- 1 Frame",
            "[+/-]: +/- 30s",
            f"[1-4]: Speed ({self.playback_speed}x)"
        ]
        for i, text in enumerate(controls):
            arcade.draw_text(text, 20, control_y - 30 * (i + 1), arcade.color.LIGHT_GRAY, 14)

    def draw_dynamic_elements(self):
        current_frame = self.frames[self.current_frame_index]
        standings = current_frame['standings']
        leader_dist = standings[0]['Distance'] if standings else 0
        
        for car_data in standings:
            x = car_data['X'] * TRACK_SCALE + TRACK_OFFSET_X
            y = -car_data['Y'] * TRACK_SCALE + TRACK_OFFSET_Y 
            color = arcade.color.from_hex_string(car_data['Color'])
            arcade.draw_circle_filled(x, y, 8, color)
            arcade.draw_text(car_data['Driver'], x + 10, y + 5, arcade.color.WHITE, 10)

        leaderboard_y = SCREEN_HEIGHT - 70
        for i, car_data in enumerate(standings):
            gap = f"({leader_dist - car_data['Distance']:.1f}m)" if i > 0 and i < 5 else ""
            line = f"{i+1}. {car_data['Driver']} {gap if i > 0 else 'Leader'}"
            arcade.draw_text(line, SCREEN_WIDTH - 20, leaderboard_y, arcade.color.from_hex_string(car_data['Color']), 16, align="right", anchor_x="right")
            leaderboard_y -= 25

    def on_update(self, delta_time):
        if self.is_paused or not self.frames: return
        frames_to_advance = max(1, int((delta_time / self.time_per_frame) * self.playback_speed))
        self.current_frame_index = min(self.max_frames, self.current_frame_index + frames_to_advance)
        if self.current_frame_index == self.max_frames: self.is_paused = True

    def on_key_press(self, key, modifiers):
        if key == arcade.key.SPACE: self.is_paused = not self.is_paused
        elif key == arcade.key.LEFT: self.current_frame_index = max(0, self.current_frame_index - 1)
        elif key == arcade.key.RIGHT: self.current_frame_index = min(self.max_frames, self.current_frame_index + 1)
        elif key in [arcade.key.PLUS, arcade.key.NUM_ADD]: self.current_frame_index = min(self.max_frames, self.current_frame_index + 600)
        elif key in [arcade.key.MINUS, arcade.key.NUM_SUBTRACT]: self.current_frame_index = max(0, self.current_frame_index - 600)
        elif key == arcade.key.KEY_1: self.playback_speed = 0.5
        elif key == arcade.key.KEY_2: self.playback_speed = 1.0
        elif key == arcade.key.KEY_3: self.playback_speed = 2.0
        elif key == arcade.key.KEY_4: self.playback_speed = 4.0

def main():
    F1Replay()
    arcade.run()

if __name__ == "__main__":
    main()
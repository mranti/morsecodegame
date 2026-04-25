#!/usr/bin/env python3
"""
Morse Code Translator Game - Pygame Implementation
Based on the handheld device design shown in the image.

Controls:
- Hold SPACE for short beep/dot (.)
- Hold SPACE longer for long beep/dash (-)
- Release SPACE to confirm the signal
- The tree lights up showing your current position
- When you reach a letter, it glows and is added to the output
"""

import pygame
import sys
import time
import math
from collections import deque

# Initialize Pygame
pygame.init()

# Constants - BIGGER SCREEN
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 900
BG_COLOR = (15, 20, 30)
TREE_LINE_COLOR = (80, 90, 110)
TREE_LINE_WIDTH = 4
NODE_RADIUS = 28
NODE_COLOR = (50, 55, 65)
# BRIGHT HIGHLIGHT COLORS - Neon style
NODE_ACTIVE_COLOR = (0, 255, 100)      # Bright neon green
NODE_GLOW_COLOR = (0, 255, 150)
PATH_ACTIVE_COLOR = (0, 255, 120)
LETTER_COLOR = (120, 130, 140)
LETTER_ACTIVE_COLOR = (255, 255, 0)    # Bright yellow
LETTER_HIGHLIGHT_BG = (255, 200, 0)    # Orange-yellow highlight
LETTER_FONT_SIZE = 32                  # Bigger letters
INFO_FONT_SIZE = 22
OUTPUT_FONT_SIZE = 42

# Timing thresholds (in seconds)
DOT_THRESHOLD = 0.25
DASH_THRESHOLD = 0.5
INACTIVITY_TIMEOUT = 0.8


class MorseTree:
    def __init__(self):
        # Tree structure: (letter, dot_child, dash_child, x, y)
        # Positions recalculated for larger screen
        center_x = SCREEN_WIDTH // 2
        self.nodes = [
            (None, 1, 2, center_x, 100),           # 0: Root
            ('E', 3, 4, center_x - 200, 200),      # 1: E (.)
            ('T', 5, 6, center_x + 200, 200),      # 2: T (-)
            ('I', 7, 8, center_x - 320, 300),      # 3: I (..)
            ('A', 9, 10, center_x - 80, 300),      # 4: A (.-)
            ('N', 11, 12, center_x + 80, 300),     # 5: N (-.)
            ('M', 13, 14, center_x + 320, 300),    # 6: M (--)
            ('S', 15, 16, center_x - 400, 420),    # 7: S (...)
            ('U', 17, 18, center_x - 240, 420),    # 8: U (..-)
            ('R', 19, 20, center_x - 120, 420),    # 9: R (.-.)
            ('W', 21, 22, center_x + 40, 420),     # 10: W (.--)
            ('D', 23, 24, center_x + 160, 420),    # 11: D (-..)
            ('K', 25, 26, center_x + 280, 420),    # 12: K (-.-)
            ('G', 27, 28, center_x + 400, 420),    # 13: G (--.)
            ('O', 29, 30, center_x + 520, 420),    # 14: O (---)
            ('H', -1, -1, center_x - 480, 540),    # 15: H (....)
            ('V', -1, -1, center_x - 360, 540),    # 16: V (...-)
            ('F', -1, -1, center_x - 280, 540),    # 17: F (..-.)
            (None, 31, -1, center_x - 200, 540),   # 18: empty
            ('L', -1, -1, center_x - 120, 540),    # 19: L (.-.-)
            (None, 32, -1, center_x - 40, 540),    # 20: empty
            ('P', -1, -1, center_x + 40, 540),     # 21: P (.--.)
            ('J', -1, -1, center_x + 120, 540),    # 22: J (.---)
            ('B', -1, -1, center_x + 200, 540),    # 23: B (-...)
            ('X', -1, -1, center_x + 280, 540),    # 24: X (-..-)
            ('C', -1, -1, center_x + 360, 540),    # 25: C (-.-.)
            ('Y', -1, -1, center_x + 440, 540),    # 26: Y (-.--)
            ('Z', -1, -1, center_x + 520, 540),    # 27: Z (--..)
            ('Q', -1, -1, center_x + 600, 540),    # 28: Q (--.-)
            (None, -1, -1, center_x + 560, 540),   # 29: empty
            (None, -1, -1, center_x + 640, 540),   # 30: empty
            ('?', -1, -1, center_x - 240, 640),    # 31: ? (..--)
            ('?', -1, -1, center_x - 80, 640),     # 32: ? (.-.--)
        ]
        self.current_node = 0
        self.path_history = []

    def reset(self):
        self.current_node = 0
        self.path_history = []

    def go_dot(self):
        node = self.nodes[self.current_node]
        if node[1] != -1:
            self.current_node = node[1]
            self.path_history.append('.')
            return True
        return False

    def go_dash(self):
        node = self.nodes[self.current_node]
        if node[2] != -1:
            self.current_node = node[2]
            self.path_history.append('-')
            return True
        return False

    def get_current_letter(self):
        return self.nodes[self.current_node][0]

    def get_node_position(self, node_idx):
        if node_idx == -1:
            return None
        return (self.nodes[node_idx][3], self.nodes[node_idx][4])

    def is_leaf(self, node_idx):
        node = self.nodes[node_idx]
        return node[1] == -1 and node[2] == -1

    def get_path_to_root(self, node_idx):
        """Get all nodes from root to current"""
        path = []
        for i, (letter, dot, dash, x, y) in enumerate(self.nodes):
            if dot == node_idx or dash == node_idx:
                path.append(i)
                path.extend(self.get_path_to_root(i))
                break
        return path


class MorseGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Morse Code Translator")
        self.clock = pygame.time.Clock()
        # Use a bold font for better visibility
        self.font = pygame.font.SysFont('consolas', LETTER_FONT_SIZE, bold=True)
        self.info_font = pygame.font.SysFont('consolas', INFO_FONT_SIZE)
        self.output_font = pygame.font.SysFont('consolas', OUTPUT_FONT_SIZE, bold=True)
        self.big_font = pygame.font.SysFont('consolas', 48, bold=True)

        self.tree = MorseTree()
        self.output_text = ""
        self.current_code = ""

        self.space_pressed = False
        self.press_start_time = 0
        self.last_release_time = 0
        self.signal_buffer = deque(maxlen=5)

        self.active_nodes = set()
        self.glowing_letter = None
        self.glow_start_time = 0
        self.pulse_phase = 0
        self.path_nodes = set()  # Nodes in current path

        self.sound_enabled = False
        self.try_load_sound()

    def try_load_sound(self):
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=1)
            self.sound_enabled = True
        except:
            self.sound_enabled = False

    def generate_beep(self, duration, frequency=800):
        if not self.sound_enabled:
            return None
        try:
            import numpy as np
            sample_rate = 44100
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            wave = np.sin(frequency * t * 2 * np.pi)
            fade = 0.01
            fade_samples = int(fade * sample_rate)
            wave[:fade_samples] *= np.linspace(0, 1, fade_samples)
            wave[-fade_samples:] *= np.linspace(1, 0, fade_samples)
            audio = (wave * 32767).astype(np.int16)
            return pygame.sndarray.make_sound(audio)
        except:
            return None

    def play_dot(self):
        sound = self.generate_beep(0.1, 800)
        if sound:
            sound.play()

    def play_dash(self):
        sound = self.generate_beep(0.3, 600)
        if sound:
            sound.play()

    def draw_glow_circle(self, x, y, radius, color, intensity=1.0):
        """Draw a glowing circle with multiple layers"""
        # Outer glow
        for i in range(5, 0, -1):
            glow_radius = radius + i * 8
            alpha = int(30 * intensity / i)
            glow_surf = pygame.Surface((glow_radius * 2 + 20, glow_radius * 2 + 20), pygame.SRCALPHA)
            glow_color = (*color[:3], alpha)
            pygame.draw.circle(glow_surf, glow_color, (glow_radius + 10, glow_radius + 10), glow_radius)
            self.screen.blit(glow_surf, (x - glow_radius - 10, y - glow_radius - 10))

    def draw_tree(self):
        # Draw all connections
        for i, (letter, dot_child, dash_child, x, y) in enumerate(self.tree.nodes):
            # Draw dot connection (left)
            if dot_child != -1:
                child_pos = self.tree.get_node_position(dot_child)
                color = TREE_LINE_COLOR
                width = TREE_LINE_WIDTH
                # Highlight active path
                if self.tree.current_node == dot_child or dot_child in self.path_nodes:
                    color = PATH_ACTIVE_COLOR
                    width = TREE_LINE_WIDTH + 3
                pygame.draw.line(self.screen, color, (x, y), child_pos, width)

            # Draw dash connection (right)
            if dash_child != -1:
                child_pos = self.tree.get_node_position(dash_child)
                color = TREE_LINE_COLOR
                width = TREE_LINE_WIDTH
                # Highlight active path
                if self.tree.current_node == dash_child or dash_child in self.path_nodes:
                    color = PATH_ACTIVE_COLOR
                    width = TREE_LINE_WIDTH + 3
                pygame.draw.line(self.screen, color, (x, y), child_pos, width)

        # Draw all nodes
        for i, (letter, dot_child, dash_child, x, y) in enumerate(self.tree.nodes):
            is_current = (i == self.tree.current_node)
            is_in_path = (i in self.path_nodes)
            is_active = (i in self.active_nodes)

            if is_current:
                # Current position - strong pulsing glow
                pulse = (math.sin(self.pulse_phase * 0.15) + 1) / 2
                radius = NODE_RADIUS + 8 + int(4 * pulse)
                # Bright neon green glow
                glow_intensity = 0.7 + 0.3 * pulse
                self.draw_glow_circle(x, y, radius, NODE_ACTIVE_COLOR, glow_intensity)
                color = (
                    int(NODE_ACTIVE_COLOR[0] + 50 * pulse),
                    int(NODE_ACTIVE_COLOR[1]),
                    int(NODE_ACTIVE_COLOR[2] + 50 * pulse)
                )
            elif is_in_path:
                # Part of current path - medium glow
                self.draw_glow_circle(x, y, NODE_RADIUS + 4, NODE_GLOW_COLOR, 0.5)
                color = NODE_GLOW_COLOR
                radius = NODE_RADIUS + 2
            elif is_active:
                # Recently active - dim glow
                color = (80, 180, 120)
                radius = NODE_RADIUS + 1
            else:
                color = NODE_COLOR
                radius = NODE_RADIUS

            # Draw node circle with border
            pygame.draw.circle(self.screen, color, (x, y), radius)
            pygame.draw.circle(self.screen, (180, 190, 200), (x, y), radius, 3)

            # Draw letter with HIGHLIGHT effect
            if letter:
                text_color = LETTER_COLOR
                bg_color = None
                scale = 1.0

                if self.glowing_letter == letter and time.time() - self.glow_start_time < 1.5:
                    # Just decoded - bright flash
                    elapsed = time.time() - self.glow_start_time
                    glow_progress = 1.0 - (elapsed / 1.5)
                    # Bright yellow highlight
                    text_color = (
                        int(255),
                        int(255),
                        int(100 + 155 * glow_progress)
                    )
                    bg_color = (
                        int(255),
                        int(200 + 55 * glow_progress),
                        int(0)
                    )
                    scale = 1.0 + 0.3 * glow_progress
                    # Strong glow behind letter
                    self.draw_glow_circle(x, y, NODE_RADIUS + 15, LETTER_HIGHLIGHT_BG, glow_progress)
                elif is_current:
                    # Current position - bright white
                    text_color = (255, 255, 255)
                    scale = 1.1

                # Draw letter background highlight if active
                if bg_color:
                    bg_surf = pygame.Surface((60, 60), pygame.SRCALPHA)
                    pygame.draw.circle(bg_surf, (*bg_color, 180), (30, 30), 28)
                    self.screen.blit(bg_surf, (x - 30, y - 30))

                # Draw letter text - bigger and bolder
                font_size = int(LETTER_FONT_SIZE * scale)
                letter_font = pygame.font.SysFont('consolas', font_size, bold=True)
                text = letter_font.render(letter, True, text_color)
                text_rect = text.get_rect(center=(x, y))
                # Add shadow for better contrast
                shadow = letter_font.render(letter, True, (0, 0, 0))
                shadow_rect = shadow.get_rect(center=(x + 2, y + 2))
                self.screen.blit(shadow, shadow_rect)
                self.screen.blit(text, text_rect)

    def draw_ui(self):
        # Title with glow
        title = self.big_font.render("MORSE CODE TRANSLATOR", True, (0, 255, 150))
        title_shadow = self.big_font.render("MORSE CODE TRANSLATOR", True, (0, 100, 50))
        self.screen.blit(title_shadow, (SCREEN_WIDTH // 2 - title.get_width() // 2 + 2, 22))
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 20))

        # Instructions
        instructions = [
            "Hold SPACE: Short = DOT (.)  |  Long = DASH (-)",
            "Release to confirm  |  ENTER = Space  |  BACKSPACE = Delete  |  ESC = Clear"
        ]
        for i, line in enumerate(instructions):
            text = self.info_font.render(line, True, (150, 170, 190))
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 680 + i * 28))

        # Current code being entered - BIG and BRIGHT
        if self.current_code:
            code_text = self.big_font.render(f"CODE: {self.current_code}", True, (0, 255, 200))
            self.screen.blit(code_text, (SCREEN_WIDTH // 2 - code_text.get_width() // 2, 740))

        # Output text box
        output_bg = pygame.Rect(100, 780, SCREEN_WIDTH - 200, 70)
        pygame.draw.rect(self.screen, (30, 40, 50), output_bg, border_radius=10)
        pygame.draw.rect(self.screen, (0, 255, 150), output_bg, 3, border_radius=10)

        if self.output_text:
            output_text = self.big_font.render(self.output_text, True, (255, 255, 255))
        else:
            output_text = self.output_font.render("Output...", True, (100, 110, 120))
        self.screen.blit(output_text, (120, 795))

        # Signal indicator
        if self.space_pressed:
            press_duration = time.time() - self.press_start_time
            bar_width = min(press_duration * 200, 200)
            bar_color = (100, 255, 100) if press_duration < DOT_THRESHOLD else (255, 200, 50)

            # Progress bar background
            pygame.draw.rect(self.screen, (50, 60, 70), (SCREEN_WIDTH // 2 - 110, 620, 220, 40), border_radius=5)
            pygame.draw.rect(self.screen, bar_color, (SCREEN_WIDTH // 2 - 105, 625, bar_width, 30), border_radius=3)

            if press_duration < DOT_THRESHOLD:
                signal_text = "DOT (.)"
                text_color = (100, 255, 100)
            else:
                signal_text = "DASH (-)"
                text_color = (255, 220, 100)

            indicator = self.output_font.render(signal_text, True, text_color)
            self.screen.blit(indicator, (SCREEN_WIDTH // 2 - indicator.get_width() // 2, 665))

    def handle_input(self):
        current_time = time.time()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.output_text = ""
                    self.tree.reset()
                    self.current_code = ""
                    self.path_nodes.clear()

                elif event.key == pygame.K_BACKSPACE:
                    if self.output_text:
                        self.output_text = self.output_text[:-1]

                elif event.key == pygame.K_RETURN:
                    self.output_text += " "

                elif event.key == pygame.K_SPACE:
                    if not self.space_pressed:
                        self.space_pressed = True
                        self.press_start_time = current_time

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_SPACE and self.space_pressed:
                    self.space_pressed = False
                    press_duration = current_time - self.press_start_time
                    self.last_release_time = current_time

                    if press_duration < DOT_THRESHOLD:
                        self.process_signal('.')
                    else:
                        self.process_signal('-')

        if self.current_code and not self.space_pressed:
            if current_time - self.last_release_time > INACTIVITY_TIMEOUT:
                self.commit_letter()

        return True

    def process_signal(self, signal):
        self.current_code += signal

        if signal == '.':
            success = self.tree.go_dot()
            self.play_dot()
        else:
            success = self.tree.go_dash()
            self.play_dash()

        if success:
            self.active_nodes.add(self.tree.current_node)
            self.path_nodes.add(self.tree.current_node)
            letter = self.tree.get_current_letter()
            if letter and self.tree.is_leaf(self.tree.current_node):
                self.commit_letter()
        else:
            self.current_code = self.current_code[:-1]

    def commit_letter(self):
        letter = self.tree.get_current_letter()
        if letter:
            self.output_text += letter
            self.glowing_letter = letter
            self.glow_start_time = time.time()

        self.tree.reset()
        self.current_code = ""
        self.active_nodes.clear()
        self.path_nodes.clear()

    def run(self):
        running = True

        while running:
            running = self.handle_input()
            self.pulse_phase += 1
            self.screen.fill(BG_COLOR)
            self.draw_tree()
            self.draw_ui()
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = MorseGame()
    game.run()

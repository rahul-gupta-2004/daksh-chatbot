import pygame
import cv2
import sys
import numpy as np
from dotenv import load_dotenv
import os
from chat import get_chatbot_response
import threading
import time
import random
import queue

load_dotenv()

pygame.init()

# Set custom screen size to 1365x768
WIDTH, HEIGHT = 1365, 768
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("CS MentorAI")
clock = pygame.time.Clock()

video = cv2.VideoCapture("bg.mp4")
if not video.isOpened():
    print("Error: Could not load bg.mp4")
    sys.exit()

# Get video properties for optimal performance
video_fps = video.get(cv2.CAP_PROP_FPS)
print(f"Video FPS: {video_fps}")
print(f"Screen resolution: {WIDTH}x{HEIGHT}")

# Load robot animation images
def load_animation_frames(folder, prefix, count, start=1):
    frames = []
    for i in range(start, count + start):
        try:
            # Try different file naming patterns
            file_paths = [
                f"{folder}/{prefix}_{i}.png",
                f"{folder}/{prefix}{i}.png", 
                f"{folder}/{prefix}{i:02d}.png",
                f"{folder}/{i}.png"
            ]
            
            img_loaded = False
            for file_path in file_paths:
                try:
                    if os.path.exists(file_path):
                        img = pygame.image.load(file_path).convert_alpha()
                        # Scale robot images proportionally based on screen height
                        robot_height = int(HEIGHT * 0.56)  # 56% of screen height
                        robot_width = int(robot_height * 380 / 430)  # Maintain aspect ratio
                        img = pygame.transform.smoothscale(img, (robot_width, robot_height))
                        frames.append(img)
                        img_loaded = True
                        print(f"Successfully loaded: {file_path}")
                        break
                except Exception as e:
                    continue
            
            if not img_loaded:
                print(f"Could not load any variation for {prefix} frame {i}")
                
        except Exception as e:
            print(f"Error loading animation frame {i}: {e}")
    
    print(f"Loaded {len(frames)} frames from {folder}")
    return frames

# Load all animation frames
talk_frames = load_animation_frames("TalkFile", "Talk", 8, 1)
wave_frames = load_animation_frames("WaveFile", "Wave", 25, 1)
loading_frames = load_animation_frames("LoadingFile", "Loading", 10, 1)

# If loading frames failed to load, create a simple animated effect
if len(loading_frames) == 0:
    print("Creating fallback loading animation...")
    loading_frames = []
    robot_height = int(HEIGHT * 0.56)
    robot_width = int(robot_height * 380 / 430)
    for i in range(10):
        # Create a simple colored square that changes color
        surf = pygame.Surface((robot_width, robot_height), pygame.SRCALPHA)
        color_val = (i * 25) % 255
        pygame.draw.rect(surf, (47, 216, 236, 200), (0, 0, robot_width, robot_height), border_radius=20)
        pygame.draw.rect(surf, (255, 222, 89, 150), (20, 20, robot_width-40, robot_height-40), border_radius=15)
        loading_frames.append(surf)

print(f"Final counts - Talk: {len(talk_frames)}, Wave: {len(wave_frames)}, Loading: {len(loading_frames)}")

# Load static robot images
robot_normal = pygame.image.load("robot.png")
robot_height = int(HEIGHT * 0.56)
robot_width = int(robot_height * 380 / 430)
robot_normal = pygame.transform.smoothscale(robot_normal, (robot_width, robot_height))

# Start with normal robot
current_robot = robot_normal
current_animation = None
animation_frames = []
animation_index = 0
animation_speed = 3  # Faster animation speed
animation_counter = 0
animation_loop_count = 0
ANIMATION_LOOPS = 2  # Wave animation loops twice

# Wave greetings list
wave_greetings = [
    "Hello! I'm your CS department assistant!",
    "Nice to meet you! How can I help?",
    "Welcome to Christ University CS Department!",
    "Hi there! Ready to explore computer science?",
    "Greetings! I'm here to assist you!",
    "Hello! Discover amazing opportunities in CS!",
    "Hi! Let's talk about computer science!",
    "Welcome! I'm your guide to CS department!",
    "Hello there! Excited to help you today!",
    "Hi! The future of tech starts here!"
]

# Load icons
send_icon = pygame.image.load("icons/send.png")
setting_icon = pygame.image.load("icons/setting.png")
wave_icon = pygame.image.load("icons/wave.png")

# Scale icons proportionally based on screen size
icon_size = max(40, int(HEIGHT * 0.06))  # At least 40px, but proportional to screen height
send_icon = pygame.transform.scale(send_icon, (icon_size, icon_size))
setting_icon = pygame.transform.scale(setting_icon, (icon_size, icon_size))
wave_icon = pygame.transform.scale(wave_icon, (icon_size, icon_size))

# Font sizes scaled to screen resolution
base_font_size = max(24, int(HEIGHT * 0.03))  # Responsive base font size
FONT_TITLE = pygame.font.Font("OpenSans-Bold.ttf", int(base_font_size * 2.1))
FONT_BUTTON = pygame.font.Font("OpenSans-Bold.ttf", int(base_font_size * 1.3))
FONT_TEXTBOX = pygame.font.Font("OpenSans-Regular.ttf", int(base_font_size * 1.3))
FONT_POPUP_TITLE = pygame.font.Font("OpenSans-Bold.ttf", int(base_font_size * 1.5))
FONT_POPUP_ITEM = pygame.font.Font("OpenSans-Regular.ttf", int(base_font_size * 1.2))
FONT_SPEECH = pygame.font.Font("OpenSans-Regular.ttf", base_font_size)
FONT_RESPONSE = pygame.font.Font("OpenSans-Regular.ttf", int(base_font_size * 0.9))  # Smaller font for AI response
FONT_RESPONSE_HEADING = pygame.font.Font("OpenSans-Bold.ttf", int(base_font_size * 1.3))

C_WHITE = (255, 255, 255)
C_BUTTON_BG = (12, 52, 112)
C_BUTTON_BORDER = (47, 216, 236)
C_BUTTON_TEXT = (255, 222, 89)
C_BUTTON_DISABLED_BG = (60, 60, 80)
C_BUTTON_DISABLED_BORDER = (100, 100, 120)
C_BUTTON_DISABLED_TEXT = (150, 150, 150)
C_TEXTBOX_BG = (84, 86, 91)
C_TEXTBOX_BORDER = (47, 216, 236)
C_TEXTBOX_TEXT = (252, 251, 253)
C_PLACEHOLDER_TEXT = (180, 180, 180)
C_SETTING_BG = (62, 0, 125)
C_SETTING_BORDER = (255, 102, 196)
C_ICON_BG = (73, 50, 107)
C_ICON_BORDER = (255, 102, 196)
C_POPUP_BG = (40, 40, 60)
C_POPUP_BORDER = (47, 216, 236)
C_POPUP_TITLE = (255, 255, 255)
C_MODAL_ITEM_BG = (60, 60, 80)
C_MODAL_ITEM_HOVER = (80, 80, 100)
C_MODAL_ITEM_SELECTED = (12, 52, 112)
C_MODAL_ITEM_TEXT = (255, 255, 255)
C_SPEECH_BG = (40, 40, 40, 180)
C_SPEECH_TEXT = (255, 255, 255)
C_RESPONSE_BG = (30, 30, 40, 240)
C_RESPONSE_BORDER = (47, 216, 236)
C_RESPONSE_TEXT = (255, 255, 255)
C_RESPONSE_HEADING = (255, 222, 89)

# New colors for wave button - matching the color palette
C_WAVE_BG = (30, 70, 120)  # Dark blue background matching theme
C_WAVE_BORDER = (47, 216, 236)  # Same cyan border as other buttons
C_WAVE_TEXT = (255, 222, 89)  # Same gold text as other buttons
C_WAVE_DISABLED_BG = (60, 60, 80)  # Disabled state for wave button

# Layout constants - responsive to screen size
SETTING_BUTTON_X = int(WIDTH * 0.03)  # 3% from left
SETTING_BUTTON_Y = int(HEIGHT * 0.885)  # 88.5% from top
SEND_BUTTON_X = int(WIDTH * 0.937)  # 93.7% from left (original relative position)
SEND_BUTTON_Y = int(HEIGHT * 0.885)
SEND_BUTTON_WIDTH = int(HEIGHT * 0.091)  # Increased button size, same as textbox height

# Textbox extends from after settings button to before send button
TEXTBOX_MARGIN = int(WIDTH * 0.015)  # 1.5% of screen width
TEXTBOX_X = SETTING_BUTTON_X + SEND_BUTTON_WIDTH + TEXTBOX_MARGIN  # Use the larger button width
TEXTBOX_WIDTH = SEND_BUTTON_X - TEXTBOX_X - TEXTBOX_MARGIN
TEXTBOX_HEIGHT = int(HEIGHT * 0.091)  # 9.1% of screen height
TEXTBOX_Y = int(HEIGHT * 0.872)  # 87.2% from top

# Robot position - centered vertically on left side
ROBOT_X = int(WIDTH * 0.078)  # 7.8% from left
ROBOT_Y = int(HEIGHT * 0.22)  # 22% from top

# Right panel positions (wave button and prefilled buttons)
RIGHT_PANEL_X = int(WIDTH * 0.476)  # 47.6% from left
RIGHT_PANEL_WIDTH = int(WIDTH * 0.476)  # 47.6% of screen width
BUTTON_HEIGHT = int(HEIGHT * 0.091)  # 9.1% of screen height
BUTTON_SPACING = int(HEIGHT * 0.026)  # 2.6% of screen height

WAVE_BUTTON_Y = int(HEIGHT * 0.117)  # 11.7% from top
PREFILLED_START_Y = WAVE_BUTTON_Y + BUTTON_HEIGHT + BUTTON_SPACING

# Response box position and size
RESPONSE_BOX_X = RIGHT_PANEL_X
RESPONSE_BOX_Y = WAVE_BUTTON_Y
RESPONSE_BOX_WIDTH = RIGHT_PANEL_WIDTH
RESPONSE_BOX_HEIGHT = int(HEIGHT * 0.703)  # 70.3% of screen height

class InputBox:
    def __init__(self, x, y, w, h, placeholder="Please ask a question"):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = ""
        self.placeholder = placeholder
        self.active = False
        self.txt_surface = FONT_TEXTBOX.render(self.placeholder, True, C_PLACEHOLDER_TEXT)
        self.cursor_visible = True
        self.cursor_timer = 0
        self.cursor_position = 0
        self.scroll_offset = 0
        self.key_repeat_timer = 0
        self.key_repeat_delay = 300  # ms before repeat starts
        self.key_repeat_interval = 50  # ms between repeats
        self.last_key = None
        self.last_key_time = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
            if self.active:
                # Set cursor position based on click
                self._set_cursor_from_mouse(event.pos)

        if event.type == pygame.KEYDOWN and self.active:
            self.last_key = event.key
            self.last_key_time = pygame.time.get_ticks()
            self.key_repeat_timer = 0
            
            if event.key == pygame.K_RETURN:
                # Enter key works like send button
                return "SUBMIT"
            elif event.key == pygame.K_ESCAPE:
                # ESC key to exit fullscreen
                pygame.quit()
                sys.exit()
            elif event.key == pygame.K_BACKSPACE:
                if self.cursor_position > 0:
                    self.text = self.text[:self.cursor_position-1] + self.text[self.cursor_position:]
                    self.cursor_position -= 1
            elif event.key == pygame.K_DELETE:
                if self.cursor_position < len(self.text):
                    self.text = self.text[:self.cursor_position] + self.text[self.cursor_position+1:]
            elif event.key == pygame.K_LEFT:
                if self.cursor_position > 0:
                    self.cursor_position -= 1
            elif event.key == pygame.K_RIGHT:
                if self.cursor_position < len(self.text):
                    self.cursor_position += 1
            elif event.key == pygame.K_HOME:
                self.cursor_position = 0
            elif event.key == pygame.K_END:
                self.cursor_position = len(self.text)
            elif event.key == pygame.K_v and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                # Ctrl+V paste
                try:
                    paste_text = pygame.scrap.get(pygame.SCRAP_TEXT).decode('utf-8')
                    self.text = self.text[:self.cursor_position] + paste_text + self.text[self.cursor_position:]
                    self.cursor_position += len(paste_text)
                except:
                    pass
            elif event.key == pygame.K_c and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                # Ctrl+C copy
                if self.text:
                    pygame.scrap.put(pygame.SCRAP_TEXT, self.text.encode('utf-8'))
            elif event.key == pygame.K_x and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                # Ctrl+X cut
                if self.text:
                    pygame.scrap.put(pygame.SCRAP_TEXT, self.text.encode('utf-8'))
                    self.text = ""
                    self.cursor_position = 0
            elif event.key == pygame.K_a and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                # Ctrl+A select all
                self.cursor_position = len(self.text)
            elif event.unicode.isprintable():
                self.text = self.text[:self.cursor_position] + event.unicode + self.text[self.cursor_position:]
                self.cursor_position += 1
            
            self._update_text_surface()
            return None

        elif event.type == pygame.KEYUP and self.active:
            if event.key == self.last_key:
                self.last_key = None

        return None

    def update(self, dt):
        # Handle key repeats for better text editing
        current_time = pygame.time.get_ticks()
        if self.last_key and current_time - self.last_key_time > self.key_repeat_delay:
            self.key_repeat_timer += dt
            if self.key_repeat_timer >= self.key_repeat_interval:
                self.key_repeat_timer = 0
                # Simulate key press for repeating
                fake_event = pygame.event.Event(pygame.KEYDOWN, key=self.last_key, unicode='')
                self.handle_event(fake_event)

        # Update cursor blink
        self.cursor_timer += dt
        if self.cursor_timer >= 500:  # Blink every 500ms
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0

        # Update scroll offset based on cursor position
        self._update_scroll_offset()

    def _set_cursor_from_mouse(self, pos):
        """Set cursor position based on mouse click"""
        if not self.text:
            self.cursor_position = 0
            return

        x_pos = pos[0] - self.rect.x - 20 + self.scroll_offset  # Account for padding and scroll
        
        # Find the closest character position
        closest_pos = 0
        min_distance = float('inf')
        
        for i in range(len(self.text) + 1):
            test_text = self.text[:i]
            text_surface = FONT_TEXTBOX.render(test_text, True, C_TEXTBOX_TEXT)
            text_width = text_surface.get_width()
            distance = abs(x_pos - text_width)
            
            if distance < min_distance:
                min_distance = distance
                closest_pos = i
        
        self.cursor_position = closest_pos

    def _update_scroll_offset(self):
        """Update scroll offset to keep cursor visible"""
        if not self.text:
            self.scroll_offset = 0
            return

        # Calculate cursor position in pixels
        text_before_cursor = self.text[:self.cursor_position]
        cursor_surface = FONT_TEXTBOX.render(text_before_cursor, True, C_TEXTBOX_TEXT)
        cursor_pixel_pos = cursor_surface.get_width()
        
        # Adjust scroll offset to keep cursor visible
        visible_width = self.rect.width - 40  # Account for padding
        
        if cursor_pixel_pos < self.scroll_offset:
            # Cursor is to the left of visible area
            self.scroll_offset = max(0, cursor_pixel_pos - 10)
        elif cursor_pixel_pos > self.scroll_offset + visible_width:
            # Cursor is to the right of visible area
            self.scroll_offset = cursor_pixel_pos - visible_width + 10

    def _update_text_surface(self):
        """Update the text surface when text changes"""
        if self.text:
            self.txt_surface = FONT_TEXTBOX.render(self.text, True, C_TEXTBOX_TEXT)
        else:
            self.txt_surface = FONT_TEXTBOX.render(self.placeholder, True, C_PLACEHOLDER_TEXT)

    def clear(self):
        self.text = ""
        self.cursor_position = 0
        self.scroll_offset = 0
        self._update_text_surface()

    def set_text(self, new_text):
        self.text = new_text
        self.cursor_position = len(self.text)
        self.scroll_offset = 0
        self._update_text_surface()

    def draw(self, screen):
        pygame.draw.rect(screen, C_TEXTBOX_BG, self.rect, border_radius=18)
        pygame.draw.rect(screen, C_TEXTBOX_BORDER, self.rect, 3, border_radius=18)

        # Calculate visible portion of text
        visible_text = self.text
        text_surface = FONT_TEXTBOX.render(visible_text, True, C_TEXTBOX_TEXT)
        
        # Apply scroll offset
        text_x = self.rect.x + 20 - self.scroll_offset
        text_y = self.rect.y + (self.rect.height - text_surface.get_height()) // 2

        # Create a clipping area for the text
        clip_rect = pygame.Rect(self.rect.x + 10, self.rect.y + 10, self.rect.width - 20, self.rect.height - 20)
        old_clip = screen.get_clip()
        screen.set_clip(clip_rect)
        
        # Draw the text
        screen.blit(text_surface, (text_x, text_y))
        
        # Draw cursor if active and visible
        if self.active and self.cursor_visible:
            cursor_text = self.text[:self.cursor_position]
            cursor_surface = FONT_TEXTBOX.render(cursor_text, True, C_TEXTBOX_TEXT)
            cursor_x = self.rect.x + 20 + cursor_surface.get_width() - self.scroll_offset
            cursor_y = text_y
            cursor_height = text_surface.get_height()
            pygame.draw.line(screen, C_TEXTBOX_TEXT, (cursor_x, cursor_y), (cursor_x, cursor_y + cursor_height), 2)
        
        # Restore clipping
        screen.set_clip(old_clip)

class ResponseBox:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = ""
        self.visible = False
        self.ask_another_rect = pygame.Rect(x + 20, y + h - 80, w - 40, 60)

    def show(self, text):
        self.text = text
        self.visible = True
        self.ask_another_rect = pygame.Rect(self.rect.x + 20, self.rect.y + self.rect.height - 80, self.rect.width - 40, 60)

    def hide(self):
        self.visible = False
        self.text = ""

    def handle_event(self, event):
        if not self.visible:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.ask_another_rect.collidepoint(event.pos):
                self.hide()
                return True
        return False

    def draw(self, screen):
        if not self.visible:
            return

        # Draw response box background with transparency
        response_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        response_surface.fill(C_RESPONSE_BG)
        pygame.draw.rect(response_surface, C_RESPONSE_BORDER, (0, 0, self.rect.width, self.rect.height), 3, border_radius=20)
        screen.blit(response_surface, self.rect)

        # Draw response heading
        heading_text = "AI Response"
        heading_surface = FONT_RESPONSE_HEADING.render(heading_text, True, C_RESPONSE_HEADING)
        screen.blit(heading_surface, (self.rect.x + 20, self.rect.y + 20))

        # Draw separator line
        separator_y = self.rect.y + 70
        pygame.draw.line(screen, C_RESPONSE_BORDER, (self.rect.x + 20, separator_y), (self.rect.x + self.rect.width - 20, separator_y), 2)

        # Draw response text with word wrapping - using smaller font
        text_lines = self._wrap_text(self.text, self.rect.width - 40)
        y_offset = separator_y + 20
        
        for line in text_lines:
            text_surface = FONT_RESPONSE.render(line, True, C_RESPONSE_TEXT)
            screen.blit(text_surface, (self.rect.x + 20, y_offset))
            y_offset += text_surface.get_height() + 8

        # Draw "Ask Another Question" button - full width of response box
        pygame.draw.rect(screen, C_BUTTON_BG, self.ask_another_rect, border_radius=15)
        pygame.draw.rect(screen, C_BUTTON_BORDER, self.ask_another_rect, 3, border_radius=15)
        
        ask_text = FONT_BUTTON.render("Ask Another Question", True, C_BUTTON_TEXT)
        ask_text_rect = ask_text.get_rect(center=self.ask_another_rect.center)
        screen.blit(ask_text, ask_text_rect)

    def _wrap_text(self, text, max_width):
        """Wrap text to fit within max_width using the smaller response font"""
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_surface = FONT_RESPONSE.render(test_line, True, C_RESPONSE_TEXT)
            
            if test_surface.get_width() <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines

class SettingsPopup:
    def __init__(self):
        self.visible = False
        self.models = ["Google Gemini", "Groq AI", "GPT-OSS", "Kimi AI", "Meta Llama"]
        self.selected_model = "Google Gemini"
        popup_width = int(WIDTH * 0.3)  # 30% of screen width
        popup_height = int(HEIGHT * 0.65)  # 65% of screen height
        self.popup_rect = pygame.Rect(0, 0, popup_width, popup_height)
        self.popup_rect.center = (WIDTH // 2, HEIGHT // 2)
        self.model_rects = []
        self.close_button_rect = pygame.Rect(0, 0, int(popup_width * 0.3), int(HEIGHT * 0.065))

    def toggle(self):
        self.visible = not self.visible

    def handle_event(self, event):
        if not self.visible:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            
            if self.close_button_rect.collidepoint(mx, my):
                self.visible = False
                return True
            
            for i, model_rect in enumerate(self.model_rects):
                if model_rect.collidepoint(mx, my):
                    self.selected_model = self.models[i]
                    return True
            
            if not self.popup_rect.collidepoint(mx, my):
                self.visible = False
                return True

        return False

    def draw(self, screen):
        if not self.visible:
            return

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        pygame.draw.rect(screen, C_POPUP_BG, self.popup_rect, border_radius=20)
        pygame.draw.rect(screen, C_POPUP_BORDER, self.popup_rect, 3, border_radius=20)

        title = FONT_POPUP_TITLE.render("Select AI Model", True, C_POPUP_TITLE)
        title_rect = title.get_rect(center=(self.popup_rect.centerx, self.popup_rect.y + 50))
        screen.blit(title, title_rect)

        total_height = self.popup_rect.height - 120
        item_height = int(HEIGHT * 0.08)  # Increased height for model selection buttons
        gap = (total_height - (6 * item_height)) // 7

        self.model_rects = []
        start_y = self.popup_rect.y + 80 + gap

        for i, model in enumerate(self.models):
            model_rect = pygame.Rect(
                self.popup_rect.x + 40,
                start_y + i * (item_height + gap),
                self.popup_rect.width - 80,
                item_height
            )
            self.model_rects.append(model_rect)

            mouse_pos = pygame.mouse.get_pos()
            is_hovered = model_rect.collidepoint(mouse_pos)
            is_selected = model == self.selected_model

            if is_selected:
                bg_color = C_MODAL_ITEM_SELECTED
            elif is_hovered:
                bg_color = C_MODAL_ITEM_HOVER
            else:
                bg_color = C_MODAL_ITEM_BG

            pygame.draw.rect(screen, bg_color, model_rect, border_radius=12)
            pygame.draw.rect(screen, C_POPUP_BORDER, model_rect, 2, border_radius=12)

            model_text = FONT_POPUP_ITEM.render(model, True, C_MODAL_ITEM_TEXT)
            model_text_rect = model_text.get_rect(center=model_rect.center)
            screen.blit(model_text, model_text_rect)

        self.close_button_rect = pygame.Rect(
            self.popup_rect.x + (self.popup_rect.width - self.close_button_rect.width) // 2,
            start_y + 5 * (item_height + gap),
            self.close_button_rect.width,
            item_height
        )

        pygame.draw.rect(screen, C_BUTTON_BG, self.close_button_rect, border_radius=10)
        pygame.draw.rect(screen, C_BUTTON_BORDER, self.close_button_rect, 2, border_radius=10)
        
        close_text = FONT_POPUP_ITEM.render("Close", True, C_BUTTON_TEXT)
        close_text_rect = close_text.get_rect(center=self.close_button_rect.center)
        screen.blit(close_text, close_text_rect)

def draw_centered_button(text, x, y, w, h, enabled=True, selected=False, is_wave_button=False):
    if is_wave_button:
        if enabled:
            pygame.draw.rect(screen, C_WAVE_BG, (x, y, w, h), border_radius=18)
            pygame.draw.rect(screen, C_WAVE_BORDER, (x, y, w, h), 3, border_radius=18)
        else:
            pygame.draw.rect(screen, C_WAVE_DISABLED_BG, (x, y, w, h), border_radius=18)
            pygame.draw.rect(screen, C_BUTTON_DISABLED_BORDER, (x, y, w, h), 3, border_radius=18)
        
        if text:
            label_color = C_WAVE_TEXT if enabled else C_BUTTON_DISABLED_TEXT
            label = FONT_BUTTON.render(text, True, label_color)
            label_rect = label.get_rect(center=(x + w // 2, y + h // 2))
            screen.blit(label, label_rect)
    elif selected:
        pygame.draw.rect(screen, C_MODAL_ITEM_SELECTED, (x, y, w, h), border_radius=18)
        pygame.draw.rect(screen, C_BUTTON_BORDER, (x, y, w, h), 3, border_radius=18)
        label = FONT_BUTTON.render(text, True, C_BUTTON_TEXT)
        label_rect = label.get_rect(center=(x + w // 2, y + h // 2))
        screen.blit(label, label_rect)
    elif enabled:
        pygame.draw.rect(screen, C_BUTTON_BG, (x, y, w, h), border_radius=18)
        pygame.draw.rect(screen, C_BUTTON_BORDER, (x, y, w, h), 3, border_radius=18)
        label = FONT_BUTTON.render(text, True, C_BUTTON_TEXT)
        label_rect = label.get_rect(center=(x + w // 2, y + h // 2))
        screen.blit(label, label_rect)
    else:
        pygame.draw.rect(screen, C_BUTTON_DISABLED_BG, (x, y, w, h), border_radius=18)
        pygame.draw.rect(screen, C_BUTTON_DISABLED_BORDER, (x, y, w, h), 3, border_radius=18)
        label = FONT_BUTTON.render(text, True, C_BUTTON_DISABLED_TEXT)
        label_rect = label.get_rect(center=(x + w // 2, y + h // 2))
        screen.blit(label, label_rect)

def draw_icon_button(icon, x, y, w, h, enabled=True):
    if enabled:
        pygame.draw.rect(screen, C_ICON_BG, (x, y, w, h), border_radius=18)
        pygame.draw.rect(screen, C_ICON_BORDER, (x, y, w, h), 3, border_radius=18)
    else:
        pygame.draw.rect(screen, C_BUTTON_DISABLED_BG, (x, y, w, h), border_radius=18)
        pygame.draw.rect(screen, C_BUTTON_DISABLED_BORDER, (x, y, w, h), 3, border_radius=18)
    
    # Center the icon in the button
    icon_rect = icon.get_rect(center=(x + w // 2, y + h // 2))
    screen.blit(icon, icon_rect)

def draw_toast_notification(message, duration=180):  # 3 seconds at 60 FPS
    """Draw a toast notification at the bottom center of the screen"""
    toast_surface = FONT_SPEECH.render(message, True, C_SPEECH_TEXT)
    toast_bg = pygame.Surface((toast_surface.get_width() + 40, toast_surface.get_height() + 20), pygame.SRCALPHA)
    toast_bg.fill(C_SPEECH_BG)
    
    toast_x = WIDTH // 2 - toast_bg.get_width() // 2
    toast_y = HEIGHT - 150  # Position near bottom
    
    screen.blit(toast_bg, (toast_x, toast_y))
    screen.blit(toast_surface, (toast_x + 20, toast_y + 10))
    
    return duration

def start_animation(animation_type, loops=1):
    global current_animation, animation_frames, animation_index, animation_counter, animation_loop_count
    current_animation = animation_type
    animation_index = 0
    animation_counter = 0
    animation_loop_count = loops
    
    if animation_type == "talk":
        animation_frames = talk_frames
    elif animation_type == "wave":
        animation_frames = wave_frames
    elif animation_type == "loading":
        animation_frames = loading_frames
        print(f"Started loading animation with {len(animation_frames)} frames")

def stop_animation():
    global current_animation, current_robot
    current_animation = None
    current_robot = robot_normal

def update_animation():
    global animation_index, animation_counter, animation_loop_count
    
    if current_animation and animation_frames:
        animation_counter += 1
        if animation_counter >= animation_speed:
            animation_counter = 0
            animation_index += 1
            
            # Handle animation completion
            if animation_index >= len(animation_frames):
                if current_animation == "wave" and animation_loop_count > 1:
                    animation_loop_count -= 1
                    animation_index = 0  # Restart animation for next loop
                else:
                    stop_animation()  # Stop after all loops

def get_current_animation_frame():
    if current_animation and animation_frames and animation_index < len(animation_frames):
        return animation_frames[animation_index]
    return current_robot

def generate_response_thread(input_text, model_type):
    global response_text, is_generating_response, response_delay_timer
    
    print(f"Generating response for: {input_text}")
    response = get_chatbot_response(input_text, model_type)
    response_text = response
    print(f"Generated response: {response}")
    
    # Start 2-second delay after response generation
    is_generating_response = False
    response_delay_timer = 0

def trigger_wave_animation():
    """Trigger wave animation with random greeting"""
    if is_generating_response or response_delay_timer > 0 or response_box.visible:
        print("Cannot start wave animation - response in progress")
        return
    
    print("Starting wave animation...")
    start_animation("wave", loops=2)  # Play wave animation twice
    
    # Select a random greeting and show it as a toast
    global wave_toast_timer, current_wave_message
    current_wave_message = random.choice(wave_greetings)
    wave_toast_timer = 180  # 3 seconds at 60 FPS

def process_text_response():
    global is_generating_response, response_text, response_delay_timer
    
    if textbox.text.strip() and not is_generating_response and response_delay_timer == 0 and not response_box.visible:
        print(f"Sending query: {textbox.text}")
        is_generating_response = True
        start_animation("loading")
        
        # Start response generation in a separate thread
        thread = threading.Thread(target=generate_response_thread, args=(textbox.text, settings_popup.selected_model))
        thread.daemon = True
        thread.start()
        
        button_states["selected_index"] = None
        button_states["buttons_enabled"] = True
        textbox.clear()

# Initialize components with proper layout
textbox = InputBox(TEXTBOX_X, TEXTBOX_Y, TEXTBOX_WIDTH, TEXTBOX_HEIGHT)
settings_popup = SettingsPopup()
response_box = ResponseBox(RESPONSE_BOX_X, RESPONSE_BOX_Y, RESPONSE_BOX_WIDTH, RESPONSE_BOX_HEIGHT)

prefilled_buttons = [
    "Events & Workshops",
    "Courses & Programs", 
    "Placement & Internship",
    "Department Committees",
    "Faculty & their Specialisation"
]

button_states = {
    "selected_index": None,
    "buttons_enabled": True
}

button_rects = []

# Animation states
is_generating_response = False
response_text = ""
response_delay_timer = 0
RESPONSE_DELAY = 60  # 2 seconds at 30 FPS

# Wave toast notification
wave_toast_timer = 0
current_wave_message = ""

# Adjusted positions with proper gaps
wave_button_rect = pygame.Rect(RIGHT_PANEL_X, WAVE_BUTTON_Y, RIGHT_PANEL_WIDTH, BUTTON_HEIGHT)

# Initialize scrap for copy-paste
pygame.scrap.init()

# Main game loop
last_time = pygame.time.get_ticks()

while True:
    # Calculate delta time for smooth animations
    current_time = pygame.time.get_ticks()
    dt = current_time - last_time
    last_time = current_time

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            video.release()
            pygame.quit()
            sys.exit()

        if settings_popup.handle_event(event):
            continue

        if response_box.handle_event(event):
            # Reset to normal state when "Ask Another Question" is clicked
            stop_animation()
            continue

        # Handle textbox events and check for Enter key submission
        result = textbox.handle_event(event)
        if result == "SUBMIT":
            process_text_response()

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos

            # Only handle these if response box is not visible
            if not response_box.visible and button_states["buttons_enabled"]:
                # Wave button - only enabled when not generating response
                if wave_button_rect.collidepoint(mx, my) and not is_generating_response and response_delay_timer == 0:
                    trigger_wave_animation()
                
                # Prefilled buttons
                for i, button_rect in enumerate(button_rects):
                    if button_rect.collidepoint(mx, my):
                        button_text = prefilled_buttons[i]
                        query = f"Give me details on {button_text}."
                        textbox.set_text(query)
                        button_states["selected_index"] = i
                        button_states["buttons_enabled"] = False
                        break

            # Settings button
            settings_button_rect = pygame.Rect(SETTING_BUTTON_X, SETTING_BUTTON_Y, SEND_BUTTON_WIDTH, TEXTBOX_HEIGHT)
            if settings_button_rect.collidepoint(mx, my):
                settings_popup.toggle()

            # Send button (larger button)
            send_button_rect = pygame.Rect(SEND_BUTTON_X, SEND_BUTTON_Y, SEND_BUTTON_WIDTH, TEXTBOX_HEIGHT)
            if send_button_rect.collidepoint(mx, my):
                process_text_response()

    # Handle response delay after generation
    if not is_generating_response and response_text and response_delay_timer < RESPONSE_DELAY:
        response_delay_timer += 1
        if response_delay_timer >= RESPONSE_DELAY:
            # 2-second delay completed, now show response box and talking animation
            print(f"Delay completed, showing response: {response_text}")
            response_box.show(response_text)
            start_animation("talk")
            response_text = ""
            response_delay_timer = 0

    # Keep talking animation while response box is visible
    if response_box.visible and current_animation != "talk":
        start_animation("talk")

    # Update animation
    update_animation()

    # Update textbox with delta time for key repeats
    textbox.update(dt)

    # Update wave toast timer
    if wave_toast_timer > 0:
        wave_toast_timer -= 1

    # Always update video background - never stop
    ret, frame = video.read()
    if not ret:
        video.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ret, frame = video.read()
    
    # Convert BGR to RGB
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Get video dimensions
    video_height, video_width = frame.shape[:2]
    
    # Calculate scale factors for both dimensions
    scale_x = WIDTH / video_width
    scale_y = HEIGHT / video_height
    
    # Use the larger scale factor to ensure the video covers the entire screen
    scale_factor = max(scale_x, scale_y)
    
    # Calculate new dimensions
    new_width = int(video_width * scale_factor)
    new_height = int(video_height * scale_factor)
    
    # Resize the frame
    scaled_frame = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_LINEAR)
    
    # Calculate crop coordinates to center the video
    crop_x = (new_width - WIDTH) // 2
    crop_y = (new_height - HEIGHT) // 2
    
    # Ensure crop coordinates are within bounds
    crop_x = max(0, crop_x)
    crop_y = max(0, crop_y)
    
    # Crop the frame to exactly match screen dimensions
    frame = scaled_frame[crop_y:crop_y + HEIGHT, crop_x:crop_x + WIDTH]
    
    # Convert to pygame surface
    frame_surface = pygame.image.frombuffer(frame.tobytes(), frame.shape[1::-1], "RGB")
    
    screen.blit(frame_surface, (0, 0))

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 120))
    screen.blit(overlay, (0, 0))

    title = FONT_TITLE.render("CS MentorAI", True, C_WHITE)
    screen.blit(title, (int(WIDTH * 0.044), int(HEIGHT * 0.052)))  # 4.4% from left, 5.2% from top

    # Draw the current robot image (normal, or animation)
    screen.blit(get_current_animation_frame(), (ROBOT_X, ROBOT_Y))

    # Only show wave button and prefilled buttons if response box is not visible
    if not response_box.visible:
        # Draw wave button with text and icon - disable during response generation
        wave_enabled = not is_generating_response and response_delay_timer == 0
        draw_centered_button("Wave Animation", wave_button_rect.x, wave_button_rect.y, 
                            wave_button_rect.width, wave_button_rect.height, 
                            enabled=wave_enabled, is_wave_button=True)
        
        # Draw wave icon on the left side of the button
        wave_icon_rect = wave_icon.get_rect(center=(wave_button_rect.x + icon_size, wave_button_rect.centery))
        screen.blit(wave_icon, wave_icon_rect)

        # Draw prefilled buttons with proper gap
        button_rects = []
        for i, txt in enumerate(prefilled_buttons):
            button_rect = pygame.Rect(RIGHT_PANEL_X, PREFILLED_START_Y + i * (BUTTON_HEIGHT + BUTTON_SPACING), RIGHT_PANEL_WIDTH, BUTTON_HEIGHT)
            button_rects.append(button_rect)
            
            is_selected = (i == button_states["selected_index"])
            is_enabled = button_states["buttons_enabled"] or is_selected
            
            draw_centered_button(txt, RIGHT_PANEL_X, PREFILLED_START_Y + i * (BUTTON_HEIGHT + BUTTON_SPACING), 
                               RIGHT_PANEL_WIDTH, BUTTON_HEIGHT, enabled=is_enabled, selected=is_selected)

    # Draw response box (will only draw if visible)
    response_box.draw(screen)

    # Draw status messages (only if response box is not visible)
    if not response_box.visible:
        if is_generating_response:
            if current_animation == "loading":
                status_text = "Generating response..."
            else:
                status_text = "Processing..."
            
            speech_surface = FONT_SPEECH.render(status_text, True, C_SPEECH_TEXT)
            speech_bg = pygame.Surface((speech_surface.get_width() + 20, speech_surface.get_height() + 10), pygame.SRCALPHA)
            speech_bg.fill(C_SPEECH_BG)
            screen.blit(speech_bg, (WIDTH//2 - speech_bg.get_width()//2, int(HEIGHT * 0.78)))  # 78% from top
            screen.blit(speech_surface, (WIDTH//2 - speech_surface.get_width()//2, int(HEIGHT * 0.785)))
        
        elif response_delay_timer > 0:
            speech_surface = FONT_SPEECH.render("Preparing response...", True, C_SPEECH_TEXT)
            speech_bg = pygame.Surface((speech_surface.get_width() + 20, speech_surface.get_height() + 10), pygame.SRCALPHA)
            speech_bg.fill(C_SPEECH_BG)
            screen.blit(speech_bg, (WIDTH//2 - speech_bg.get_width()//2, int(HEIGHT * 0.78)))
            screen.blit(speech_surface, (WIDTH//2 - speech_surface.get_width()//2, int(HEIGHT * 0.785)))
        
        # Draw wave toast notification if active
        elif wave_toast_timer > 0:
            toast_surface = FONT_SPEECH.render(current_wave_message, True, C_SPEECH_TEXT)
            toast_bg = pygame.Surface((toast_surface.get_width() + 40, toast_surface.get_height() + 20), pygame.SRCALPHA)
            toast_bg.fill(C_SPEECH_BG)
            
            toast_x = WIDTH // 2 - toast_bg.get_width() // 2
            toast_y = HEIGHT - 150  # Position near bottom
            
            screen.blit(toast_bg, (toast_x, toast_y))
            screen.blit(toast_surface, (toast_x + 20, toast_y + 10))

    textbox.draw(screen)

    # Draw buttons - send button disabled during response generation or when response box is visible
    send_enabled = not is_generating_response and response_delay_timer == 0 and not response_box.visible
    
    # Draw larger settings button with icon centered
    settings_button_rect = pygame.Rect(SETTING_BUTTON_X, SETTING_BUTTON_Y, SEND_BUTTON_WIDTH, TEXTBOX_HEIGHT)
    draw_icon_button(setting_icon, SETTING_BUTTON_X, SETTING_BUTTON_Y, SEND_BUTTON_WIDTH, TEXTBOX_HEIGHT)
    
    # Draw larger send button with icon centered
    send_button_rect = pygame.Rect(SEND_BUTTON_X, SEND_BUTTON_Y, SEND_BUTTON_WIDTH, TEXTBOX_HEIGHT)
    draw_icon_button(send_icon, SEND_BUTTON_X, SEND_BUTTON_Y, SEND_BUTTON_WIDTH, TEXTBOX_HEIGHT, enabled=send_enabled)

    settings_popup.draw(screen)

    pygame.display.update()
    clock.tick(30)  # Maintain 30 FPS for the UI
#!/usr/bin/env python3
import sys
import math
import time
import os
import select
import tty
import termios
import re

DELAY = float(sys.argv[1]) if len(sys.argv) > 1 else 0.04

CHARS = " .:-=+*%#@"

ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')

cache_path = os.path.expanduser("~/.cache/fetch.txt")
fetch_lines = []
if os.path.exists(cache_path):
    with open(cache_path, "r") as f:
        fetch_lines = [line.lstrip().rstrip('\n') for line in f.readlines()]

cached_frames = []

# config
ROWS = max(18, len(fetch_lines))
COLS = 50       
TEXT_COL = 58   

CENTER_X = COLS / 2
CENTER_Y = ROWS / 2

for frame_idx in range(TOTAL_FRAMES := 60):
    t = (frame_idx / TOTAL_FRAMES) * 2 * math.pi
    frame_buffer = []
    
    for y in range(ROWS):
        line_chars = []
        for x in range(COLS):
            dx = (x - CENTER_X) / (COLS / 2) # Normalized -1.0 to 1.0
            dy = (y - CENTER_Y) / (ROWS / 2) # Normalized -1.0 to 1.0
            
            distance = math.sqrt(dx*dx + dy*dy)
            
            angle = math.atan2(dy, dx)
            
            lake_boundary = 0.85 + math.cos(angle * 3 + t * 1) * 0.12
            
            if distance < lake_boundary:
                mask = 1.0 - (distance / lake_boundary) ** 2
            else:
                mask = 0.0

            if mask > 0:
                w1 = math.sin(x * 0.15 + t) * math.cos(y * 0.15 + t)
                w2 = math.sin(x * 0.3 - t * 2) * 0.5
                w3 = math.cos(y * 0.4 + t) * 0.3
                char_math_val = w1 + w2 + w3
                
                normalized_char = (char_math_val + 1.8) / 3.6
                
                final_char_val = normalized_char * mask
                final_char_val = max(0.0, min(0.99, final_char_val))
                char = CHARS[int(final_char_val * len(CHARS))]

                color_wave1 = math.sin(x * 0.1 + t * 1) 
                color_wave2 = math.cos(y * 0.15 - t * 2)
                normalized_color = (color_wave1 + color_wave2 + 2.0) / 4.0
                
                r = int(normalized_color * 180 * mask)
                g = int(((1.0 - normalized_color) * 150 + 50) * mask)
                b = int((math.sin(t) * 50 + 205) * mask)

                line_chars.append(f"\033[38;2;{r};{g};{b}m{char}\033[0m")
            else:
                line_chars.append(" ")
            
        anim_row = "".join(line_chars)
        
        if y < len(fetch_lines):
            visible_math_len = len(ansi_escape.sub('', anim_row))
            padding = " " * max(1, TEXT_COL - visible_math_len)
            frame_buffer.append(f"{anim_row}{padding}{fetch_lines[y]}")
        else:
            frame_buffer.append(anim_row)
            
    cached_frames.append("\n".join(frame_buffer))

os.environ["COLORTERM"] = "truecolor"

print("\033[?25l", end="") # Hide cursor
sys.stdout.flush()

old_settings = termios.tcgetattr(sys.stdin)

try:
    tty.setcbreak(sys.stdin.fileno())

    running = True
    while running:
        for frame in cached_frames:
            sys.stdout.write("\033[H" + frame)
            sys.stdout.flush()
            
            rlist, _, _ = select.select([sys.stdin], [], [], DELAY)
            if rlist:
                sys.stdin.read(1) # Consume keypress
                running = False
                break
                
except KeyboardInterrupt:
    pass
finally:
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
    print("\033[?25h", end="") # Show cursor
    
    print(f"\033[{ROWS + 1};1H") 
    sys.stdout.flush()

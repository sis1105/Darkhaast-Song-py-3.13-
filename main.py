import sys
import time
import shutil
import os

try:
    from pygame import mixer
    PYGAME_AVAILABLE = True
except ImportError:
    print("Note: pygame not installed. Install with: pip install pygame")
    PYGAME_AVAILABLE = False
    sys.exit(1)

AUDIO_FILE_PATH = "main.mp3"

word_sync_data = [
    ("Raahon", 0.42), ("mein", 1.22), ("mere", 1.80), ("saath", 2.58), ("chal", 3.38), ("tu", 3.92),
    ("Thaame", 4.74), ("mera", 5.56), ("haath", 6.94), ("chal", 7.68), ("tu", 8.20),
    ("Waqt", 9.04), ("jitna", 9.82), ("bhi", 11.16), ("ho", 11.72), ("haasil", 12.00),
    ("Saara", 13.32), ("mere", 14.14), ("naam", 15.46), ("kar", 16.30), ("tu", 16.78),   
    ("Waqt", 17.64), ("jitna", 18.40), ("bhi", 19.78), ("ho", 20.28), ("haasil", 20.56), 
    ("Saara", 21.85), ("mere", 22.65), ("naam", 24.03), ("kar", 24.79), ("tu", 25.33),
    ("Ki", 26.97), ("armaan", 27.93), ("hai", 29.13), ("yeh", 29.73),
    ("Guzaarish", 31.21), ("jaan", 32.61), ("hai", 33.41), ("yeh", 33.95),
    ("Tu", 36.59), ("meri", 36.87), ("baahon", 37.67), ("mein", 38.75), ("duniya", 39.01), ("bhula", 40.93), ("de", 41.43),
]

lines_structure = [
    {"words": [0, 1, 2, 3, 4, 5], "text": "Raahon mein mere saath chal tu"},
    {"words": [6, 7, 8, 9, 10], "text": "Thaame mera haath chal tu"},
    {"words": [11, 12, 13, 14, 15], "text": "Waqt jitna bhi ho haasil"},
    {"words": [16, 17, 18, 19, 20], "text": "Saara mere naam kar tu"},
    {"words": [21, 22, 23, 24, 25], "text": "Waqt jitna bhi ho haasil"},
    {"words": [26, 27, 28, 29, 30], "text": "Saara mere naam kar tu"},
    {"words": [31, 32, 33, 34], "text": "Ki armaan hai yeh"},
    {"words": [35, 36, 37, 38], "text": "Guzaarish jaan hai yeh"},
    {"words": [39, 40, 41, 42, 43], "text": "Tu meri baahon mein duniya..."},
    {"words": [44, 45], "text": "Bhula de"},
]

TOTAL_DURATION = 45  
MAX_VISIBLE_LINES = 4
TYPE_SPEED = 0.08  

EMOJI_CHARS = ["\U0001F3D4", "\U0001F327", "\u2728", "\U0001F4AB", "\U0001F3B6", "\U0001F319"]

CLEAR = "\033[2J\033[H"


def check_audio_file(filepath):
    """Check if audio file exists."""
    if not os.path.exists(filepath):
        print(f"\nError: Audio file not found: {filepath}")
        print("Please update AUDIO_FILE_PATH in the code.")
        return False
    return True


def init_audio(filepath):
    """Initialize and play audio file."""
    mixer.init()
    mixer.music.load(filepath)
    mixer.music.play()
    print(f"\nPlaying: {filepath}")
    time.sleep(0.1)  


def get_audio_time():
    """Get current playback position in seconds."""
    return mixer.music.get_pos() / 1000.0  


def render(visible_lines, elapsed):
    """Redraw the terminal frame."""
    cols = shutil.get_terminal_size((80, 24)).columns
    sys.stdout.write(CLEAR)

    header = "Darkhaast - Shivaay  [{:05.2f}s]  ♫".format(elapsed)
    sys.stdout.write(header.center(cols) + "\n")
    sys.stdout.write(("-" * min(cols, 50)).center(cols) + "\n\n")

    for i, line in enumerate(visible_lines):
        emoji = EMOJI_CHARS[i % len(EMOJI_CHARS)]
        display = "{0}  {1}  {0}".format(emoji, line)
        sys.stdout.write(display.center(cols) + "\n")

    sys.stdout.write("\n")

    bar_width = min(cols - 10, 50)
    filled = int(bar_width * min(1.0, elapsed / TOTAL_DURATION))
    bar = "#" * filled + "." * (bar_width - filled)
    sys.stdout.write("[{}]".format(bar).center(cols) + "\n")
    
    if mixer.music.get_busy():
        sys.stdout.write("\n" + " ♫ Playing...".center(cols))
    else:
        sys.stdout.write("\n" + " ⏹ Finished".center(cols))
    
    sys.stdout.flush()


def get_next_word_time(current_word_idx):
    """Get the timestamp of the next word."""
    if current_word_idx + 1 < len(word_sync_data):
        return word_sync_data[current_word_idx + 1][1]
    return word_sync_data[current_word_idx][1] + 2.0


def main():
    if not check_audio_file(AUDIO_FILE_PATH):
        sys.exit(1)
    
    init_audio(AUDIO_FILE_PATH)
    
    time.sleep(0.2)
    
    word_progress = {i: {"chars_typed": 0, "complete": False} for i in range(len(word_sync_data))}

    try:
        while True:
            elapsed = get_audio_time()
            
            if elapsed > TOTAL_DURATION + 2 or not mixer.music.get_busy():
                break

            for word_idx, (word_text, word_time) in enumerate(word_sync_data):
                if elapsed >= word_time:
                    next_word_time = get_next_word_time(word_idx)
                    type_duration = min(next_word_time - word_time - 0.05, len(word_text) * TYPE_SPEED)
                    type_duration = max(type_duration, 0.15)
                    
                    time_into_word = elapsed - word_time
                    progress = min(1.0, time_into_word / type_duration)
                    target_chars = int(progress * len(word_text))
                    
                    word_progress[word_idx]["chars_typed"] = max(word_progress[word_idx]["chars_typed"], target_chars)
                    
                    if word_progress[word_idx]["chars_typed"] >= len(word_text):
                        word_progress[word_idx]["complete"] = True
                        word_progress[word_idx]["chars_typed"] = len(word_text)

            visible_lines = []
            
            for line_idx, line_info in enumerate(lines_structure):
                line_word_indices = line_info["words"]
                first_word_time = word_sync_data[line_word_indices[0]][1]
                
                if elapsed >= first_word_time:
                    line_words_display = []
                    
                    for word_idx in line_word_indices:
                        word_text = word_sync_data[word_idx][0]
                        chars_typed = word_progress[word_idx]["chars_typed"]
                        
                        if chars_typed > 0:
                            displayed_word = word_text[:chars_typed]
                            line_words_display.append(displayed_word)
                    
                    if line_words_display:
                        visible_lines.append(" ".join(line_words_display))
            
            if len(visible_lines) > MAX_VISIBLE_LINES:
                visible_lines = visible_lines[-MAX_VISIBLE_LINES:]

            render(visible_lines, elapsed)
            time.sleep(0.02)  # ~50 fps

    except KeyboardInterrupt:
        mixer.music.stop()
        print("\n\nStopped.")
        return

    mixer.music.stop()
    print("\nDone.\n")


if __name__ == "__main__":
    main()
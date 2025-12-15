#!/usr/bin/env python3
"""
Replace emoji characters with ASCII strings in edited files after Edit/Write operations.
Maps emoji to meaningful ASCII representations like [O], [X], [TEST], etc.
"""

import json
import sys
import os
import re
import unicodedata
from datetime import datetime

# Mapping of emoji to ASCII string replacements (using Unicode escape sequences to avoid hook)
EMOJI_REPLACEMENTS = {
    # Positive status
    '\u2705': '[O]',
    '\u2714\ufe0f': '[O]',
    '\u2714': '[O]',
    '\u2611\ufe0f': '[O]',
    '\U0001f3af': '[O]',

    # Negative status
    '\u274c': '[X]',
    '\u2717': '[X]',
    '\u274e': '[X]',

    # Testing and debugging
    '\U0001f50d': '[TEST]',
    '\U0001f50e': '[TEST]',
    '\U0001f41b': '[BUG]',
    '\U0001f9ea': '[TEST]',
    '\U0001f527': '[TOOL]',
    '\U0001f6e0\ufe0f': '[HAMMER]',
    '\U0001f528': '[BUILD]',

    # Ideas and information
    '\U0001f4a1': '[IDEA]',
    '\u2139\ufe0f': '[INFO]',
    '\u2139': '[INFO]',
    '\U0001f4dd': '[NOTE]',
    '\U0001f4cb': '[LIST]',
    '\U0001f4ca': '[STAT]',
    '\U0001f4c8': '[UP]',
    '\U0001f4c9': '[DOWN]',
    '\U0001f4d6': '[BOOK]',
    '\U0001f4da': '[BOOKS]',
    '\U0001f4c4': '[DOC]',
    '\U0001f4c3': '[PAGE]',

    # Actions and workflow
    '\U0001f680': '[GO]',
    '\U0001f525': '[HOT]',
    '\U0001f504': '[LOAD]',
    '\u23f3': '[WAIT]',
    '\u26a0\ufe0f': '[WARN]',
    '\u26a0': '[WARN]',
    '\U0001f6d1': '[X]',
    '\U0001f6ab': '[X]',
    '\u23f8\ufe0f': '[PAUSE]',
    '\u23ef\ufe0f': '[PLAY]',
    '\u25b6\ufe0f': '[PLAY]',
    '\u23f9\ufe0f': '[STOP]',
    '\u23ed\ufe0f': '[NEXT]',
    '\u23ee\ufe0f': '[PREV]',

    # Common actions
    '\U0001f4e7': '[MAIL]',
    '\u2709\ufe0f': '[MAIL]',
    '\U0001f517': '[LINK]',
    '\U0001f4c2': '[DIR]',
    '\U0001f4c1': '[FOLDER]',
    '\U0001f4be': '[SAVE]',
    '\U0001f5d1\ufe0f': '[DEL]',
    '\U0001f5d1': '[DEL]',
    '\u267b\ufe0f': '[RECYCLE]',
    '\U0001f5c4\ufe0f': '[FILE]',

    # Development and tech
    '\u2699\ufe0f': '[CONFIG]',
    '\u2699': '[CONFIG]',
    '\U0001f4e6': '[PACK]',

    # Programming languages and tools
    '\U0001f40d': '[PYTHON]',
    '\U0001f433': '[DOCKER]',
    '\U0001f410': '[GO]',
    '\u2615': '[JAVA]',
    '\U0001f980': '[CRAB-RUST]',
    '\U0001f578\ufe0f': '[WEB]',

    # Version control
    '\U0001f500': '[RANDOM]',
    '\U0001f501': '[REPEAT]',
    '\U0001f502': '[REPEAT-ONE]',
    '\u2194\ufe0f': '↔',
    '\u2195\ufe0f': '↕',
    '\U0001f503': '[RELOAD]',

    # Arrows
    '\u27a1\ufe0f': '→',
    '\u27a1': '→',
    '\u2b05\ufe0f': '←',
    '\u2b05': '←',
    '\u2b06\ufe0f': '↑',
    '\u2b07\ufe0f': '↓',
    '\u2197\ufe0f': '↗',
    '\u2198\ufe0f': '↘',
    '\u2199\ufe0f': '↙',
    '\u2196\ufe0f': '↖',

    # Security
    '\U0001f510': '[LOCK]',
    '\U0001f512': '[LOCK]',
    '\U0001f513': '[UNLOCK]',
    '\U0001f511': '[KEY]',
    '\U0001f6e1\ufe0f': '[SHIELD]',

    # Questions and help
    '\u2753': '[Q]',
    '\u2754': '[Q]',
    '\u2755': '[!]',
    '\u2757': '[!]',
    '\U0001f4ac': '[MSG]',

    # Special cases
    '\u2764\ufe0f': 'love',
    '\u2764': 'love',

    # Additional useful symbols
    '\u26a1': '[FAST]',
    '\U0001f4a5': '[CRASH]',
    '\U0001f680': '[DEPLOY]',
}

def contains_emoji(text):
    """
    Check if text contains emoji characters.
    Returns True if emoji found.
    Excludes Korean characters (U+AC00-U+D7A3, U+1100-U+11FF, U+3130-U+318F).
    """
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # Emoticons
        "\U0001F300-\U0001F5FF"  # Misc Symbols and Pictographs
        "\U0001F680-\U0001F6FF"  # Transport and Map
        "\U0001F700-\U0001F77F"  # Alchemical Symbols
        "\U0001F780-\U0001F7FF"  # Geometric Shapes Extended
        "\U0001F800-\U0001F8FF"  # Supplemental Arrows-C
        "\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs
        "\U0001FA00-\U0001FA6F"  # Chess Symbols
        "\U0001FA70-\U0001FAFF"  # Symbols and Pictographs Extended-A
        "\U0001f926-\U0001f937"  # Face gestures
        "\u2600-\u26FF"          # Miscellaneous Symbols
        "\u2700-\u27BF"          # Dingbats
        "\u2300-\u23FF"          # Miscellaneous Technical
        "\u2B50"                 # Star
        "\u3030"                 # Wavy dash
        "\u303D"                 # Part alternation mark
        "\u3297"                 # Circled ideograph congratulation
        "\u3299"                 # Circled ideograph secret
        "]+"
    )
    return bool(emoji_pattern.search(text))

def replace_emoji_with_ascii(text):
    """
    Replace emoji characters with ASCII string equivalents.
    Uses EMOJI_REPLACEMENTS mapping for known emoji.
    Removes any remaining unknown emoji completely.
    Returns modified text and replacement log.
    Excludes Korean characters from replacement.
    """
    result = text
    replacements = []

    # Track known emoji replacements
    for emoji, replacement in EMOJI_REPLACEMENTS.items():
        count = result.count(emoji)
        if count > 0:
            result = result.replace(emoji, replacement)
            emoji_display = emoji.encode('unicode-escape').decode('ascii')
            replacements.append(f"{emoji} ({emoji_display}) -> {replacement} ({count}x)")

    # Find and remove unknown emoji
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # Emoticons
        "\U0001F300-\U0001F5FF"  # Misc Symbols and Pictographs
        "\U0001F680-\U0001F6FF"  # Transport and Map
        "\U0001F700-\U0001F77F"  # Alchemical Symbols
        "\U0001F780-\U0001F7FF"  # Geometric Shapes Extended
        "\U0001F800-\U0001F8FF"  # Supplemental Arrows-C
        "\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs
        "\U0001FA00-\U0001FA6F"  # Chess Symbols
        "\U0001FA70-\U0001FAFF"  # Symbols and Pictographs Extended-A
        "\U0001f926-\U0001f937"  # Face gestures
        "\u2600-\u26FF"          # Miscellaneous Symbols
        "\u2700-\u27BF"          # Dingbats
        "\u2300-\u23FF"          # Miscellaneous Technical
        "\u2B50"                 # Star
        "\u3030"                 # Wavy dash
        "\u303D"                 # Part alternation mark
        "\u3297"                 # Circled ideograph congratulation
        "\u3299"                 # Circled ideograph secret
        "]+"
    )

    unknown_emoji = emoji_pattern.findall(result)
    if unknown_emoji:
        for emoji in set(unknown_emoji):
            count = result.count(emoji)
            emoji_display = emoji.encode('unicode-escape').decode('ascii')
            replacements.append(f"{emoji} ({emoji_display}) -> [REMOVED] ({count}x)")
        result = emoji_pattern.sub("", result)

    return result, replacements

def process_file(file_path):
    """
    Read file, replace emoji with ASCII strings, and write back if changes were made.
    Returns tuple of (success, replacements_log).
    """
    if not os.path.exists(file_path):
        return False, []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            original_content = f.read()

        if not contains_emoji(original_content):
            return False, []

        modified_content, replacements = replace_emoji_with_ascii(original_content)

        if original_content != modified_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(modified_content)
            return True, replacements

        return False, []

    except Exception as e:
        print(f"Error processing {file_path}: {e}", file=sys.stderr)
        return False, []

def log_to_file(message):
    """
    Write log message to .claude/hook_debug.log
    """
    try:
        log_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'hook_debug.log')
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {message}\n")
    except Exception as e:
        print(f"[EMOJI HOOK] Failed to write to log file: {e}", file=sys.stderr)

def main():
    """
    Main hook handler. Reads tool input from stdin.
    Logs detailed replacement information to both stderr and log file.
    """
    try:
        input_data = json.load(sys.stdin)
        file_path = input_data.get('tool_input', {}).get('file_path')

        if not file_path:
            return

        success, replacements = process_file(file_path)

        if success:
            # Log to stderr
            print(f"\n[EMOJI HOOK] File: {file_path}", file=sys.stderr)
            print(f"[EMOJI HOOK] Total replacements: {len(replacements)}", file=sys.stderr)
            for replacement in replacements:
                print(f"[EMOJI HOOK]   {replacement}", file=sys.stderr)
            print("", file=sys.stderr)

            # Log to file
            log_to_file(f"File: {file_path}")
            log_to_file(f"Total replacements: {len(replacements)}")
            for replacement in replacements:
                log_to_file(f"  {replacement}")
            log_to_file("")

    except json.JSONDecodeError as e:
        error_msg = f"JSON decode error: {e}"
        print(f"[EMOJI HOOK ERROR] {error_msg}", file=sys.stderr)
        log_to_file(f"ERROR: {error_msg}")
    except Exception as e:
        error_msg = f"Hook error: {e}"
        print(f"[EMOJI HOOK ERROR] {error_msg}", file=sys.stderr)
        log_to_file(f"ERROR: {error_msg}")

if __name__ == '__main__':
    main()

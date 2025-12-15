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

# Mapping of emoji to ASCII string replacements (using Unicode escape sequences to avoid hook)
EMOJI_REPLACEMENTS = {
    # Check marks and status
    '\u2705': '[O]',
    '\u2714\ufe0f': '[O]',
    '\u2714': '[O]',
    '\u274c': '[X]',
    '\u2717': '[X]',
    '\u274e': '[X]',
    '\u2611\ufe0f': '[CHECKED]',
    '\u2610': '[UNCHECKED]',
    '\u2612': '[CHECKED-X]',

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
    '\U0001f6d1': '[STOP]',
    '\U0001f6ab': '[NO]',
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

    # Additional useful symbols
    '\u26a1': '[FAST]',
    '\U0001f4a5': '[CRASH]',
    '\U0001f680': '[DEPLOY]',
}

def contains_emoji(text):
    """
    Check if text contains emoji characters.
    Returns True if emoji found.
    """
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F700-\U0001F77F"
        "\U0001F780-\U0001F7FF"
        "\U0001F800-\U0001F8FF"
        "\U0001F900-\U0001F9FF"
        "\U0001FA00-\U0001FA6F"
        "\U0001FA70-\U0001FAFF"
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "\U0001f926-\U0001f937"
        "\U00010000-\U0010ffff"
        "\u2600-\u27BF"
        "\u2300-\u23FF"
        "]+"
    )
    return bool(emoji_pattern.search(text))

def replace_emoji_with_ascii(text):
    """
    Replace emoji characters with ASCII string equivalents.
    Uses EMOJI_REPLACEMENTS mapping for known emoji.
    Removes any remaining unknown emoji completely.
    Returns modified text.
    """
    result = text
    for emoji, replacement in EMOJI_REPLACEMENTS.items():
        result = result.replace(emoji, replacement)

    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F700-\U0001F77F"
        "\U0001F780-\U0001F7FF"
        "\U0001F800-\U0001F8FF"
        "\U0001F900-\U0001F9FF"
        "\U0001FA00-\U0001FA6F"
        "\U0001FA70-\U0001FAFF"
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "\U0001f926-\U0001f937"
        "\U00010000-\U0010ffff"
        "\u2600-\u27BF"
        "\u2300-\u23FF"
        "]+"
    )
    result = emoji_pattern.sub("", result)
    return result

def process_file(file_path):
    """
    Read file, replace emoji with ASCII strings, and write back if changes were made.
    """
    if not os.path.exists(file_path):
        return False

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            original_content = f.read()

        if not contains_emoji(original_content):
            return False

        modified_content = replace_emoji_with_ascii(original_content)

        if original_content != modified_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(modified_content)
            return True

        return False

    except Exception as e:
        print(f"Error processing {file_path}: {e}", file=sys.stderr)
        return False

def main():
    """
    Main hook handler. Reads tool input from stdin.
    """
    try:
        input_data = json.load(sys.stdin)
        file_path = input_data.get('tool_input', {}).get('file_path')

        if not file_path:
            return

        if process_file(file_path):
            print(f"Replaced emoji with ASCII strings in: {file_path}", file=sys.stderr)

    except json.JSONDecodeError as e:
        print(f"JSON decode error: {e}", file=sys.stderr)
    except Exception as e:
        print(f"Hook error: {e}", file=sys.stderr)

if __name__ == '__main__':
    main()

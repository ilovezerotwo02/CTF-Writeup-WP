# NepCTF 2025

## Misc

### NepBotEvent

```Python
import struct

KEY_MAP = {
    0: "", 1: "[ESC]", 2: "1", 3: "2", 4: "3", 5: "4", 6: "5", 7: "6", 8: "7", 9: "8", 10: "9", 11: "0", 12: "-",
    13: "=", 14: "[BACKSPACE]",
    15: "[TAB]", 16: "q", 17: "w", 18: "e", 19: "r", 20: "t", 21: "y", 22: "u", 23: "i", 24: "o", 25: "p", 26: "[",
    27: "]", 28: "[ENTER]",
    29: "[L_CTRL]", 30: "a", 31: "s", 32: "d", 33: "f", 34: "g", 35: "h", 36: "j", 37: "k", 38: "l", 39: ";", 40: "'",
    41: "`",
    42: "[L_SHIFT]", 43: "\\", 44: "z", 45: "x", 46: "c", 47: "v", 48: "b", 49: "n", 50: "m", 51: ",", 52: ".", 53: "/",
    54: "[R_SHIFT]",
    55: "*", 56: "[L_ALT]", 57: " ", 58: "[CAPSLOCK]"
}

SHIFT_MAP = {
    "1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^", "7": "&", "8": "*", "9": "(", "0": ")",
    "q": "Q", "w": "W", "e": "E", "r": "R", "t": "T", "y": "Y", "u": "U", "i": "I", "o": "O", "p": "P",
    "a": "A", "s": "S", "d": "D", "f": "F", "g": "G", "h": "H", "j": "J", "k": "K", "l": "L",
    "z": "Z", "x": "X", "c": "C", "v": "V", "b": "B", "n": "N", "m": "M",
    "`": "~", "-": "_", "=": "+", "[": "{", "]": "}", "\\": "|", ";": ":", "'": "\"", ",": "<", ".": ">", "/": "?"
}


def parse_keylogger_data_on_release_debug(filepath):
    try:
        with open(filepath, 'rb') as f:
            data = f.read()
    except FileNotFoundError:
        print(f"Error: File '{filepath}' not found.")
        return ""

    result = []
    shift_pressed = False
    processed_count = 0

    for i in range(0, len(data), 16):
        chunk = data[i:i + 16]
        if len(chunk) < 16:
            continue

        try:
            tv_sec, tv_usec, event_type, event_code, event_value = struct.unpack('<LLHHi', chunk)
        except struct.error as e:
            print(f"解析错误 at offset {i}: {e}")
            continue

        # 只处理键盘事件
        if event_type == 1:  # EV_KEY
            # 更新SHIFT键状态
            if event_code in [42, 54]:  # L_SHIFT or R_SHIFT
                if event_value == 1:  # 按下
                    shift_pressed = True
                elif event_value == 0:  # 释放
                    shift_pressed = False

            # 只在按键释放时记录字符
            if event_value == 0:  # Key Release
                char = KEY_MAP.get(event_code, f'[UNKNOWN_{event_code}]')

                # 处理字符转换
                if not char.startswith('['):
                    if shift_pressed:
                        output_char = SHIFT_MAP.get(char, char.upper())
                    else:
                        output_char = char
                else:
                    output_char = char

                # 处理特殊键
                if output_char == '[BACKSPACE]':
                    if result:
                        result.pop()
                elif output_char == '[ENTER]':
                    result.append('\n')
                elif output_char == ' ':
                    result.append(' ')
                elif not output_char.startswith('['):
                    result.append(output_char)

                processed_count += 1

                # 调试：每处理100个字符显示一次
                if processed_count % 100 == 0:
                    print(f"已处理 {processed_count} 个字符，当前结果长度: {len(result)}")

    print(f"总共处理了 {processed_count} 个按键事件")
    return "".join(result)


# 运行调试版本
log_file = 'NepBot_keylogger'
keystrokes = parse_keylogger_data_on_release_debug(log_file)

print("\n--- 提取的键盘输入 ---")
print(repr(keystrokes))  # 使用repr显示特殊字符
print("\n--- 可读格式 ---")
print(keystrokes)
```

得到

```Bash
woai
fconig
unmeuname-a
saux
 /tc/issue
pd
myl -uootpoot
sw aabases;
uept-20250725-114514;
sw bes;
enjoy yurself
see u agan.
hkd by1eek
```

关键信息在`uept-20250725-114514;`这一行，模糊一下是`use pt-20250725-114514`数据库名猜测是




#!/usr/bin/env python3
"""Claude Code UserPromptSubmit hook：使用者每次送出訊息時，附上一段簡短提醒。

1.2.0 移除了 Stop hook（擋下回覆會讓使用者看到重複內容），回覆改成在寫之前提醒，不在寫完之後擋。
提醒只列最常沒做到的幾條；只在 outputStyle 還是 readable-zh-hant-tw 時附上。
環境變數 READABLE_ZH_HANT_TW_HOOK=off 可以整個關掉。
"""
import json
import os
import sys

NAME = "readable-zh-hant-tw"
REMINDER = ("回覆前提醒（readable-zh-hant-tw）：回覆只寫給使用者看的內容，不把規劃、規則或自我檢查寫進去。"
            "用台灣繁體中文回答，使用者用簡體或英文也一樣。"
            "預設短答：答案、要做的事和必要原因，通常 3 到 6 句；不補背景和沒問的選項。"
            "第一段只寫答案或做法，不重述使用者給的內容；整篇不寫「以下」「如下」「下面」。"
            "沒找到或看不到程式碼時，只在最後一句寫「沒找到 X，以上照一般做法寫」。結尾不提議幫忙。"
            "中文和英文、數字、程式碼之間空一格；每項一句的清單不加粗體標籤；"
            "寫「登出」「金鑰」「表示式」「虛擬機器」，不寫「註銷」「密鑰」「表達式」「虛擬機」。")


def style_on():
    claude = os.environ.get("READABLE_ZH_HANT_TW_CLAUDE_DIR") or os.path.expanduser("~/.claude")
    try:
        with open(os.path.join(claude, "settings.json"), encoding="utf-8") as fh:
            return json.load(fh).get("outputStyle") == NAME
    except (OSError, ValueError):
        return False


def main():
    if os.environ.get("READABLE_ZH_HANT_TW_HOOK", "").lower() in ("off", "0", "false"):
        return
    try:
        json.load(sys.stdin)
    except ValueError:
        pass
    if style_on():
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": REMINDER}},
                         ensure_ascii=False))


if __name__ == "__main__":
    main()

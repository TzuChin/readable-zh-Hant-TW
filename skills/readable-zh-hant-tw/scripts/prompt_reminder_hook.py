#!/usr/bin/env python3
"""Claude Code UserPromptSubmit hook：使用者每次送出訊息時，附上一段簡短提醒。

1.2.0 移除了 Stop hook（擋下回覆會讓使用者看到重複內容），回覆改成在寫之前提醒，不在寫完之後擋。
提醒只列最常沒做到的幾條；只在 outputStyle 還是 readable-zh-hant-tw 時附上。
1.5.0 起會看上一則回覆：太長，或把「顆」用在 commit、伺服器這類東西上、寫了中國用語，就在提醒後面多加一句，
請這一則改掉。只多一句、不擋回覆，所以畫面上不會出現重複內容。
環境變數 READABLE_ZH_HANT_TW_HOOK=off 可以整個關掉。
"""
import json
import os
import re
import sys

NAME = "readable-zh-hant-tw"
REMINDER = ("回覆前提醒（readable-zh-hant-tw）：回覆只寫給使用者看的內容，不把規劃、規則或自我檢查寫進去。"
            "用台灣繁體中文回答，使用者用簡體或英文也一樣。"
            "整則回覆寫短：程式碼以外 150 個中文字內、最多 5 句，只寫答案、使用者要做的事、不講會出事的提醒（一件都不省），"
            "像當面跟同事講話，不加小標；他要文件、摘要、清單、程式碼或說要詳細，才寫長和分小標。"
            "流程要三句以上才講得清楚就畫 SVG、WebP 或 PNG 圖，不用程式碼區塊畫文字圖。"
            "第一段只寫答案或做法，不重述使用者給的內容；整篇不寫「以下」「如下」「下面」。"
            "沒找到或看不到程式碼時，只在最後一句寫「沒找到 X，以上照一般做法寫」。結尾不提議幫忙。"
            "中文和英文、數字、程式碼之間空一格；每項一句的清單不加粗體標籤；"
            "寫「登出」「金鑰」「表示式」「虛擬機器」「一個 commit」「一台伺服器」，不寫「註銷」「密鑰」「表達式」「虛擬機」。")

MAX_ZH = 150      # 規則寫的上限
NAG_ZH = 250      # 超過這個數才多提醒一句：清單、必要的提醒會讓回覆稍微超過上限，留一點緩衝
TAIL = 512 * 1024   # 只讀對話紀錄最後這一段，紀錄可能有幾百 MB
WORD_LABELS = ("量詞", "中國用語", "黑話")   # check_style 的 hard 裡，只回報用詞這幾類：幾乎不會誤判，改法也明確
MAX_WORDS = 4


def style_on():
    claude = os.environ.get("READABLE_ZH_HANT_TW_CLAUDE_DIR") or os.path.expanduser("~/.claude")
    try:
        with open(os.path.join(claude, "settings.json"), encoding="utf-8") as fh:
            return json.load(fh).get("outputStyle") == NAME
    except (OSError, ValueError):
        return False


def last_reply(path):
    """對話紀錄裡上一回合最後的回覆。讀不到，或上一回合停在工具呼叫（被中斷），就回傳空字串。
    Claude Code 把一則訊息的每個 content block 各存一行，所以從檔尾往回找第一行助理的文字。"""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            fh.seek(max(0, fh.tell() - TAIL))
            lines = fh.read().decode("utf-8", "ignore").splitlines()
    except (OSError, TypeError):
        return ""
    for line in reversed(lines):
        if '"assistant"' not in line:
            continue
        try:
            d = json.loads(line)
            msg = d.get("message") or {}
            if d.get("type") != "assistant" or d.get("isSidechain") or msg.get("model") == "<synthetic>":
                continue
            content = msg.get("content")
            blocks = content if isinstance(content, list) else [{"type": "text", "text": content or ""}]
            if any(b.get("type") == "tool_use" for b in blocks):
                return ""
            text = "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()
        except (ValueError, AttributeError, TypeError):
            continue
        if text:
            return text
    return ""


def zh_len(text):
    """程式碼以外的中文字數。"""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return len(re.findall(r"[一-鿿]", re.sub(r"`[^`\n]*`", "", text)))


def feedback(reply):
    """上一則回覆太長或用詞不合規則時，多加的那一句；沒有問題就回傳空字串。"""
    if not reply:
        return ""
    parts = []
    n = zh_len(reply)
    if n > NAG_ZH:
        parts.append(f"上一則回覆有 {n} 個中文字，比 {MAX_ZH} 字的上限長：這一則除非使用者要的是文件、摘要、清單、程式碼或詳細解釋，"
                     "只寫答案、要做的事和不講會出事的提醒。")
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import check_style
        hard = check_style.check(reply)["hard"]
    except Exception:   # 檢查程式壞掉時，照樣送出基本的提醒
        hard = {}
    words = [w for label in WORD_LABELS for w in hard.get(label, {})][:MAX_WORDS]
    if words:
        parts.append("上一則回覆寫了" + "、".join(f"「{w}」" for w in words) + "，這一則起改掉。")
    return "".join(parts) + "不用道歉，也不要提到這段提醒。" if parts else ""


def main():
    if os.environ.get("READABLE_ZH_HANT_TW_HOOK", "").lower() in ("off", "0", "false"):
        return
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    if not style_on():
        return
    path = data.get("transcript_path") if isinstance(data, dict) else None
    context = REMINDER + (feedback(last_reply(path)) if path else "")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": context}},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()

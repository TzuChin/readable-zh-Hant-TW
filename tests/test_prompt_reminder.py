import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "skills" / "readable-zh-hant-tw" / "scripts" / "prompt_reminder_hook.py"
NAME = "readable-zh-hant-tw"


def entry(kind, block, sidechain=False, model="claude-opus-5-5"):
    """對話紀錄的一行：Claude Code 把一則訊息的每個 content block 各存一行。"""
    msg = {"role": kind, "content": [block]}
    if kind == "assistant":
        msg["model"] = model
    return json.dumps({"type": kind, "isSidechain": sidechain, "message": msg}, ensure_ascii=False)


def text(t, **kw):
    return entry("assistant", {"type": "text", "text": t}, **kw)


TOOL_USE = entry("assistant", {"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "ls"}})
TOOL_RESULT = entry("user", {"type": "tool_result", "tool_use_id": "t1", "content": "ok"})
USER = json.dumps({"type": "user", "message": {"role": "user", "content": "幫我看一下"}}, ensure_ascii=False)


class ReminderHookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.claude = Path(self.tmp.name) / "claude"
        self.claude.mkdir()
        (self.claude / "settings.json").write_text(json.dumps({"outputStyle": NAME}), encoding="utf-8")

    def run_hook(self, lines=None, env=None, payload=None):
        data = {"hook_event_name": "UserPromptSubmit", "prompt": "繼續"}
        if lines is not None:
            path = Path(self.tmp.name) / "session.jsonl"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            data["transcript_path"] = str(path)
        data.update(payload or {})
        full_env = {**os.environ, "READABLE_ZH_HANT_TW_CLAUDE_DIR": str(self.claude), **(env or {})}
        full_env.pop("READABLE_ZH_HANT_TW_HOOK", None) if not env else None
        out = subprocess.run([sys.executable, "-I", str(HOOK)], input=json.dumps(data, ensure_ascii=False),
                             capture_output=True, text=True, env=full_env, check=True).stdout
        if not out.strip():
            return None
        o = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(o["hookEventName"], "UserPromptSubmit")
        return o["additionalContext"]

    def test_static_reminder_without_transcript(self):
        ctx = self.run_hook()
        self.assertTrue(ctx.startswith("回覆前提醒（readable-zh-hant-tw）：回覆只寫給使用者看的台灣繁體中文內容"))
        self.assertIn("150 個中文字", ctx)
        self.assertIn("SVG、WebP 或 PNG", ctx)
        self.assertIn("不用程式碼區塊畫文字圖", ctx)
        self.assertNotIn("上一則", ctx)

    def test_missing_transcript_file_is_ignored(self):
        ctx = self.run_hook(payload={"transcript_path": str(Path(self.tmp.name) / "nope.jsonl")})
        self.assertNotIn("上一則", ctx)

    def test_short_clean_reply_adds_nothing(self):
        ctx = self.run_hook([USER, text("可以，現在就能改。改完跑 `npm test` 確認。")])
        self.assertNotIn("上一則", ctx)

    def test_long_reply_gets_length_feedback(self):
        ctx = self.run_hook([USER, text("這是超過兩百字的長回覆內容，講了很多背景細節卻沒有縮短。" * 9)])   # 234 字、9 句
        self.assertIn("234 個中文字", ctx)
        self.assertIn("9 句", ctx)
        self.assertIn("不要提到這段提醒", ctx)

    def test_long_reply_within_sentence_slack_gets_length_only_feedback(self):
        sent = "這裡把每個步驟的背景理由和歷史脈絡都完整攤開來寫進一般問答裡，讓整則回覆明顯太長。"   # 39 字
        ctx = self.run_hook([USER, text(sent * 6)])   # 234 字、6 句
        self.assertIn("上一則回覆有 234 個中文字，比 150 字的上限長", ctx)
        self.assertNotIn("句，超過", ctx)

    def test_too_many_sentences_gets_feedback(self):
        ctx = self.run_hook([USER, text("第一步改好。第二步測完。第三步打包。第四步部署。第五步驗收。第六步通知。第七步紀錄。第八步歸檔。第九步收尾。")])   # 45 字、9 句
        self.assertIn("上一則回覆有 9 句", ctx)
        self.assertIn("精簡到 5 句以內", ctx)

    def test_code_block_text_diagram_gets_feedback(self):
        ctx = self.run_hook([USER, text("流程很單純。\n\n```\n瀏覽器\n  ↓\n伺服器\n```")])
        self.assertIn("程式碼區塊裡畫了純文字圖", ctx)
        self.assertIn("SVG、WebP 或 PNG", ctx)

    def test_reply_within_slack_is_not_nagged(self):
        # 180 個中文字、5 句：超過 150 字但在 200 字與 8 句緩衝內
        sent = "這裡說明改動範圍與需要注意的部署順序，避免正式環境在換版過程發生中斷。"   # 36 字
        ctx = self.run_hook([USER, text(sent * 5)])
        self.assertNotIn("上一則", ctx)

    def test_ke_with_backticks_and_bare_this_ke_get_feedback(self):
        ctx = self.run_hook([USER, text("另起一顆 `MySQL`，這顆先別動。")])
        self.assertIn("顆 MySQL（改個）", ctx)
        self.assertIn("這顆", ctx)

    def test_code_is_not_counted(self):
        ctx = self.run_hook([USER, text("改好了。\n\n```python\n" + "# 這是程式碼裡的中文註解\n" * 60 + "```\n\n跑 `測試指令` 確認。")])
        self.assertNotIn("上一則", ctx)

    def test_ke_on_commit_gets_wording_feedback(self):
        ctx = self.run_hook([USER, text("上游多了兩顆 commit，已經 rebase 好了。")])
        self.assertIn("上一則回覆寫了「顆 commit（改個）」", ctx)

    def test_prc_term_gets_wording_feedback(self):
        ctx = self.run_hook([USER, text("記得把密鑰放進環境變數。")])
        self.assertIn("密鑰（改金鑰）", ctx)

    def test_ke_on_button_is_fine(self):
        ctx = self.run_hook([USER, text("右上角加一顆「完成」按鈕就好。")])
        self.assertNotIn("上一則", ctx)

    def test_reads_the_last_reply_only(self):
        ctx = self.run_hook([USER, text("上游多了兩顆 commit。"), USER, text("改好了，跑 `npm test` 確認。")])
        self.assertNotIn("上一則", ctx)

    def test_text_before_a_tool_call_is_not_the_reply(self):
        """上一回合停在工具呼叫（被中斷）：前面的旁白不是回覆，不評。"""
        ctx = self.run_hook([USER, text("我先看一下這兩顆 commit。"), TOOL_USE, TOOL_RESULT])
        self.assertNotIn("上一則", ctx)

    def test_subagent_and_synthetic_messages_are_skipped(self):
        ctx = self.run_hook([USER, text("改好了。"), text("子代理說有兩顆 commit。", sidechain=True),
                             text("兩顆 commit 的錯誤訊息", model="<synthetic>")])
        self.assertNotIn("上一則", ctx)

    def test_broken_lines_do_not_crash(self):
        ctx = self.run_hook(["{not json", "", text("上游多了兩顆 commit。"), '{"type": "assistant", "message": null}'])
        self.assertIn("顆 commit（改個）", ctx)

    def test_silent_when_output_style_is_something_else(self):
        (self.claude / "settings.json").write_text(json.dumps({"outputStyle": "default"}), encoding="utf-8")
        self.assertIsNone(self.run_hook([USER, text("上游多了兩顆 commit。")]))

    def test_off_switch(self):
        self.assertIsNone(self.run_hook([USER, text("上游多了兩顆 commit。")], env={"READABLE_ZH_HANT_TW_HOOK": "off"}))


if __name__ == "__main__":
    unittest.main()

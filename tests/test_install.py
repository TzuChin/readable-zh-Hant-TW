import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "readable-zh-hant-tw" / "scripts" / "install.py"


class PrintAgentsTest(unittest.TestCase):
    def test_no_claude_code_hook_instructions(self):
        out = subprocess.run([sys.executable, "-I", str(SCRIPT), "--print-agents"],
                             capture_output=True, text=True, check=True).stdout
        # 第一段的 "hook feedback" 是一般說明（工具輸出是英文時也用中文回覆），其他提到 hook 的句子只有 Claude Code 才有
        lines = [line for line in out.splitlines() if "hook" in line.lower() and "hook feedback" not in line]
        self.assertEqual(lines, [])


class GlobalRulesTest(unittest.TestCase):
    """全域套用時 reference 檔讀不到，所以畫圖的規則要直接放進 output style。"""

    @classmethod
    def setUpClass(cls):
        out = subprocess.run([sys.executable, "-I", str(SCRIPT), "--print"],
                             capture_output=True, text=True, check=True).stdout
        cls.style, cls.core = out.split("\n=====\n\n", 1)

    def test_output_style_has_diagram_rules(self):
        self.assertIn("\n## Diagrams\n", self.style)
        self.assertIn("SVG, WebP, PNG", self.style)
        self.assertNotIn("**Small text diagram**", self.style)
        self.assertIn("Never", self.style)
        self.assertIn("inside code blocks", self.style)

    def test_no_pointer_to_reference_file(self):
        # 「見 references/diagram.md」在全域規則裡要改成指到同一份檔案的章節
        self.assertNotIn("references/diagram.md", self.style)
        self.assertIn('"Diagrams" below', self.style)

    def test_short_reply_rule_reaches_subagents(self):
        # core.md 會被 subagent 讀到：寫短的規則在裡面，交給呼叫者的回報不受限也要在裡面
        self.assertIn("整則回覆寫短", self.core)
        self.assertIn("a subagent's report to its caller", self.core)


if __name__ == "__main__":
    unittest.main()

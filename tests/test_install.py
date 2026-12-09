import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "readable-zh-hant-tw" / "scripts" / "install.py"


class PrintAgentsTest(unittest.TestCase):
    def test_no_claude_code_hook_instructions(self):
        out = subprocess.run([sys.executable, "-I", str(SCRIPT), "--print-agents"],
                             capture_output=True, text=True, check=True).stdout
        # 給非 Claude 工具的規則不能包含 Claude Code 專用的 hook 說明
        lines = [line for line in out.splitlines() if "hook" in line.lower() and "hook feedback" not in line]
        self.assertEqual(lines, [])


class CliSafetyAndSyncTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.claude = Path(self.tmp.name) / "claude"
        self.env = {**os.environ, "READABLE_ZH_HANT_TW_CLAUDE_DIR": str(self.claude)}

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args],
                              capture_output=True, text=True, env=self.env)

    def test_help_does_not_install(self):
        for flag in ("--help", "-h"):
            with self.subTest(flag=flag):
                p = self.run_cli(flag)
                self.assertEqual(p.returncode, 0)
                self.assertIn("用法：", p.stdout)
                self.assertFalse(self.claude.exists())

    def test_unknown_flag_fails_without_installing(self):
        for flag in ("--bogus", "--uninstal", "extra"):
            with self.subTest(flag=flag):
                p = self.run_cli(flag)
                self.assertEqual(p.returncode, 2)
                self.assertIn("不認得的參數", p.stderr)
                self.assertFalse(self.claude.exists())

    def test_install_generates_agents_md_matching_print_agents(self):
        p = self.run_cli()
        self.assertEqual(p.returncode, 0, p.stderr)
        agents_file = self.claude / "readable-zh-hant-tw" / "agents.md"
        self.assertTrue(agents_file.exists())
        printed = self.run_cli("--print-agents").stdout
        self.assertEqual(agents_file.read_text(encoding="utf-8"), printed)

    def test_update_agents_preserves_existing_and_does_not_mutate_symlink_target(self):
        src = Path(self.tmp.name) / "shared.md"
        src.write_text("# 共用規則\n\n原本的內容。\n", encoding="utf-8")
        dst = Path(self.tmp.name) / "codex-agents.md"
        dst.symlink_to(src)

        p = self.run_cli("--update-agents", str(dst))
        self.assertEqual(p.returncode, 0, p.stderr)
        # 來源檔不能被改寫
        self.assertEqual(src.read_text(encoding="utf-8"), "# 共用規則\n\n原本的內容。\n")
        # 目標檔換成實體檔，同時包含規則區段與原本內容
        self.assertFalse(dst.is_symlink())
        content = dst.read_text(encoding="utf-8")
        self.assertIn("<!-- readable-zh-hant-tw -->", content)
        self.assertIn("## Conversation rules", content)
        self.assertIn("原本的內容。", content)

        # 重跑一次只更新區段，不重複貼兩份
        p2 = self.run_cli("--update-agents", str(dst))
        self.assertEqual(p2.returncode, 0, p2.stderr)
        content2 = dst.read_text(encoding="utf-8")
        self.assertEqual(content2.count("<!-- readable-zh-hant-tw -->"), 1)
        self.assertEqual(content2.count("原本的內容。"), 1)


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

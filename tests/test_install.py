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


if __name__ == "__main__":
    unittest.main()

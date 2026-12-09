import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "readable-zh-hant-tw" / "scripts"))
import check_style  # noqa: E402


def measure_words(text):
    """回傳 (hard 裡的量詞, soft 裡的量詞)，各是 {標籤: [行號]}。"""
    r = check_style.check(text)
    return r["hard"].get("量詞", {}), r["soft"].get("量詞（看情境）", {})


class MeasureWordKeTest(unittest.TestCase):
    """「顆」拿來數伺服器、容器、commit：2026-12 的對話紀錄裡最常見的自創口語。"""

    def test_software_nouns_are_hard(self):
        for text, label in [
            ("上游多了兩顆 commit。", "顆 commit（改個）"),
            ("同一顆 commit 有兩個 tag。", "顆 commit（改個）"),
            ("那顆新 commit 要先看。", "顆 commit（改個）"),
            ("另起一顆專用的 MySQL。", "顆 MySQL（改個）"),
            ("已經建過一顆 amd64 映像。", "顆映像（改個）"),
            ("它沒有重建整顆映像。", "顆映像（改個）"),
            ("備一顆 1.1.10 容器。", "顆容器（改個）"),
            ("這顆 server 掛了。", "顆 server（改台）"),
            ("staging 只有一顆伺服器。", "顆伺服器（改台）"),
            ("後面還有三顆 pod。", "顆 pod（改個）"),
            ("開兩顆 VM 來測。", "顆 VM（改台）"),
            ("這顆 endpoint 回 500。", "顆 endpoint（改個）"),
            ("剛建了一顆 table。", "顆 table（改個）"),
            ("這顆 migration 還沒跑。", "顆 migration（改個）"),
            ("這顆 token 過期了。", "顆 token（改個）"),
            ("我們換了一顆元件。", "顆元件（改個）"),
            ("這顆設定檔沒更新。", "顆設定檔（改個）"),
            ("這顆欄位是 nullable。", "顆欄位（改個）"),
            ("另起一顆 `MySQL`。", "顆 MySQL（改個）"),
            ("推了兩顆 `commit` 上去。", "顆 commit（改個）"),
            ("重啟這顆 `pod`。", "顆 pod（改個）"),
            ("開兩顆 `VM` 來測。", "顆 VM（改台）"),
            ("這顆 `portal-api` 容器掛了。", "顆容器（改個）"),
        ]:
            with self.subTest(text=text):
                hard, soft = measure_words(text)
                self.assertEqual(list(hard), [label])
                self.assertEqual(soft, {})

    def test_round_things_and_parts_pass(self):
        for text in [
            "右上角有一顆「完成」按鈕。",
            "報告最底下再放一顆大的主要按鈕。",
            "便利貼右上角加一顆釘選按鈕。",
            "這台機器有 4 顆 CPU。",
            "每顆核心開一個行程。",
            "同時用 2.4 到 2.8 顆核心。",
            "GitHub 上約 7,300 顆星。",
            "換兩顆硬碟。",
            "圖上有 70 顆微粒。",
            "那顆旋鈕轉不動。",
            "這顆 `api-submit` 按鈕沒反應。",
            "這顆 `CPU` 溫度偏高。",
        ]:
            with self.subTest(text=text):
                self.assertEqual(measure_words(text), ({}, {}))

    def test_bare_ke_is_soft(self):
        """後面沒有名詞，看不出在數什麼：只提醒，不擋。"""
        for text in ["上游又多了 7 顆，再 rebase 一次。", "三顆都重放好了。", "畫面上有 6 顆方塊。"]:
            with self.subTest(text=text):
                hard, soft = measure_words(text)
                self.assertEqual(hard, {})
                self.assertEqual(len(soft), 1)

    def test_this_one_that_one_stay_hard_unless_a_button(self):
        hard, _ = measure_words("重開那一顆之前先通知團隊。")
        self.assertEqual(list(hard), ["那一顆"])
        hard, _ = measure_words("這一顆要先備份。")
        self.assertEqual(list(hard), ["這一顆"])
        hard, _ = measure_words("這顆先別動。")
        self.assertEqual(list(hard), ["這顆"])
        hard, _ = measure_words("那顆還沒重開。")
        self.assertEqual(list(hard), ["那顆"])
        self.assertEqual(measure_words("右上角那一顆按鈕很多人沒注意到。"), ({}, {}))
        self.assertEqual(measure_words("這顆按鈕很清楚。"), ({}, {}))

    def test_granularity_word_is_not_a_measure_word(self):
        hard, soft = measure_words("這份報告的顆粒太粗。")
        self.assertEqual((hard, soft), ({}, {}))

    def test_quoted_and_code_are_skipped(self):
        self.assertEqual(measure_words("規則說不寫「兩顆 commit」。"), ({}, {}))
        self.assertEqual(measure_words("規則說不寫 `兩顆 commit` 這種詞。"), ({}, {}))
        self.assertEqual(measure_words("```\n兩顆 commit\n```\n改好了。"), ({}, {}))

    def test_code_block_diagrams_detected(self):
        self.assertTrue(check_style.code_block_diagrams("先看流程：\n\n```\nA\n  ↓\nB\n```\n"))
        self.assertTrue(check_style.code_block_diagrams("```text\n登入 → 換 token\n```\n"))
        self.assertTrue(check_style.code_block_diagrams("```\n┌──┐\n│A │\n└──┘\n```\n"))
        # 真正程式碼與引用裡的範例不算
        self.assertEqual(check_style.code_block_diagrams("```bash\ngit rev-list --count @{u}...HEAD\n```\n"), [])
        self.assertEqual(check_style.code_block_diagrams("```python\nx = a -> b\n```\n"), [])
        self.assertEqual(check_style.code_block_diagrams("> ```\n> A\n>   ↓\n> B\n> ```\n"), [])

    def test_line_numbers(self):
        hard, _ = measure_words("第一行沒事。\n\n上游多了兩顆 commit。\n")
        self.assertEqual(hard, {"顆 commit（改個）": [3]})

    def test_counts_as_failure(self):
        r = check_style.check("上游多了兩顆 commit。")
        self.assertTrue(r["fail"])
        self.assertEqual(r["hard_count"], 1)


class ExistingChecksStillWork(unittest.TestCase):
    def test_readme_example(self):
        text = ("# 部署說明\n\n好問題！以下是部署的步驟——請依序進行操作。\n\n"
                "透過這個腳本，我們可以賦能團隊，打造無縫的部署閉環。部署前請先確認用戶的密鑰已經設定好，默認會讀取 `.env`。\n")
        r = check_style.check(text)
        self.assertEqual(r["hard_count"], 9)
        self.assertEqual(r["soft_count"], 5)
        self.assertNotIn("量詞", r["hard"])

    def test_clean_reply_has_no_hard(self):
        r = check_style.check("可以，現在就能改。改完跑 `npm test` 確認。")
        self.assertFalse(r["fail"])


if __name__ == "__main__":
    unittest.main()

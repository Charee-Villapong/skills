"""start_gate.py の仕様テスト（Issue #144）。

- 正常系: 定期要約の例外カテゴリ（英語スカウト要約）の定期実行は
  指示なしでも開始できる。本人の指示があれば開始できる
- 異常系: 対象外カテゴリで通知のみ・指示なしは停止する。
  定期実行でも対象外カテゴリは停止する（自動実行の範囲を広げない）

実行方法:
    python3 -m pytest test_start_gate.py -v
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from start_gate import StartGate  # noqa: E402

SCRIPT = Path(__file__).resolve().parent / "start_gate.py"


class TestStartGate:
    def test_periodic_summary_category_allowed_without_instruction(self):
        result = StartGate().validate(
            {
                "trigger": "periodic",
                "category": "english_scout_summary",
                "has_instruction": False,
            }
        )
        assert result["allowed"] is True

    def test_instruction_allowed_for_any_category(self):
        result = StartGate().validate(
            {
                "trigger": "notification",
                "category": "scout_reply",
                "has_instruction": True,
            }
        )
        assert result["allowed"] is True

    def test_notification_without_instruction_stops(self):
        result = StartGate().validate(
            {
                "trigger": "notification",
                "category": "scout_reply",
                "has_instruction": False,
            }
        )
        assert result["allowed"] is False

    def test_periodic_outside_exception_category_stops(self):
        result = StartGate().validate(
            {
                "trigger": "periodic",
                "category": "scout_reply",
                "has_instruction": False,
            }
        )
        assert result["allowed"] is False

    def test_cli_exit_codes(self):
        ok = subprocess.run(
            [sys.executable, str(SCRIPT), "-"],
            input=json.dumps(
                {
                    "trigger": "periodic",
                    "category": "english_scout_summary",
                    "has_instruction": False,
                }
            ),
            capture_output=True,
            text=True,
        )
        assert ok.returncode == 0
        assert json.loads(ok.stdout)["allowed"] is True

        ng = subprocess.run(
            [sys.executable, str(SCRIPT), "-"],
            input=json.dumps(
                {
                    "trigger": "notification",
                    "category": "scout_reply",
                    "has_instruction": False,
                }
            ),
            capture_output=True,
            text=True,
        )
        assert ng.returncode == 1
        assert json.loads(ng.stdout)["allowed"] is False

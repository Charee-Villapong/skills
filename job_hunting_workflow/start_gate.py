#!/usr/bin/env python3
"""
start_gate.py - スカウト対応の処理開始可否ゲート。

スキル job_hunting_workflow の「大原則」節の判定をコード化したもの。
指示待ちが原則で、自動実行が許されるのは明示された定期要約の例外
（英語スカウト要約の専用 cron）だけ。自動実行の範囲は広げない。

開始できるのは次のどちらかだけ。
- 本人の指示がある（trigger / category を問わない）
- 定期実行（trigger="periodic"）で、対象カテゴリが定期要約の例外
  PERIODIC_SUMMARY_CATEGORIES に含まれる

それ以外（通知のみ・指示なし・対象外カテゴリ等）は開始せず停止する。

使い方
  python3 start_gate.py gate.json

入力 JSON:
  {"trigger": "periodic" | "notification" | "instruction",
   "category": "english_scout_summary" 等の対象カテゴリ,
   "has_instruction": 本人の指示があるか（bool）}

出力は {"allowed": bool, "reason": str} で、開始可なら終了コード 0、
停止なら 1 を返す。
"""

import argparse
import json
import sys
from pathlib import Path

# 明示された定期要約の例外カテゴリ。これ以外へ自動実行を広げない。
PERIODIC_SUMMARY_CATEGORIES = ("english_scout_summary",)


class StartGate:
    """処理開始の可否を判定するゲート。"""

    def __init__(self, periodic_categories=PERIODIC_SUMMARY_CATEGORIES):
        self.periodic_categories = tuple(periodic_categories)

    def validate(self, payload):
        """入力 dict を判定し、{"allowed", "reason"} を返す。"""
        if payload.get("has_instruction"):
            return {"allowed": True, "reason": "本人の指示があるため開始できる"}
        if (
            payload.get("trigger") == "periodic"
            and payload.get("category") in self.periodic_categories
        ):
            return {
                "allowed": True,
                "reason": "明示された定期要約の例外カテゴリのため開始できる",
            }
        return {
            "allowed": False,
            "reason": (
                "指示待ち原則により開始しない"
                "（本人の指示がなく、定期要約の例外にも当たらない）"
            ),
        }


def main(argv=None):
    parser = argparse.ArgumentParser(description="処理開始可否ゲート。")
    parser.add_argument("input", help="入力 JSON ファイル（- で標準入力）")
    args = parser.parse_args(argv)

    if args.input == "-":
        payload = json.loads(sys.stdin.read())
    else:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))

    result = StartGate().validate(payload)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["allowed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""기존 HWPX 양식의 지정 문구를 서식 보존 방식으로 치환한다."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from hwpx.document import HwpxDocument


def fill(template: Path, replacements_file: Path, output: Path) -> int:
    replacements = json.loads(replacements_file.read_text(encoding="utf-8"))
    if not isinstance(replacements, dict):
        raise ValueError("치환표는 문자열 키와 값으로 이루어진 JSON 객체여야 합니다.")

    document = HwpxDocument.open(template)
    changed = 0
    for source, target in replacements.items():
        if not isinstance(source, str) or not isinstance(target, str):
            raise ValueError("치환표의 키와 값은 모두 문자열이어야 합니다.")
        changed += document.replace_text_in_runs(source, target)

    report = document.validate()
    if not report.ok:
        raise ValueError("치환 뒤 HWPX 문서 검증에 실패했습니다.")
    document.save_to_path(output)
    return changed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HWPX 양식의 지정 문구를 치환합니다.")
    parser.add_argument("template", type=Path, help="원본 HWPX 양식")
    parser.add_argument("replacements", type=Path, help="치환표 JSON")
    parser.add_argument("output", type=Path, help="출력 HWPX 경로")
    arguments = parser.parse_args()
    print(f"{fill(arguments.template, arguments.replacements, arguments.output)}곳을 치환했습니다.")

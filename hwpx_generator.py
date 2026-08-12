#!/usr/bin/env python3
"""마크다운 텍스트를 최소 구성 HWPX 문서로 출력한다."""

from __future__ import annotations

import argparse
import html
import zipfile
from pathlib import Path


MIMETYPE = "application/hwp+zip"
CONTAINER = """<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<container version=\"1.0\" xmlns=\"urn:oasis:names:tc:opendocument:xmlns:container\">
  <rootfiles><rootfile full-path=\"Contents/content.hpf\" media-type=\"application/oebps-package+xml\"/></rootfiles>
</container>"""

CONTENT_HPF = """<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<opf:package xmlns:opf=\"http://www.idpf.org/2007/opf/\" version=\"2.0\" unique-identifier=\"uid\">
  <opf:metadata xmlns:dc=\"http://purl.org/dc/elements/1.1/\"><dc:title>자동 생성 문서</dc:title><dc:identifier id=\"uid\">qnbang-hwpx</dc:identifier></opf:metadata>
  <opf:manifest><opf:item id=\"header\" href=\"header.xml\" media-type=\"application/xml\"/><opf:item id=\"section0\" href=\"section0.xml\" media-type=\"application/xml\"/></opf:manifest>
  <opf:spine><opf:itemref idref=\"section0\" linear=\"yes\"/></opf:spine>
</opf:package>"""

HEADER = """<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<hh:head xmlns:hh=\"http://www.hancom.co.kr/hwpml/2011/head\" xmlns:hc=\"http://www.hancom.co.kr/hwpml/2011/core\" version=\"1.0\">
  <hh:refList><hh:fontfaces/><hh:borderFills/><hh:charProperties><hh:charPr id=\"0\"/></hh:charProperties><hh:tabProperties/><hh:numberings/><hh:bullets/><hh:paraProperties><hh:paraPr id=\"0\" align=\"JUSTIFY\"/></hh:paraProperties><hh:styles><hh:style id=\"0\" type=\"PARA\" name=\"바탕글\" langID=\"1042\" paraPrIDRef=\"0\" charPrIDRef=\"0\" nextStyleIDRef=\"0\"/></hh:styles></hh:refList>
</hh:head>"""


def paragraph(text: str, index: int) -> str:
    safe = html.escape(text, quote=False)
    return f'<hp:p id="{index}" paraPrIDRef="0" styleIDRef="0"><hp:run charPrIDRef="0"><hp:t>{safe}</hp:t></hp:run></hp:p>'


def section(text: str) -> str:
    paragraphs = [line.strip().lstrip("#").strip() for line in text.splitlines() if line.strip()]
    body = "\n".join(paragraph(line, number) for number, line in enumerate(paragraphs))
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<hp:section xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph" xmlns:hc="http://www.hancom.co.kr/hwpml/2011/core">
{body}
</hp:section>'''


def build(source: Path, destination: Path) -> None:
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("mimetype", MIMETYPE, compress_type=zipfile.ZIP_STORED)
        archive.writestr("META-INF/container.xml", CONTAINER)
        archive.writestr("Contents/content.hpf", CONTENT_HPF)
        archive.writestr("Contents/header.xml", HEADER)
        archive.writestr("Contents/section0.xml", section(source.read_text(encoding="utf-8")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="마크다운을 HWPX로 출력합니다.")
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    arguments = parser.parse_args()
    build(arguments.source, arguments.destination)

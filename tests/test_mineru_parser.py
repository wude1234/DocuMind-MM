from __future__ import annotations

import json
from pathlib import Path

from src.parser.mineru_parser import MinerUParser


def test_parse_middle_json(tmp_path: Path) -> None:
    output_root = tmp_path / "mineru_outputs"
    doc_dir = output_root / "demo"
    doc_dir.mkdir(parents=True, exist_ok=True)
    source = doc_dir / "demo_middle.json"
    source.write_text(
        json.dumps(
            {
                "pdf_info": [
                    {
                        "page_idx": 0,
                        "para_blocks": [
                            {
                                "type": "text",
                                "bbox": [10, 20, 30, 40],
                                "lines": [
                                    {
                                        "spans": [
                                            {"content": "第一段文本"},
                                            {"content": "第二句"},
                                        ]
                                    }
                                ],
                            }
                        ],
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    parser = MinerUParser(output_root=output_root)
    blocks = parser.parse(pdf_path=tmp_path / "demo.pdf", doc_id="demo")
    assert len(blocks) == 1
    assert blocks[0].page_id == 1
    assert "第一段文本" in blocks[0].text


def test_parse_content_list_json(tmp_path: Path) -> None:
    output_root = tmp_path / "mineru_outputs"
    doc_dir = output_root / "demo"
    doc_dir.mkdir(parents=True, exist_ok=True)
    source = doc_dir / "demo_content_list.json"
    source.write_text(
        json.dumps(
            [
                {
                    "type": "text",
                    "text": "教育经历：浙江大学",
                    "bbox": [1, 2, 3, 4],
                    "page_idx": 0,
                    "image_path": "images/page_1.png",
                },
                {
                    "type": "table",
                    "table_caption": ["课程成绩"],
                    "table_body": "<table></table>",
                    "bbox": [5, 6, 7, 8],
                    "page_idx": 1,
                },
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    parser = MinerUParser(output_root=output_root)
    blocks = parser.parse(pdf_path=tmp_path / "demo.pdf", doc_id="demo")
    assert len(blocks) == 2
    assert blocks[0].text == "教育经历：浙江大学"
    assert blocks[0].image_path == str((doc_dir / "images/page_1.png").resolve())
    assert blocks[1].page_id == 2

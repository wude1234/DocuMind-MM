from __future__ import annotations

from pathlib import Path

from PIL import Image

from src.grounding.bbox_matcher import match_evidence_to_block
from src.grounding.visualizer import render_grounding_image
from src.schema import Evidence
from src.schema import RetrievedBlock


def test_match_evidence_to_block_prefers_block_id() -> None:
    blocks = [
        RetrievedBlock(
            doc_id="demo",
            page_id=1,
            block_id="demo_p1_b0",
            text="第一段文本",
            score=0.1,
        ),
        RetrievedBlock(
            doc_id="demo",
            page_id=2,
            block_id="demo_p2_b0",
            text="第二段文本",
            score=0.9,
        ),
    ]
    evidence = Evidence(page_id=2, evidence_text="完全不同", block_id="demo_p2_b0")

    matched = match_evidence_to_block(evidence, blocks)

    assert matched is not None
    assert matched.block_id == "demo_p2_b0"


def test_render_grounding_image_highlights_normalized_bbox(tmp_path: Path) -> None:
    image_path = tmp_path / "page.png"
    output_path = tmp_path / "highlighted.png"
    Image.new("RGB", (100, 100), "white").save(image_path)

    rendered_path = render_grounding_image(
        image_path=image_path,
        bbox=[100, 100, 500, 500],
        output_path=output_path,
    )

    assert rendered_path == str(output_path)
    assert output_path.exists()

    rendered = Image.open(output_path).convert("RGB")
    red_pixel = rendered.getpixel((10, 10))
    assert red_pixel[0] > 200
    assert red_pixel[1] < 120

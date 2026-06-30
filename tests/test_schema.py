from src.schema import DocumentBlock, Evidence, QAResult


def test_schema_serialization() -> None:
    block = DocumentBlock(
        doc_id="demo",
        page_id=1,
        block_id="demo_p1_b0",
        text="hello world",
    )
    evidence = Evidence(
        page_id=1,
        evidence_text="hello world",
        block_id="demo_p1_b0",
        image_path="/tmp/demo.png",
        score=0.9,
    )
    result = QAResult(answer="ok", evidence=[evidence])

    assert block.model_dump()["doc_id"] == "demo"
    assert result.model_dump()["evidence"][0]["page_id"] == 1
    assert result.model_dump()["evidence"][0]["block_id"] == "demo_p1_b0"

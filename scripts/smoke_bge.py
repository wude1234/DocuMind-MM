from __future__ import annotations

import os

from src.index.chroma_text_index import ChromaTextIndex
from src.index.embedding_model import BGEEmbeddingModel
from src.schema import DocumentBlock


def main() -> None:
    model = BGEEmbeddingModel(
        model_name=os.getenv("EMBEDDING_MODEL_NAME", "BAAI/bge-small-zh-v1.5"),
        batch_size=int(os.getenv("EMBEDDING_BATCH_SIZE", "16")),
        use_fp16=os.getenv("EMBEDDING_USE_FP16", "0") == "1",
        devices=os.getenv("EMBEDDING_DEVICES") or None,
        provider=os.getenv("EMBEDDING_PROVIDER", "hf"),
    )
    embedding = model.encode("DocuMind-MM 是一个文档问答系统")
    print(f"embedding_dim={len(embedding)}")

    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="smoke_bge",
        embedding_model=model,
        persistent=False,
    )
    index.add_blocks(
        [
            DocumentBlock(
                doc_id="demo",
                page_id=1,
                block_id="demo_1",
                text="DocuMind-MM 支持 PDF 上传、检索和问答。",
            ),
            DocumentBlock(
                doc_id="demo",
                page_id=2,
                block_id="demo_2",
                text="这是一段无关的天气描述。",
            ),
        ]
    )
    results = index.search("这个系统能不能做文档问答？", top_k=2, doc_id="demo")
    for result in results:
        print(f"score={result.score:.4f} page={result.page_id} text={result.text}")


if __name__ == "__main__":
    main()

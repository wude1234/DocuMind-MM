from __future__ import annotations

import os

from src.index.chroma_text_index import ChromaTextIndex
from src.index.embedding_model import BGEEmbeddingModel
from src.schema import DocumentBlock


def main() -> None:
    model = BGEEmbeddingModel(
        model_name=os.getenv("EMBEDDING_MODEL_NAME", "/home/zrr/models/Qwen3-Embedding-0.6B"),
        batch_size=int(os.getenv("EMBEDDING_BATCH_SIZE", "4")),
        use_fp16=os.getenv("EMBEDDING_USE_FP16", "1") == "1",
        devices=os.getenv("EMBEDDING_DEVICES") or "cuda:0",
        provider=os.getenv("EMBEDDING_PROVIDER", "hf"),
        pooling=os.getenv("EMBEDDING_POOLING", "last"),
        max_length=int(os.getenv("EMBEDDING_MAX_LENGTH", "8192")),
        query_instruction=os.getenv("EMBEDDING_QUERY_INSTRUCTION") or None,
        document_instruction=os.getenv("EMBEDDING_DOCUMENT_INSTRUCTION") or None,
    )
    embedding = model.encode_query("DocuMind-MM 能做什么？")
    print(f"embedding_dim={len(embedding)}")

    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="smoke_qwen3_embedding",
        embedding_model=model,
        persistent=False,
    )
    index.add_blocks(
        [
            DocumentBlock(
                doc_id="demo",
                page_id=1,
                block_id="demo_1",
                text="DocuMind-MM 支持 PDF 上传、跨页检索、证据高亮和问答。",
            ),
            DocumentBlock(
                doc_id="demo",
                page_id=2,
                block_id="demo_2",
                text="这是一段关于天气和运动的无关描述。",
            ),
        ]
    )
    results = index.search("这个系统是否支持文档问答和证据高亮？", top_k=2, doc_id="demo")
    for result in results:
        print(f"score={result.score:.4f} page={result.page_id} text={result.text}")


if __name__ == "__main__":
    main()

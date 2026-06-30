from __future__ import annotations

import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
APP_VERSION = "1.0.0"


class Settings:
    def __init__(self) -> None:
        self.root_dir = ROOT_DIR
        self.upload_dir = Path(os.getenv("UPLOAD_DIR", str(ROOT_DIR / "data" / "raw_docs")))
        self.blocks_dir = Path(os.getenv("BLOCKS_DIR", str(ROOT_DIR / "data" / "blocks")))
        self.page_images_dir = Path(
            os.getenv("PAGE_IMAGES_DIR", str(ROOT_DIR / "data" / "page_images"))
        )
        self.visualizations_dir = Path(
            os.getenv("VISUALIZATIONS_DIR", str(ROOT_DIR / "outputs" / "visualizations"))
        )
        self.registry_dir = Path(os.getenv("REGISTRY_DIR", str(ROOT_DIR / "data" / "registry")))
        self.static_dir = Path(os.getenv("STATIC_DIR", str(ROOT_DIR / "static")))
        self.chroma_dir = Path(os.getenv("CHROMA_DIR", str(ROOT_DIR / "indexes" / "chroma")))
        self.embedding_backend = os.getenv("EMBEDDING_BACKEND", "mock")
        self.embedding_provider = os.getenv("EMBEDDING_PROVIDER", "hf")
        self.embedding_model_name = os.getenv("EMBEDDING_MODEL_NAME", "BAAI/bge-small-zh-v1.5")
        default_collection_name = (
            self._default_collection_name()
        )
        self.collection_name = os.getenv("COLLECTION_NAME", default_collection_name)
        self.ollama_host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
        self.ollama_model = os.getenv("OLLAMA_CHAT_MODEL", "qwen2.5:7b")
        self.ollama_vlm_model = os.getenv("OLLAMA_VLM_MODEL", "qwen2.5vl:7b")
        self.enable_vlm_answer = os.getenv("ENABLE_VLM_ANSWER", "0") == "1"
        self.enable_llm_summary = os.getenv("ENABLE_LLM_SUMMARY", "0") == "1"
        self.ollama_timeout_sec = float(os.getenv("OLLAMA_TIMEOUT_SEC", "120"))
        self.ollama_vlm_timeout_sec = float(os.getenv("OLLAMA_VLM_TIMEOUT_SEC", "45"))
        self.parser_backend = os.getenv("PARSER_BACKEND", "simple")
        self.mineru_backend = os.getenv("MINERU_BACKEND", "pipeline")
        self.mineru_executable = os.getenv("MINERU_EXECUTABLE", "mineru")
        self.mineru_timeout_sec = int(os.getenv("MINERU_TIMEOUT_SEC", "600"))
        self.chunk_size = int(os.getenv("CHUNK_SIZE", "900"))
        self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "180"))
        self.default_top_k = int(os.getenv("DEFAULT_TOP_K", "4"))
        self.embedding_batch_size = int(os.getenv("EMBEDDING_BATCH_SIZE", "16"))
        self.embedding_use_fp16 = os.getenv("EMBEDDING_USE_FP16", "0") == "1"
        self.embedding_query_instruction = os.getenv("EMBEDDING_QUERY_INSTRUCTION") or None
        self.embedding_document_instruction = os.getenv("EMBEDDING_DOCUMENT_INSTRUCTION") or None
        self.embedding_devices = os.getenv("EMBEDDING_DEVICES") or None
        self.embedding_normalize = os.getenv("EMBEDDING_NORMALIZE", "1") == "1"
        self.embedding_pooling = os.getenv("EMBEDDING_POOLING", "cls")
        self.embedding_max_length = int(os.getenv("EMBEDDING_MAX_LENGTH", "512"))
        self.embedding_local_flagembedding_path = (
            os.getenv("EMBEDDING_LOCAL_FLAGEMBEDDING_PATH") or None
        )
        self.reranker_backend = os.getenv("RERANKER_BACKEND", "none")
        self.reranker_model_name = os.getenv("RERANKER_MODEL_NAME", "Qwen/Qwen3-Reranker-0.6B")
        self.reranker_batch_size = int(os.getenv("RERANKER_BATCH_SIZE", "4"))
        self.reranker_use_fp16 = os.getenv("RERANKER_USE_FP16", "1") == "1"
        self.reranker_devices = os.getenv("RERANKER_DEVICES") or self.embedding_devices
        self.reranker_max_length = int(os.getenv("RERANKER_MAX_LENGTH", "8192"))
        self.reranker_candidate_k = int(os.getenv("RERANKER_CANDIDATE_K", "12"))
        self.reranker_keep_k = int(os.getenv("RERANKER_KEEP_K", "0"))
        self.reranker_instruction = os.getenv(
            "RERANKER_INSTRUCTION",
            "Given a document question, retrieve the most relevant passages that answer the question",
        )
        self.query_rewrite_backend = os.getenv("QUERY_REWRITE_BACKEND", "rule")
        self.doc_router_top_n = int(os.getenv("DOC_ROUTER_TOP_N", "3"))
        self.doc_router_dense_top_k = int(os.getenv("DOC_ROUTER_DENSE_TOP_K", "24"))
        self.doc_router_keyword_top_k = int(os.getenv("DOC_ROUTER_KEYWORD_TOP_K", "32"))
        self.doc_router_profile_block_limit = int(os.getenv("DOC_ROUTER_PROFILE_BLOCK_LIMIT", "40"))
        self.multi_hybrid_per_doc_k = int(os.getenv("MULTI_HYBRID_PER_DOC_K", "0"))
        self.hybrid_text_weight = float(os.getenv("HYBRID_TEXT_WEIGHT", "0.65"))
        self.hybrid_visual_weight = float(os.getenv("HYBRID_VISUAL_WEIGHT", "0.35"))
        self.hybrid_visual_page_block_limit = int(os.getenv("HYBRID_VISUAL_PAGE_BLOCK_LIMIT", "6"))
        self.render_page_images = os.getenv("RENDER_PAGE_IMAGES", "1") == "1"
        self.page_image_dpi = int(os.getenv("PAGE_IMAGE_DPI", "160"))
        self.visual_index_backend = os.getenv("VISUAL_INDEX_BACKEND", "mock")
        self.visual_index_model_name = os.getenv("VISUAL_INDEX_MODEL_NAME", "vidore/colqwen2-v1.0")
        self.visual_index_root = Path(
            os.getenv("VISUAL_INDEX_ROOT", str(ROOT_DIR / "indexes" / "byaldi"))
        )
        self.visual_index_url = os.getenv("VISUAL_INDEX_URL", "http://127.0.0.1:8011")
        self.visual_index_timeout_sec = int(os.getenv("VISUAL_INDEX_TIMEOUT_SEC", "600"))

        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.blocks_dir.mkdir(parents=True, exist_ok=True)
        self.page_images_dir.mkdir(parents=True, exist_ok=True)
        self.visualizations_dir.mkdir(parents=True, exist_ok=True)
        self.registry_dir.mkdir(parents=True, exist_ok=True)
        self.static_dir.mkdir(parents=True, exist_ok=True)
        self.chroma_dir.mkdir(parents=True, exist_ok=True)
        self.visual_index_root.mkdir(parents=True, exist_ok=True)

    def _default_collection_name(self) -> str:
        if self.embedding_backend != "bge":
            return "documind_text"
        if "qwen3" in self.embedding_model_name.lower():
            return "documind_text_qwen3"
        return "documind_text_bge"


settings = Settings()

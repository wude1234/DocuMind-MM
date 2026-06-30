from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    product: Optional[str] = None
    component: Optional[str] = None
    document_type: Optional[str] = None
    product_version: Optional[str] = None
    source: Optional[str] = None
    permission_group: Optional[str] = None
    effective_status: Optional[str] = None

    def compact(self) -> dict[str, str]:
        return {
            key: value
            for key, value in self.model_dump().items()
            if isinstance(value, str) and value.strip()
        }


class DocumentBlock(BaseModel):
    doc_id: str
    page_id: int
    block_id: str
    block_type: str = "paragraph"
    text: str
    bbox: Optional[List[float]] = None
    image_path: Optional[str] = None
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)


class RetrievedBlock(DocumentBlock):
    score: float = 0.0


class RetrievedPage(BaseModel):
    doc_id: str
    page_id: int
    image_path: Optional[str] = None
    score: float = 0.0


class HybridContext(BaseModel):
    candidate_pages: List[RetrievedPage] = Field(default_factory=list)
    candidate_blocks: List[RetrievedBlock] = Field(default_factory=list)
    debug_info: dict = Field(default_factory=dict)


class Evidence(BaseModel):
    doc_id: Optional[str] = None
    page_id: int
    evidence_text: str
    block_id: Optional[str] = None
    bbox: Optional[List[float]] = None
    image_path: Optional[str] = None
    highlighted_image_path: Optional[str] = None
    pdf_path: Optional[str] = None
    score: float = 0.0


class EvidenceRef(BaseModel):
    doc_id: str
    page_id: int
    block_id: Optional[str] = None


class DocumentSummaryCard(BaseModel):
    doc_id: str
    title: Optional[str] = None
    abstract: Optional[str] = None
    methods: List[str] = Field(default_factory=list)
    datasets: List[str] = Field(default_factory=list)
    experiments: List[str] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    evidence_refs: List[EvidenceRef] = Field(default_factory=list)
    updated_at: float = 0.0


class QAResult(BaseModel):
    answer: str
    evidence: List[Evidence] = Field(default_factory=list)
    retrieval_debug: dict = Field(default_factory=dict)
    latency: dict = Field(default_factory=dict)


class UploadResult(BaseModel):
    doc_id: str
    filename: str
    page_count: int
    block_count: int
    parser_backend: str
    page_image_count: int = 0
    visual_index_count: int = 0
    visual_index_error: Optional[str] = None
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)


class UploadTaskResponse(BaseModel):
    task_id: str
    doc_id: str
    status: str
    phase: str = "queued"
    message: Optional[str] = None


class UploadTaskStatus(BaseModel):
    task_id: str
    doc_id: str
    status: str
    phase: str = "queued"
    message: Optional[str] = None
    result: Optional[UploadResult] = None
    error: Optional[str] = None
    created_at: float
    updated_at: float


class QueryRequest(BaseModel):
    doc_id: Optional[str] = None
    doc_ids: Optional[List[str]] = None
    question: str = Field(..., min_length=1)
    top_k: int = Field(default=4, ge=1, le=20)
    mode: Literal["text-rag", "hybrid", "multi-hybrid"] = "text-rag"
    product: Optional[str] = None
    component: Optional[str] = None
    document_type: Optional[str] = None
    product_version: Optional[str] = None
    source: Optional[str] = None
    permission_group: Optional[str] = None
    effective_status: Optional[str] = None

    def metadata_filter(self) -> DocumentMetadata:
        return DocumentMetadata(
            product=self.product,
            component=self.component,
            document_type=self.document_type,
            product_version=self.product_version,
            source=self.source,
            permission_group=self.permission_group,
            effective_status=self.effective_status,
        )


class QueryResponse(BaseModel):
    doc_id: Optional[str] = None
    doc_ids: Optional[List[str]] = None
    question: str
    mode: Literal["text-rag", "hybrid", "multi-hybrid"] = "text-rag"
    answer: str
    evidence: List[Evidence]
    retrieved_blocks: List[RetrievedBlock]
    retrieved_pages: List[RetrievedPage] = Field(default_factory=list)
    highlighted_image_path: Optional[str] = None
    retrieval_debug: dict = Field(default_factory=dict)


class EvalQuestion(BaseModel):
    question_id: str
    question: str
    doc_id: Optional[str] = None
    doc_ids: Optional[List[str]] = None
    mode: Literal["text-rag", "hybrid", "multi-hybrid"] = "multi-hybrid"
    top_k: int = Field(default=5, ge=1, le=20)
    expected_doc_ids: List[str] = Field(default_factory=list)
    expected_terms: List[str] = Field(default_factory=list)


class EvalRunRequest(BaseModel):
    questions: Optional[List[EvalQuestion]] = None
    question_ids: Optional[List[str]] = None


class EvalDataset(BaseModel):
    questions: List[EvalQuestion] = Field(default_factory=list)


class EvalCaseResult(BaseModel):
    question_id: str
    question: str
    answer: str
    routed_doc_ids: List[str] = Field(default_factory=list)
    evidence_count: int = 0
    latency_sec: float = 0.0
    doc_recall_hit: bool = False
    answer_term_hit: bool = False
    citation_hit: bool = False
    error: Optional[str] = None


class EvalRunResponse(BaseModel):
    total: int
    doc_recall_rate: float = 0.0
    answer_term_rate: float = 0.0
    citation_hit_rate: float = 0.0
    avg_latency_sec: float = 0.0
    cases: List[EvalCaseResult] = Field(default_factory=list)

from __future__ import annotations

from pathlib import Path
import time
from uuid import uuid4

import aiofiles
from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from src.config import APP_VERSION
from src.config import settings
from src.registry import JsonRegistry
from src.schema import DocumentMetadata, DocumentSummaryCard, EvalDataset, EvalRunRequest, EvalRunResponse, QueryRequest, QueryResponse, UploadResult, UploadTaskResponse, UploadTaskStatus
from src.service import DocuMindService


def create_app(service: DocuMindService | None = None) -> FastAPI:
    app = FastAPI(
        title="DocuMind-MM",
        version=APP_VERSION,
        description="A V1 document RAG baseline with structured parsing, evidence, and page images.",
    )
    app.mount("/static", StaticFiles(directory=settings.static_dir), name="static")
    app.state.service = service or DocuMindService()
    app.state.upload_tasks = JsonRegistry(settings.registry_dir / "upload_tasks.json")
    app.state.documents = JsonRegistry(settings.registry_dir / "documents.json")

    @app.get("/")
    def root() -> dict:
        return {
            "name": "DocuMind-MM",
            "version": APP_VERSION,
            "endpoints": ["/health", "/upload", "/query", "/documents", "/ui", "/docs"],
        }

    @app.get("/ui", response_class=HTMLResponse)
    def ui() -> str:
        return (settings.static_dir / "index.html").read_text(encoding="utf-8")

    @app.get("/static-file")
    def static_file(path: str) -> FileResponse:
        resolved = Path(path).resolve()
        root = settings.root_dir.resolve()
        if root not in resolved.parents and resolved != root:
            raise HTTPException(status_code=403, detail="Path is outside project root.")
        if not resolved.exists() or not resolved.is_file():
            raise HTTPException(status_code=404, detail="File not found.")
        return FileResponse(resolved)

    @app.get("/health")
    def health() -> dict:
        return app.state.service.health()

    @app.post("/upload", response_model=UploadResult)
    async def upload(
        file: UploadFile = File(...),
        doc_id: str | None = Form(None),
        parser_backend: str | None = Form(None),
        product: str | None = Form(None),
        component: str | None = Form(None),
        document_type: str | None = Form(None),
        product_version: str | None = Form(None),
        source: str | None = Form(None),
        permission_group: str | None = Form(None),
        effective_status: str | None = Form(None),
    ) -> UploadResult:
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are supported.")

        resolved_doc_id = doc_id or Path(file.filename).stem.replace(" ", "_")
        target_path = settings.upload_dir / f"{resolved_doc_id}.pdf"

        try:
            async with aiofiles.open(target_path, "wb") as output_file:
                content = await file.read()
                await output_file.write(content)
            result = app.state.service.upload_pdf(
                pdf_path=target_path,
                doc_id=resolved_doc_id,
                parser_backend=parser_backend,
                metadata=DocumentMetadata(
                    product=product,
                    component=component,
                    document_type=document_type,
                    product_version=product_version,
                    source=source,
                    permission_group=permission_group,
                    effective_status=effective_status,
                ),
            )
            _record_document(app.state.documents, result)
            return result
        except Exception as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc

    @app.post("/upload_async", response_model=UploadTaskResponse)
    async def upload_async(
        background_tasks: BackgroundTasks,
        file: UploadFile = File(...),
        doc_id: str | None = Form(None),
        parser_backend: str | None = Form(None),
        product: str | None = Form(None),
        component: str | None = Form(None),
        document_type: str | None = Form(None),
        product_version: str | None = Form(None),
        source: str | None = Form(None),
        permission_group: str | None = Form(None),
        effective_status: str | None = Form(None),
    ) -> UploadTaskResponse:
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are supported.")

        resolved_doc_id = doc_id or Path(file.filename).stem.replace(" ", "_")
        task_id = uuid4().hex
        target_path = settings.upload_dir / f"{resolved_doc_id}.pdf"
        created_at = time.time()

        try:
            async with aiofiles.open(target_path, "wb") as output_file:
                content = await file.read()
                await output_file.write(content)
        except Exception as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc

        app.state.upload_tasks.set(task_id, {
            "task_id": task_id,
            "doc_id": resolved_doc_id,
            "status": "pending",
            "phase": "queued",
            "message": "Upload saved; waiting for background parser.",
            "result": None,
            "error": None,
            "created_at": created_at,
            "updated_at": created_at,
            "metadata": DocumentMetadata(
                product=product,
                component=component,
                document_type=document_type,
                product_version=product_version,
                source=source,
                permission_group=permission_group,
                effective_status=effective_status,
            ).model_dump(),
        })
        background_tasks.add_task(
            _run_upload_task,
            app.state.service,
            app.state.upload_tasks,
            app.state.documents,
            task_id,
            target_path,
            resolved_doc_id,
            parser_backend,
            DocumentMetadata(
                product=product,
                component=component,
                document_type=document_type,
                product_version=product_version,
                source=source,
                permission_group=permission_group,
                effective_status=effective_status,
            ),
        )
        return UploadTaskResponse(
            task_id=task_id,
            doc_id=resolved_doc_id,
            status="pending",
            phase="queued",
            message="Upload saved; waiting for background parser.",
        )

    @app.get("/status/{task_id}", response_model=UploadTaskStatus)
    def upload_status(task_id: str) -> UploadTaskStatus:
        task = app.state.upload_tasks.get(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail=f"Upload task not found: {task_id}")
        return UploadTaskStatus(**task)

    @app.get("/documents")
    def list_documents() -> dict:
        documents = [
            app.state.service.document_status(document, document["doc_id"])
            for document in app.state.documents.all()
            if document.get("doc_id")
        ]
        return {"documents": documents}

    @app.get("/documents/{doc_id}")
    def get_document(doc_id: str) -> dict:
        document = app.state.documents.get(doc_id)
        if document is None:
            raise HTTPException(status_code=404, detail=f"Document not found: {doc_id}")
        return app.state.service.document_status(document, doc_id)

    @app.get("/documents/{doc_id}/summary", response_model=DocumentSummaryCard)
    def get_document_summary(doc_id: str, rebuild: bool = False) -> DocumentSummaryCard:
        document = app.state.documents.get(doc_id)
        if document is None and doc_id not in app.state.service.text_index.doc_ids():
            raise HTTPException(status_code=404, detail=f"Document not found: {doc_id}")
        card = app.state.service.build_summary_card(doc_id, persist=True) if rebuild else app.state.service.get_summary_card(doc_id)
        if card is None:
            card = app.state.service.build_summary_card(doc_id, persist=False)
        return card

    @app.post("/documents/{doc_id}/rebuild", response_model=UploadResult)
    def rebuild_document(doc_id: str, parser_backend: str | None = None) -> UploadResult:
        document = app.state.documents.get(doc_id)
        if document is None:
            raise HTTPException(status_code=404, detail=f"Document not found: {doc_id}")
        try:
            result = app.state.service.rebuild_document(
                doc_id=doc_id,
                parser_backend=parser_backend or document.get("parser_backend"),
                metadata=document.get("metadata"),
            )
            _record_document(app.state.documents, result)
            return result
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc

    @app.delete("/documents/{doc_id}")
    def delete_document(doc_id: str) -> dict:
        document = app.state.documents.get(doc_id)
        if document is None:
            raise HTTPException(status_code=404, detail=f"Document not found: {doc_id}")
        result = app.state.service.delete_document(doc_id)
        app.state.documents.delete(doc_id)
        return result

    @app.post("/query", response_model=QueryResponse)
    def query(request: QueryRequest) -> QueryResponse:
        try:
            return app.state.service.query(
                question=request.question,
                top_k=request.top_k,
                doc_id=request.doc_id,
                doc_ids=request.doc_ids,
                mode=request.mode,
                metadata_filter=request.metadata_filter(),
            )
        except Exception as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc

    @app.get("/eval/questions", response_model=EvalDataset)
    def eval_questions() -> EvalDataset:
        return EvalDataset(questions=_load_eval_questions())

    @app.post("/eval/run", response_model=EvalRunResponse)
    def eval_run(request: EvalRunRequest) -> EvalRunResponse:
        questions = request.questions if request.questions is not None else _load_eval_questions()
        if request.question_ids:
            wanted = set(request.question_ids)
            questions = [item for item in questions if item.question_id in wanted]
        return app.state.service.run_eval(questions)

    return app


def _run_upload_task(
    service: DocuMindService,
    tasks: JsonRegistry,
    documents: JsonRegistry,
    task_id: str,
    target_path: Path,
    doc_id: str,
    parser_backend: str | None,
    metadata: DocumentMetadata | None = None,
) -> None:
    task = tasks.get(task_id)
    if task is None:
        return
    task["status"] = "running"
    task["phase"] = "parsing_indexing"
    task["message"] = "Parsing PDF, rendering page images, and building text/visual indexes."
    task["updated_at"] = time.time()
    tasks.set(task_id, task)
    try:
        result = service.upload_pdf(
            pdf_path=target_path,
            doc_id=doc_id,
            parser_backend=parser_backend,
            metadata=metadata,
        )
        task["result"] = result
        _record_document(documents, result)
        task["status"] = "succeeded"
        task["phase"] = "done"
        task["message"] = "Document parsed and indexed."
    except Exception as exc:
        task["error"] = str(exc)
        task["status"] = "failed"
        task["phase"] = "failed"
        task["message"] = "Document parsing or indexing failed."
    finally:
        task["updated_at"] = time.time()
        tasks.set(task_id, _jsonable(task))


def _record_document(documents: JsonRegistry, result: UploadResult) -> None:
    documents.set(result.doc_id, {
        "doc_id": result.doc_id,
        "filename": result.filename,
        "page_count": result.page_count,
        "block_count": result.block_count,
        "parser_backend": result.parser_backend,
        "page_image_count": result.page_image_count,
        "visual_index_count": result.visual_index_count,
        "visual_index_error": result.visual_index_error,
        "metadata": result.metadata.model_dump(),
        **result.metadata.compact(),
        "updated_at": time.time(),
    })


def _jsonable(value):
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if isinstance(value, dict):
        return {key: _jsonable(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_jsonable(item) for item in value]
    return value


def _load_eval_questions():
    path = settings.registry_dir / "eval_questions.json"
    if not path.exists():
        return []
    try:
        payload = path.read_text(encoding="utf-8")
        return EvalDataset.model_validate_json(payload).questions
    except Exception:
        return []


app = create_app()

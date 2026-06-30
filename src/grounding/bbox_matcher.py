from __future__ import annotations

from difflib import SequenceMatcher
from typing import Sequence

from src.schema import Evidence
from src.schema import RetrievedBlock


def select_grounding_block(
    evidence_list: Sequence[Evidence],
    retrieved_blocks: Sequence[RetrievedBlock],
) -> RetrievedBlock | None:
    if not retrieved_blocks:
        return None

    if not evidence_list:
        return retrieved_blocks[0]

    best_block: RetrievedBlock | None = None
    best_score = float("-inf")
    for evidence in evidence_list:
        matched_block = match_evidence_to_block(evidence, retrieved_blocks)
        if matched_block is None:
            continue

        score = _combined_score(evidence, matched_block)
        if score > best_score:
            best_score = score
            best_block = matched_block

    return best_block or retrieved_blocks[0]


def match_evidence_to_block(
    evidence: Evidence,
    retrieved_blocks: Sequence[RetrievedBlock],
) -> RetrievedBlock | None:
    if not retrieved_blocks:
        return None

    doc_filtered_blocks = [
        block
        for block in retrieved_blocks
        if evidence.doc_id is None or block.doc_id == evidence.doc_id
    ]
    if not doc_filtered_blocks:
        doc_filtered_blocks = list(retrieved_blocks)

    same_page_blocks = [block for block in doc_filtered_blocks if block.page_id == evidence.page_id]
    search_space = same_page_blocks or doc_filtered_blocks

    if evidence.block_id:
        for block in search_space:
            if block.block_id == evidence.block_id:
                return block
        for block in retrieved_blocks:
            if block.block_id == evidence.block_id:
                return block

    if not evidence.evidence_text.strip():
        return search_space[0]

    best_block: RetrievedBlock | None = None
    best_score = float("-inf")
    for block in search_space:
        score = _combined_score(evidence, block)
        if score > best_score:
            best_score = score
            best_block = block

    return best_block or search_space[0]


def _combined_score(evidence: Evidence, block: RetrievedBlock) -> float:
    score = float(block.score)

    if block.page_id == evidence.page_id:
        score += 0.2

    if evidence.block_id and block.block_id == evidence.block_id:
        score += 1.0

    evidence_text = _normalize_text(evidence.evidence_text)
    block_text = _normalize_text(block.text)
    if evidence_text and block_text:
        text_score = SequenceMatcher(None, evidence_text, block_text).ratio()
        if evidence_text in block_text or block_text in evidence_text:
            text_score = max(text_score, 0.98)
        score += text_score

    return score


def _normalize_text(text: str) -> str:
    return "".join(text.split()).lower()

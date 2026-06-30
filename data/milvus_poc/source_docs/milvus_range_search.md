# Milvus Range Search

        Source: https://milvus.io/docs/range-search.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: search
- document_type: search
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note explains range search. Range search is different from a normal top-k search because it returns results within a distance or score boundary.

## Top-k versus range

Top-k search asks for the nearest fixed number of results. Range search asks for results whose distance or similarity is inside a configured radius or range filter.

## Parameters

Range search uses parameters such as radius and range_filter depending on metric type and SDK. Support engineers should check whether the relation between radius, range_filter, and metric direction is correct.

## Use cases

Range search is useful when an application needs all sufficiently similar items, threshold-based deduplication, anomaly checks, or a controlled similarity boundary rather than a fixed result count.

## Common mistakes

Common mistakes include using a threshold that is too strict, mixing up distance and similarity direction, forgetting metric_type, and expecting range search to always return the same count as top-k.

## Debug evidence

Collect the metric type, index type, query vector sample, radius, range_filter, top-k baseline result, and whether scalar filters are also applied.

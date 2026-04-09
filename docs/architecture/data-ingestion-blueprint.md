# Data Ingestion Blueprint

## 1. Objective

This project needs a reliable data foundation for car sales analysis, market insight generation, and report delivery. The ingestion layer must support two primary input paths:

1. Autonomous collection of car sales or insurance/registration proxy data from public sources.
2. User-uploaded CSV/XLSX files containing sales, delivery, or insurance volume data.

The design goal is not just to store data, but to make it analyzable, traceable, and safe to reuse across dashboards and reports.

## 2. Source Types And Collection Chain

### 2.1 Source Types

We should support multiple source categories because car sales data is often fragmented.

- Manufacturer or OEM announcements
- Industry association releases
- Insurance or registration proxy datasets
- Dealer or regional sales disclosures
- News articles or market intelligence pages that expose structured tables
- Public web pages with charts, tables, or downloadable files

### 2.2 Collection Chain

Recommended collection chain:

1. Source discovery
   - Maintain a source registry with name, URL, source type, region, refresh cadence, and parsing strategy.
   - Tag sources by trust level and whether they are primary or proxy sources.

2. Fetch
   - Use the lightest reliable method first: static HTML fetch, file download, or API if available.
   - Escalate to browser automation only when the source is dynamically rendered or protected.

3. Parse
   - Extract tabular data, captions, time period, brand/model identifiers, region, and metrics.
   - Preserve original text fields for traceability before normalization.

4. Normalize
   - Standardize date formats, unit formats, brand names, model names, and regional names.
   - Convert all numeric measures into canonical fields such as `sales_volume`, `insurance_volume`, or `rank`.

5. Validate
   - Run schema validation, duplicate checks, range checks, and source-level sanity checks.
   - Compare new data against historical patterns to detect sudden anomalies.

6. Land
   - Save raw snapshots first.
   - Write cleaned records to a standard layer.
   - Publish analysis-ready aggregates to downstream consumers.

### 2.3 Recommended Collection Principles

- Prefer one source to one parsing strategy whenever possible.
- Store the exact source URL and collection timestamp for every record batch.
- Keep source snapshots so future parsing changes can be reproduced.
- Design for incremental updates instead of full re-downloads whenever possible.

## 3. User Upload Entry And Validation

### 3.1 Supported Inputs

- CSV
- XLSX

### 3.2 Upload Flow

1. File receipt
   - Store the original file in a dedicated upload bucket or directory.
   - Compute file hash to support deduplication and replay detection.

2. Preview and schema inference
   - Read a small sample to detect headers, delimiter issues, and column types.
   - Suggest field mapping if column names do not match the canonical schema.

3. Validation
   - File-level checks: file type, size, encoding, workbook integrity, sheet presence.
   - Column-level checks: required columns, empty keys, duplicate headers, unsupported formats.
   - Row-level checks: invalid dates, negative volumes, impossible values, mixed units.

4. Mapping and normalization
   - Map user fields to canonical fields such as brand, model, period, region, and volume.
   - Keep an audit log of manual mapping decisions if the user overrides automatic inference.

5. Staging and review
   - Load validated rows into a staging layer first.
   - Allow a review step before promotion to the standard layer, especially for new upload templates.

### 3.3 Minimum Recommended Canonical Fields

- `source_type`
- `source_name`
- `source_url`
- `collection_time`
- `period`
- `brand`
- `model`
- `region`
- `metric_type`
- `metric_value`
- `unit`
- `currency` or `currency_unit` when relevant
- `batch_id`
- `row_hash`

### 3.4 Validation Rules To Prioritize

- Date periods must be parseable and comparable.
- Metric values must be numeric and non-negative unless the source explicitly supports exceptions.
- Brand and model names should be normalized against a dictionary.
- Duplicate records should be detected by a stable composite key.
- Rows with missing key identifiers should be rejected or quarantined.

## 4. Data Layering Recommendation

### 4.1 Raw Layer

Purpose:

- Keep original payloads exactly as collected or uploaded.
- Support replay, debugging, and parser migration.

Contents:

- Raw HTML, JSON, CSV, XLSX, PDFs, or screenshots if needed.
- Unmodified source metadata.
- Collection logs and checksums.

Rules:

- Never overwrite raw files.
- Never apply destructive normalization in the raw layer.

### 4.2 Standard Layer

Purpose:

- Create one canonical schema for all sales-related records.
- Provide clean, deduplicated, validated data for analysis.

Contents:

- Normalized entity tables such as source, brand, model, region, and time period.
- Fact tables with consistent units and metric types.
- Validation status and lineage fields.

Rules:

- Every standard record must be traceable back to raw input.
- Each row should have stable IDs and clear metric semantics.

### 4.3 Analysis Layer

Purpose:

- Power dashboards, reports, and market insight generation.

Contents:

- Monthly and quarterly aggregates
- Brand share, model ranking, growth rate, and trend tables
- Region-level summaries
- Segment comparisons
- Report-ready views for charts and narratives

Rules:

- Analysis layer should be derived only from standard data.
- Aggregations should be reproducible from source layers.

## 5. Risk And Mitigation

### 5.1 Source Risk

- Public sources may change HTML structure without notice.
- Some sources may be incomplete, delayed, or inconsistent.
- Proxy sources such as insurance or registration data may not equal true retail sales.

Mitigation:

- Use a source registry with parser versioning.
- Track source reliability and freshness.
- Keep a confidence label for each source or metric family.

### 5.2 Data Quality Risk

- Brand and model names may be inconsistent across sources.
- Units may differ between thousands, vehicles, and percentages.
- Uploaded files may contain merged cells, hidden rows, or messy headers.

Mitigation:

- Standardize dictionaries for names and units.
- Enforce upload templates where practical.
- Add automated checks plus quarantine for suspicious rows.

### 5.3 Operational Risk

- Web crawling may fail due to anti-bot controls.
- Parser maintenance can become expensive if each source is handled ad hoc.

Mitigation:

- Prefer a layered crawler strategy: static fetch first, browser automation second.
- Isolate source-specific parsers and version them.

### 5.4 Analytical Risk

- Mixing sales, delivery, and insurance proxy data without labels can distort insight.

Mitigation:

- Always retain a `metric_type` field.
- Surface metric provenance in charts and reports.

## 6. Implementation Priority

### Phase 1: Foundation

- Create the source registry
- Define canonical schema
- Implement upload intake for CSV/XLSX
- Store raw snapshots and upload files
- Add basic validation and deduplication

### Phase 2: Reliable Normalization

- Build source-specific parsers
- Add brand/model normalization dictionaries
- Introduce staging and review workflow
- Add confidence and provenance metadata

### Phase 3: Analysis Readiness

- Build standard-to-analysis transformations
- Add ranking, trend, and share aggregations
- Prepare report templates and chart-ready outputs

### Phase 4: Scale And Automation

- Add scheduling and retry logic
- Add monitoring for parser failures and data drift
- Add incremental refresh and backfill support

## 7. Suggested Agent Team

To keep the project modular, the work can be split into the following roles:

- Data Acquisition Agent: source registry, crawling strategy, upload intake, and file validation.
- Data Normalization Agent: canonical schema, dictionaries, deduplication, and quality rules.
- Analytics Agent: KPIs, aggregations, insight logic, and report-ready datasets.
- Visualization Agent: dashboards, charts, and presentation templates.
- QA Agent: test fixtures, validation cases, and regression checks for parsers and uploads.

## 8. Open Decisions

- Which sources should be treated as primary truth for each market?
- Should user uploads be allowed to override crawled data, or only supplement it?
- Do we need a unified schema across all markets, or market-specific extensions?
- Should the system support manual review before publishing analysis outputs?

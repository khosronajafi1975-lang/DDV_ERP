# PHASE 3: MODELS & SCHEMA PARITY AUDIT REPORT
**Audit Timestamp (UTC):** 2026-10-26T16:35:14.813508+00:00
**Database:** ddvala_erp_dev
**Default schema:** `public`
**Checked schemas:** `masterdata`, `public`

## Summary Metrics
- **Live DB tables (checked schemas):** 23
- **Registered model tables:** 22
- **Matched (schema+table):** 22
- **DB only:** 1 (expected: 1 | unexpected: 0)
- **Models only:** 0

## Matched Tables
- [x] `masterdata.branches`
- [x] `masterdata.countries`
- [x] `masterdata.hs_codes`
- [x] `masterdata.locations`
- [x] `masterdata.md_companies`
- [x] `masterdata.md_currencies`
- [x] `masterdata.md_document_sequences`
- [x] `masterdata.md_document_templates`
- [x] `masterdata.md_incoterms`
- [x] `masterdata.md_units`
- [x] `public.crm_contracts`
- [x] `public.crm_customer_contacts`
- [x] `public.crm_customers`
- [x] `public.crm_interactions`
- [x] `public.crm_opportunities`
- [x] `public.dg01_shipment_cases`
- [x] `public.dg01_shipment_dimensions`
- [x] `public.dg01_shipment_documents`
- [x] `public.inquiry_attachments`
- [x] `public.inquiry_cargo_dimensions`
- [x] `public.inquiry_cases`
- [x] `public.inquiry_quote_lines`

## DB Only Tables (Expected)
- [x] `public.alembic_version` (alembic control table)

## DB Only Tables (Unexpected)
- (none)

## Model Tables Missing in Live DB
- (none)
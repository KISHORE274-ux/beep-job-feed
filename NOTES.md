Fixed city normalization, experience parsing, and duplicate handling in the starter feed.
Added the required search(jobs, city=None, role_contains=None, fresher_only=True) backend track and JSON route.
Added a reference-matched responsive catalog with search, filters, categories, draft JDs, dedicated Apply pages, and pagination.
Added durable MySQL application persistence with idempotent schema creation.
Added server-side validation for PDF resumes or LinkedIn/portfolio/resume links.
PDFs are stored privately through managed object storage; only the object key is recorded.
No starter tests or original feed routes were changed or discarded.
Generated JDs are inferred drafts, not employer-verified descriptions.

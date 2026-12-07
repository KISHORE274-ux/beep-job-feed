# Beep Hiring Task — Working Notes

## 1. Task selected

I selected the Backend track from the Beep Engineering hiring task. The source repository contained 325 fictional job listings and three failing visible tests.

## 2. Initial issues

The visible failures were caused by inconsistent city values, incomplete experience parsing, and duplicate listing records. The starter repository also needed the required reusable search function and the requested JSON route. The source data contained listing metadata but no official individual job descriptions or application-storage workflow.

## 3. Feed fixes

I corrected city normalization, experience parsing, and duplicate handling without modifying the tests. I added `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py` and exposed it through `GET /jobs?city=Pune&q=analyst`.

The cleaned catalog contains 231 unique results from the original 325 fictional records. The original visible test suite passes with 3 tests passing.

## 4. Website implementation

The website uses a mobile-first black/white/red editorial design based on the supplied HTML reference. It includes role search, city filtering, experience filters, work-category filters, sorting, responsive role cards, and centered rounded Previous/numbered/Next pagination with 12 roles per page.

The original source did not contain official job descriptions, so I generated 325 reproducible structured inferred drafts. Each draft includes an overview, responsibilities, requirements, nice-to-have skills, category, and a transparency note stating that it is inferred from the supplied metadata and is not employer-verified.

Each role has a dedicated `/apply/<id>` page containing the draft JD and application form.

## 5. Application workflow

Applications are submitted to `POST /applications` as multipart form data. The managed MySQL-compatible database stores the job ID, applicant name, email, phone, city, profile URL, GitHub URL where applicable, resume metadata, message, consent, status, and timestamp.

All applications require name, email, phone, current city, interest statement, and confirmation. Applicants provide either a PDF resume or a LinkedIn, portfolio, or resume link. Development-category roles additionally require a GitHub profile link. These rules are enforced both in the browser and on the server.

PDF resumes are validated server-side, limited to 7 MB, and uploaded to private managed object storage under `private/applications/<random-id>.pdf`. Only the private object key is stored in MySQL.

The **Application received** state starts hidden. It is revealed only after server validation, successful database commit, and a successful response. Incomplete submissions and missing GitHub links for Development roles return HTTP 400 and do not create application rows.

## 6. Verification performed

- `pytest`: 3 visible tests passed.
- Database schema migration: successful and idempotent.
- Initial receipt state: hidden on the Apply page.
- Missing mandatory field: rejected with HTTP 400.
- Development submission without GitHub: rejected with HTTP 400.
- Complete Development submission with GitHub: returned HTTP 201 and was confirmed in MySQL.
- Complete non-Development submission without GitHub: returned HTTP 201 and was confirmed in MySQL.
- Synthetic test rows: removed after verification.
- Development and non-Development Apply pages: visually checked.
- PDF upload widget: visually checked with the existing application design.

## 7. Important files

- `jobfeed/feed.py` — cleaned feed and search implementation
- `app.py` — HTTP routes and application endpoint
- `db.py` — MySQL connection, migration, and inserts
- `public/index.html`, `public/app.js`, `public/styles.css` — catalog interface
- `public/apply.html`, `public/apply.js` — dedicated JD and application workflow
- `data/job_descriptions.json` — 325 inferred draft JDs
- `NOTES.md` — concise task notes
- `SUBMISSION_ANSWER_SHEET.md` — ready-to-copy form answers

## 8. Deployment

Live website: https://jobfeed-raykhasb.manus.space

Latest published checkpoint: `27dca65f6b094e08d1f5babd7619a1b8c69bfa12`

The complete source was packaged as a single ZIP archive for submission. Git history, Python caches, test caches, and temporary files were excluded from the archive. No credentials, private URLs, or synthetic applicant records were included.

## 9. Scope discipline

The original tests, source feed routes, fictional listing data, and existing search behavior were preserved. The inferred JDs are clearly labelled rather than presented as employer-verified facts. The implementation does not claim to collect applications for a real employer; it demonstrates the requested fictional hiring-task workflow.

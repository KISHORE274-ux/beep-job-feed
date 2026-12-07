# Beep Job Feed — Build and Verification Notes

## Architecture

The runtime is a Python 3.12 standard-library HTTP server. `jobfeed/feed.py` owns the original feed loading, cleaning, and search behavior. `app.py` serves the JSON routes and static pages, handles multipart applications, validates fields, uploads PDFs privately, and writes committed application records through `db.py`.

The browser uses the existing static HTML/CSS/JavaScript structure. `public/app.js` handles catalog filtering and pagination. `public/apply.js` loads the role JD, conditionally reveals the Development-only GitHub field, validates the client form, submits `FormData`, and reveals the receipt only after a successful server response.

## Database record

The idempotent migration creates or updates the managed MySQL-compatible `applications` table. It stores `job_id`, applicant name, email, phone, city, private resume storage key and metadata, profile URL, GitHub URL, message, consent, status, and `created_at`. Each insert uses a short-lived connection, commits on success, rolls back on failure, and closes the connection.

## Verification performed

- Original visible tests: `3 passed`.
- Database schema migration: successful; `github_url` column confirmed.
- Initial Apply page: receipt markup is hidden by default.
- Required markers: visible beside name, email, phone, city, interest statement, confirmation, and conditional Development GitHub field.
- Missing mandatory name: rejected with HTTP 400.
- Development submission without GitHub: rejected with HTTP 400.
- Complete Development submission with GitHub: accepted with HTTP 201 and confirmed in MySQL.
- Complete non-Development submission without GitHub: accepted with HTTP 201 and confirmed in MySQL.
- Synthetic verification rows: removed after checks.
- Development and non-Development Apply pages: visually checked for conditional GitHub behavior and styled PDF picker.

## Deployment

The permanent public website is available at https://jobfeed-raykhasb.manus.space. The latest published checkpoint is `27dca65f6b094e08d1f5babd7619a1b8c69bfa12`.

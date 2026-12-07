# Beep Job Feed — Application Overview

## What the application is

Beep is a mobile-first fresher job-feed website built for the fictional Pehla Kadam hiring task. It presents a cleaned catalog of fictional job listings with search, city filtering, experience filters, work-category filters, sorting, rounded pagination, transparent draft job descriptions, and dedicated application pages.

The original source contains 325 fictional listing records. After city normalization, experience normalization, and duplicate cleaning, the website presents 231 unique catalog results. The job descriptions are structured inferred drafts generated from the supplied metadata; they are explicitly labelled as drafts and are not represented as employer-verified specifications.

## Candidate experience

A candidate can search by role or company, filter by city, experience level, and work category, sort results, and move through the catalog using 12-role pages. Selecting **Apply now** opens a dedicated page containing the role’s draft JD and the application form.

All applications require a name, email address, phone number, current city, interest statement, and confirmation checkbox. The applicant must also provide either a PDF resume or a LinkedIn, portfolio, or resume link. Development-category roles additionally require a GitHub profile URL.

The receipt state is deliberately delayed. The page shows **Application received** only after the server validates the complete multipart request, stores any PDF privately, inserts the application into the managed MySQL-compatible database, commits the transaction, and returns a successful response.

## Main routes

| Route | Purpose |
|---|---|
| `/` | Responsive job-feed interface |
| `/jobs` | JSON feed with city, query, and fresher-only search parameters |
| `/jobs/<id>` | Job metadata and inferred draft JD JSON |
| `/apply/<id>` | Dedicated JD and application page |
| `/applications` | Multipart application submission endpoint |
| `/health` | Deployment health endpoint |

## Persistence and privacy

Applications are stored in the managed `applications` table. The record includes the job ID, applicant details, profile URL, optional GitHub URL, private resume object key and metadata, message, consent, status, and timestamp.

Uploaded PDFs are validated server-side, limited to 7 MB, and uploaded through the server-only managed storage credential under `private/applications/<random-id>.pdf`. Only the private object key is stored in MySQL; credentials and private signed URLs are never exposed to browser code.

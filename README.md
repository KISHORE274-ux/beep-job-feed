# Beep Job Feed

A mobile-first fresher job feed for the fictional Pehla Kadam listings.

## Run locally

```bash
pip install -r requirements.txt
PORT=3000 python app.py
```

Then open `/` for the browser feed or `/jobs?city=Pune&q=analyst` for the JSON API. The API defaults to fresher-only results and returns newest first; the website explicitly requests the full cleaned catalog and paginates it at 12 roles per page.

## Draft job descriptions

The source task provides metadata for 325 fictional listings but no official job descriptions. `data/job_descriptions.json` contains one structured, role-specific draft JD for each listing, generated reproducibly by `scripts/generate_jds.py`. Each draft is labelled as inferred from the supplied metadata and should not be presented as an employer-verified specification.

Individual details are available at `/jobs/<id>`, for example `/jobs/J001`. The website's **View JD** action uses this additive endpoint; the existing `/jobs` filtering route remains unchanged.

## Applications

Each role's **Apply now** action opens `/apply/<id>`, where the draft JD and candidate-details form appear on a dedicated page. Submissions are sent as multipart form data to `POST /applications` and are persisted in the managed MySQL-compatible database. The database schema is created idempotently at server startup.

Applicants must provide either a PDF resume (maximum 7 MB) or a valid LinkedIn, portfolio, or resume URL. PDF bytes are validated server-side and uploaded through the server-only managed storage credential under `private/applications/<random-id>.pdf`; only the private object key and metadata are stored with the application record. Credentials and private storage URLs are never sent to the browser.

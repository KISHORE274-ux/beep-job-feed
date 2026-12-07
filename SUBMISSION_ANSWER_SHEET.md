# Beep Hiring Task — Submission Answer Sheet

Use the following technical content in the hiring form. Replace only the bracketed personal fields and add the final public GitHub repository URL if the repository is being submitted separately from the managed website checkpoint.

## Link to answer sheet / code

`[PASTE YOUR PUBLIC GITHUB REPOSITORY URL HERE]`

## Live URL

https://jobfeed-raykhasb.manus.space

## What was broken

The starter repository had three failing visible tests caused by inconsistent city values, incomplete experience parsing, and duplicate records. It contained listing metadata but no individual job descriptions. It also needed the required reusable search function and `/jobs?city=Pune&q=analyst` route. The final website additionally needed a responsive catalog, transparent role drafts, dedicated application pages, pagination, and durable application submission.

## What I changed

I fixed the feed normalization, experience parsing, and duplicate-cleaning behavior without changing the tests. I added `search(jobs, city=None, role_contains=None, fresher_only=True)` and exposed it through the JSON API. I built a mobile-first black/white/red editorial interface with search, city, experience, category, sorting, rounded centered pagination, and dedicated role pages.

I generated 325 reproducible, transparent inferred draft JDs because the source data did not include official descriptions. Applications now use an idempotent managed MySQL schema. The server validates required fields, accepts either a PDF resume or a profile/portfolio/resume link, stores PDFs privately, conditionally requires GitHub for Development roles, and only displays the receipt after the database transaction succeeds.

## What I threw away or did not change

I did not change the original visible tests, discard the original feed routes, or alter the fictional source listings. I did not claim that inferred JDs were employer-verified. I did not commit credentials, private storage URLs, or synthetic test application rows.

## Prompts used

1. Fix the starter job-feed repository so the visible tests pass without changing tests, then implement the backend search track.
2. Turn the result into a permanent website and preserve the existing backend/search behavior.
3. Match the supplied HTML reference with a black/white/red editorial design.
4. Create transparent inferred JDs for all source listings because the metadata has no official individual descriptions.
5. Put the JD and application form on a separate Apply page and paginate the catalog at 12 roles per page.
6. Add centered rounded Previous, numbered, and Next pagination controls.
7. Add durable database-backed applications with PDF or LinkedIn/portfolio resume options.
8. Require GitHub for Development roles, mark mandatory fields, fix receipt timing, and style the resume upload control.

## Personal answers to complete before submitting

- Joining date: `[YOUR ANSWER]`
- Commute to the Baner office: `[YOUR ANSWER]`
- Twelve-month goal: `[YOUR ANSWER]`
- Expected CTC: `[YOUR ANSWER]`

## Verification summary

The original visible tests pass (`3 passed`). Incomplete submissions return HTTP 400. A complete Development submission with GitHub returns HTTP 201 and is confirmed in MySQL before the client can show **Application received**. A complete non-Development submission succeeds without GitHub. The public deployment is live at the URL above.

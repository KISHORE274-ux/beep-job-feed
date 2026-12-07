# Beep Job Feed — Issues and Fixes

## Issues found in the starter repository

The starter feed had three failing visible tests. The failures came from inconsistent city values and aliases, incomplete experience-level parsing, and duplicate records that should not appear as separate cleaned results. The starter data contained listing metadata but no official individual job descriptions.

The original backend also did not provide the required reusable search function or the requested `/jobs?city=Pune&q=analyst` behavior. The initial website did not exist as a permanent public product, and the first application interaction was not a dedicated JD page.

## Fixes delivered

The feed implementation was corrected without changing the tests. City normalization, experience parsing, and deduplication were fixed. The required `search(jobs, city=None, role_contains=None, fresher_only=True)` function was added and exposed through the JSON route.

The frontend was developed around the supplied editorial reference: black-and-white structure, red accents, Unbounded headings, Inter body text, role cards, filter sidebar, responsive layout, and a ticker. The catalog was capped at 12 roles per page with centered rounded Previous, numbered, ellipsis, and Next controls.

Because the source contained no official JDs, 325 reproducible structured inferred drafts were generated with overview, responsibilities, requirements, nice-to-have skills, category, and a transparency note. These drafts remain clearly labelled as inferred rather than employer-verified.

Each role now has a separate Apply page. Application records use managed MySQL persistence with an idempotent schema migration. PDF resumes use private managed object storage, while applicants can alternatively provide a profile or portfolio link. Development roles conditionally require a GitHub URL, with the requirement enforced both in the browser and on the server.

## What was not changed or discarded

The original visible tests were not changed. Existing feed routes, search behavior, job metadata, and catalog logic were preserved. No real employer data was invented; the draft JDs remain transparent. No private credentials, private object URLs, or applicant test rows were committed.

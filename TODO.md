# Delivery outcomes

## Mobile-first fresher job feed
- [x] Display fictional Pehla Kadam fresher listings in a responsive page optimized for mobile and desktop.
- [x] Show newest results first and provide an empty-state message when no jobs match.

## Search and city filtering
- [x] Provide a city filter with normalized city names and aliases.
- [x] Provide case-insensitive title search.

## Permanent API
- [x] Expose the same filtering behavior through `GET /jobs`, supporting `city` and `q` query parameters.
- [x] Return JSON sorted newest first and provide an unauthenticated health path for deployment.

## Individual draft JDs
- [x] Provide one structured, transparent draft JD for each of the 325 fictional listings.
- [x] Expose each JD through additive `GET /jobs/<id>` detail responses and dedicated Apply pages.
- [x] Label every JD as inferred from the supplied metadata rather than employer-verified.

## Durable applications
- [x] Create the managed MySQL-compatible `applications` table idempotently at startup.
- [x] Persist role, applicant, consent, status, timestamp, and resume/link metadata.
- [x] Accept a validated PDF resume or LinkedIn/portfolio/resume URL.
- [x] Store PDFs privately through the server-side managed storage credential.
- [x] Use centered rounded numbered, Previous, and Next pagination controls.

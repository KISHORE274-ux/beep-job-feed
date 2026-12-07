"""Production web server for the Beep Job Feed."""

from __future__ import annotations

import cgi
import json
import os
import re
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, unquote, urlencode, urlparse
from urllib.request import Request, urlopen

from db import create_application, ensure_schema
from jobfeed.feed import load, search


ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
JOBS = load(str(ROOT / "data" / "jobs.json"))
JOB_DESCRIPTIONS = json.loads((ROOT / "data" / "job_descriptions.json").read_text(encoding="utf-8"))
CONTENT_TYPES = {
    ".css": "text/css; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
}
MAX_REQUEST_BYTES = 8 * 1024 * 1024
MAX_PDF_BYTES = 7 * 1024 * 1024
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def valid_web_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc) and len(value) <= 2048


def is_development_job(job_id: str) -> bool:
    return JOB_DESCRIPTIONS.get(job_id, {}).get("category") == "Development"


def upload_private_pdf(pdf_bytes: bytes) -> str:
    """Upload bytes through the server-only runtime presign API."""
    api_url = os.environ.get("MANUS_API_URL", "").rstrip("/")
    api_key = os.environ.get("MANUS_API_KEY")
    if not api_url or not api_key:
        raise RuntimeError("Private storage is not configured")

    object_key = f"private/applications/{uuid.uuid4().hex}.pdf"
    query = urlencode({"path": object_key})
    presign_request = Request(
        f"{api_url}/v1/storage/presign/put?{query}",
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
        method="GET",
    )
    with urlopen(presign_request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    upload_url = payload.get("url")
    if not upload_url:
        raise RuntimeError("Storage service did not return an upload URL")

    upload_request = Request(
        upload_url,
        data=pdf_bytes,
        headers={"Content-Type": "application/pdf", "Content-Length": str(len(pdf_bytes))},
        method="PUT",
    )
    with urlopen(upload_request, timeout=60) as response:
        if response.status not in {200, 201, 204}:
            raise RuntimeError("Private storage rejected the PDF")
    return object_key


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlparse(self.path)
        if request.path == "/health":
            self.send_json({"status": "ok"})
            return
        if request.path == "/jobs":
            params = parse_qs(request.query)
            city = params.get("city", [None])[0]
            role = params.get("q", [None])[0]
            fresher_only = params.get("fresher_only", ["true"])[0].casefold() not in {"0", "false", "no"}
            self.send_json(search(JOBS, city=city, role_contains=role, fresher_only=fresher_only))
            return
        if request.path.startswith("/jobs/"):
            job_id = unquote(request.path.rsplit("/", 1)[-1]).upper()
            job = next((item for item in JOBS if item.get("id") == job_id), None)
            jd = JOB_DESCRIPTIONS.get(job_id)
            if job is None or jd is None:
                self.send_json({"error": "Job not found"}, status=404)
                return
            self.send_json({"job": job, "jd": jd})
            return
        if request.path.startswith("/apply/"):
            self.serve_static("apply.html")
            return
        self.serve_static(request.path)

    def do_POST(self):
        request = urlparse(self.path)
        if request.path == "/applications":
            self.handle_application()
            return
        self.send_json({"error": "Not found"}, status=404)

    def handle_application(self):
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length <= 0 or content_length > MAX_REQUEST_BYTES:
            self.send_json({"error": "The application payload is missing or too large."}, status=413)
            return
        content_type = self.headers.get("Content-Type", "")
        if not content_type.lower().startswith("multipart/form-data"):
            self.send_json({"error": "Applications must be submitted as multipart form data."}, status=415)
            return

        try:
            form = cgi.FieldStorage(fp=self.rfile, headers=self.headers, environ={
                "REQUEST_METHOD": "POST",
                "CONTENT_TYPE": content_type,
                "CONTENT_LENGTH": str(content_length),
            })
            values = {name: form.getfirst(name, "").strip() for name in (
                "job_id", "name", "email", "phone", "city", "profile_url", "github_url", "message"
            )}
            consent = form.getfirst("consent", "").casefold() in {"yes", "on", "true", "1"}
            job_id = values["job_id"].upper()
            job = next((item for item in JOBS if item.get("id") == job_id), None)
            if job is None or job_id not in JOB_DESCRIPTIONS:
                raise ValueError("That role could not be found.")
            if not values["name"] or len(values["name"]) > 160:
                raise ValueError("Enter a valid full name.")
            if not EMAIL_RE.match(values["email"]) or len(values["email"]) > 254:
                raise ValueError("Enter a valid email address.")
            if not values["phone"] or len(values["phone"]) > 50:
                raise ValueError("Enter a valid phone number.")
            if not values["city"] or len(values["city"]) > 120:
                raise ValueError("Enter your current city.")
            if not values["message"] or len(values["message"]) > 5000:
                raise ValueError("Add a short message about your interest.")
            if values["profile_url"] and not valid_web_url(values["profile_url"]):
                raise ValueError("The profile or portfolio link must be a valid https:// or http:// URL.")
            if values["github_url"] and not valid_web_url(values["github_url"]):
                raise ValueError("The GitHub profile link must be a valid https:// or http:// URL.")
            if is_development_job(job_id) and not values["github_url"]:
                raise ValueError("A GitHub profile link is required for Development roles.")
            if not consent:
                raise ValueError("Please confirm that your details are accurate.")

            resume_storage_key = None
            resume_filename = None
            resume_content_type = None
            resume_field = form["resume_file"] if "resume_file" in form else None
            if resume_field is not None and getattr(resume_field, "filename", None):
                resume_filename = Path(resume_field.filename).name[:255]
                resume_content_type = (resume_field.type or "").lower()
                pdf_bytes = resume_field.file.read(MAX_PDF_BYTES + 1)
                if len(pdf_bytes) > MAX_PDF_BYTES:
                    raise ValueError("PDF resumes must be 7 MB or smaller.")
                if resume_content_type != "application/pdf" or not resume_filename.lower().endswith(".pdf"):
                    raise ValueError("Resume uploads must be PDF files.")
                if not pdf_bytes.startswith(b"%PDF-"):
                    raise ValueError("The uploaded file does not look like a valid PDF.")
                resume_storage_key = upload_private_pdf(pdf_bytes)

            if not resume_storage_key and not values["profile_url"]:
                raise ValueError("Attach a PDF resume or add a LinkedIn, portfolio, or resume link.")

            application_id = str(uuid.uuid4())
            create_application({
                "id": application_id,
                "job_id": job_id,
                "applicant_name": values["name"],
                "email": values["email"],
                "phone": values["phone"],
                "city": values["city"],
                "resume_storage_key": resume_storage_key,
                "resume_filename": resume_filename,
                "resume_content_type": resume_content_type,
                "profile_url": values["profile_url"] or None,
                "github_url": values["github_url"] or None,
                "message": values["message"],
                "consent": consent,
            })
            self.send_json({"id": application_id, "status": "received"}, status=201)
        except ValueError as exc:
            self.send_json({"error": str(exc)}, status=400)
        except (HTTPError, URLError, TimeoutError, RuntimeError) as exc:
            print(f"application storage error: {type(exc).__name__}")
            self.send_json({"error": "We could not securely store the application. Please try again."}, status=503)
        except Exception as exc:
            print(f"application persistence error: {type(exc).__name__}")
            self.send_json({"error": "We could not save the application. Please try again."}, status=503)

    def serve_static(self, path):
        relative = unquote(path.lstrip("/")) or "index.html"
        requested = (PUBLIC / relative).resolve()
        if PUBLIC not in requested.parents and requested != PUBLIC:
            self.send_json({"error": "Not found"}, status=404)
            return
        if requested.is_dir():
            requested = requested / "index.html"
        if not requested.is_file():
            self.send_json({"error": "Not found"}, status=404)
            return
        body = requested.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", CONTENT_TYPES.get(requested.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache" if requested.name.endswith(".html") else "public, max-age=3600")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    ensure_schema()
    port = int(os.environ.get("PORT", "3000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()

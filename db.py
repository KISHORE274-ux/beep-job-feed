"""Durable application persistence for the Beep job feed."""

from __future__ import annotations

import json
import os
from datetime import datetime
from urllib.parse import parse_qs, unquote, urlparse

import pymysql
from pymysql.cursors import DictCursor


APPLICATIONS_DDL = """
CREATE TABLE IF NOT EXISTS applications (
    id CHAR(36) NOT NULL PRIMARY KEY,
    job_id VARCHAR(64) NOT NULL,
    applicant_name VARCHAR(160) NOT NULL,
    email VARCHAR(254) NOT NULL,
    phone VARCHAR(50) NOT NULL,
    city VARCHAR(120) NOT NULL,
    resume_storage_key VARCHAR(512) NULL,
    resume_filename VARCHAR(255) NULL,
    resume_content_type VARCHAR(100) NULL,
    profile_url VARCHAR(2048) NULL,
    github_url VARCHAR(2048) NULL,
    message TEXT NOT NULL,
    consent TINYINT(1) NOT NULL DEFAULT 0,
    status VARCHAR(32) NOT NULL DEFAULT 'received',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX applications_job_id_idx (job_id),
    INDEX applications_created_at_idx (created_at)
) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
"""


def _connection_options() -> dict:
    raw_url = os.environ.get("DATABASE_URL")
    if not raw_url:
        raise RuntimeError("DATABASE_URL is not configured")

    parsed = urlparse(raw_url)
    if parsed.scheme not in {"mysql", "mysql+pymysql"}:
        raise RuntimeError("DATABASE_URL must use a MySQL-compatible scheme")

    options = {
        "host": parsed.hostname,
        "port": parsed.port or 3306,
        "user": unquote(parsed.username or ""),
        "password": unquote(parsed.password or ""),
        "database": unquote(parsed.path.lstrip("/")),
        "charset": "utf8mb4",
        "cursorclass": DictCursor,
        "autocommit": False,
        "connect_timeout": 10,
        "read_timeout": 20,
        "write_timeout": 20,
    }

    # The managed database URL supplies a URL-encoded JSON ssl object. Keep
    # the TLS settings from the platform instead of weakening the connection.
    ssl_value = parse_qs(parsed.query).get("ssl", [None])[0]
    if ssl_value:
        try:
            ssl_options = json.loads(unquote(ssl_value))
        except (TypeError, ValueError):
            ssl_options = {}
        options["ssl"] = ssl_options if isinstance(ssl_options, dict) else {}
    else:
        options["ssl"] = {}
    return options


def connect():
    return pymysql.connect(**_connection_options())


def ensure_schema() -> None:
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(APPLICATIONS_DDL)
            cursor.execute("SHOW COLUMNS FROM applications LIKE 'github_url'")
            if cursor.fetchone() is None:
                cursor.execute("ALTER TABLE applications ADD COLUMN github_url VARCHAR(2048) NULL AFTER profile_url")
        connection.commit()
    finally:
        connection.close()


def create_application(application: dict) -> str:
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO applications (
                    id, job_id, applicant_name, email, phone, city,
                    resume_storage_key, resume_filename, resume_content_type,
                    profile_url, github_url, message, consent, status, created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    application["id"],
                    application["job_id"],
                    application["applicant_name"],
                    application["email"],
                    application["phone"],
                    application["city"],
                    application.get("resume_storage_key"),
                    application.get("resume_filename"),
                    application.get("resume_content_type"),
                    application.get("profile_url"),
                    application.get("github_url"),
                    application["message"],
                    1 if application["consent"] else 0,
                    application.get("status", "received"),
                    application.get("created_at", datetime.utcnow()),
                ),
            )
        connection.commit()
        return application["id"]
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

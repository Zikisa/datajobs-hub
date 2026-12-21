import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode


TRACKING_PARAMETERS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
}


def normalise_value(value):
    """Standardise text for reliable comparisons."""
    if not value:
        return ""

    value = str(value).lower().strip()
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value


def normalise_url(url):
    """Remove URL fragments and common tracking parameters."""
    if not url:
        return ""

    try:
        parts = urlsplit(url.strip())

        query_parameters = [
            (key, value)
            for key, value in parse_qsl(parts.query)
            if key.lower() not in TRACKING_PARAMETERS
        ]

        scheme = parts.scheme.lower()
        hostname = (parts.hostname or "").lower()

        if parts.port:
            default_port = (
                (scheme == "https" and parts.port == 443)
                or (scheme == "http" and parts.port == 80)
            )

            if not default_port:
                hostname = f"{hostname}:{parts.port}"

        if hostname.startswith("www."):
            hostname = hostname[4:]

        path = parts.path.rstrip("/") or "/"

        return urlunsplit((
            scheme,
            hostname,
            path,
            urlencode(query_parameters),
            "",
        ))

    except ValueError:
        return url.strip().lower()


def job_fingerprint(job):
    """Create a comparison key from title, company and location."""
    return (
        normalise_value(job.get("title")),
        normalise_value(job.get("company")),
        normalise_value(job.get("location")),
    )


def same_source_url(first, second):
    """Check whether two records share the same source URL."""
    return (
        normalise_value(first.get("source"))
        == normalise_value(second.get("source"))
        and normalise_url(first.get("source_url"))
        == normalise_url(second.get("source_url"))
        and bool(normalise_url(first.get("source_url")))
    )


def same_job_fingerprint(first, second):
    """Check whether two records describe the same job."""
    first_key = job_fingerprint(first)
    second_key = job_fingerprint(second)

    # Missing company or location makes this comparison unreliable.
    if not all(first_key) or not all(second_key):
        return False

    return first_key == second_key


def is_duplicate(candidate, existing_jobs):
    """Check a candidate against existing job records."""
    for existing in existing_jobs:
        if same_source_url(candidate, existing):
            return True

        if same_job_fingerprint(candidate, existing):
            return True

    return False


def deduplicate_jobs(jobs):
    """Remove duplicates within an incoming batch."""
    unique_jobs = []
    duplicate_jobs = []

    for job in jobs:
        if is_duplicate(job, unique_jobs):
            duplicate_jobs.append(job)
        else:
            unique_jobs.append(job)

    return unique_jobs, duplicate_jobs

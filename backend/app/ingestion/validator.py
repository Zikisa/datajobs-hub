
import logging
import ipaddress
import socket

from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import (
    HTTPRedirectHandler,
    Request,
    build_opener,
)


logger = logging.getLogger(__name__)

REQUEST_TIMEOUT = 10

USER_AGENT = "DataJobsHub/1.0 (job listing availability checker)"

class NoRedirectHandler(HTTPRedirectHandler):
    """Prevent automatic redirects when checking job listings."""

    def redirect_request(
        self,
        request,
        response,
        code,
        message,
        headers,
        new_url,
    ):
        return None


def is_valid_job_url(url):
    """Check whether a job listing URL is structurally valid."""

    if not url:
        return False

    try:
        parsed = urlsplit(url)

        return (
            parsed.scheme == "https"
            and bool(parsed.netloc)
            and bool(parsed.hostname)
        )

    except ValueError:
        return False

def is_safe_job_url(url):
    """Reject URLs that resolve to non-public IP addresses."""

    if not is_valid_job_url(url):
        return False

    try:
        hostname = urlsplit(url).hostname

        if not hostname:
            return False

        addresses = socket.getaddrinfo(
            hostname,
            443,
            type=socket.SOCK_STREAM,
        )

        if not addresses:
            return False

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                return False

        return True

    except (socket.gaierror, ValueError, OSError):
        return False

def check_job_availability(url):
    """Check whether a job listing destination is accessible."""

    if not is_safe_job_url(url):
        return "invalid_url"

    request = Request(
        url,
        headers={"User-Agent": USER_AGENT},
        method="GET",
    )

    try:
        opener = build_opener(NoRedirectHandler())

        with opener.open(request, timeout=REQUEST_TIMEOUT) as response:
            status_code = response.status

            if 200 <= status_code < 400:
                return "available"

            return "inconclusive"

    except HTTPError as error:
        if error.code in (404, 410):
            return "unavailable"

        logger.warning(
            "Job listing returned HTTP %s: %s",
            error.code,
            url,
        )
        return "inconclusive"

    except (URLError, TimeoutError, OSError, ValueError) as error:
        logger.warning(
            "Could not verify job listing %s: %s",
            url,
            error,
        )
        return "inconclusive"

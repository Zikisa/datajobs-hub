
import json
import logging
import os

from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from dotenv import load_dotenv

from .config import JobSource, validate_source


logger = logging.getLogger(__name__)

REQUEST_TIMEOUT = 20
MAX_FEED_SIZE = 5 * 1024 * 1024

USER_AGENT = "DataJobsHub/1.0 (job collector)"

PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")


def get_child_text(element, name):
    """Return text from a child element, ignoring XML namespaces."""
    for child in element:
        if child.tag.split("}")[-1] == name:
            return (child.text or "").strip()

    return ""


def get_entry_link(entry):
    """Extract the URL from an RSS or Atom entry."""
    for child in entry:
        if child.tag.split("}")[-1] == "link":
            href = child.attrib.get("href")

            if href:
                return href.strip()

            return (child.text or "").strip()

    return ""


def parse_feed(xml_content, source_name):
    """Parse RSS 2.0 or Atom XML into a consistent record format."""
    root = ET.fromstring(xml_content)

    records = []

    entries = [
        element
        for element in root.iter()
        if element.tag.split("}")[-1] in ("item", "entry")
    ]

    for entry in entries:
        title = get_child_text(entry, "title")
        link = get_entry_link(entry)

        description = (
            get_child_text(entry, "description")
            or get_child_text(entry, "summary")
            or get_child_text(entry, "content")
        )

        published = (
            get_child_text(entry, "pubDate")
            or get_child_text(entry, "published")
            or get_child_text(entry, "updated")
        )

        if not title or not link:
            continue

        records.append({
            "title": title,
            "source_url": link,
            "description": description,
            "date_posted": published,
            "source": source_name,
        })

    return records


def fetch_rss(source: JobSource):
    """Fetch and parse one approved RSS source."""
    if not source.enabled or source.source_type != "rss":
        return []

    if not validate_source(source):
        logger.warning("Invalid source configuration: %s", source.name)
        return []

    request = Request(
        source.url,
        headers={"User-Agent": USER_AGENT},
    )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            content = response.read(MAX_FEED_SIZE + 1)

        if len(content) > MAX_FEED_SIZE:
            logger.warning("Feed exceeds maximum size: %s", source.name)
            return []

        records = parse_feed(content, source.name)

        logger.info(
            "Collected %s RSS records from %s",
            len(records),
            source.name,
        )

        return records

    except HTTPError as error:
        logger.error("RSS HTTP error for %s: %s", source.name, error.code)

    except URLError as error:
        logger.error("RSS connection error for %s: %s", source.name, error.reason)

    except ET.ParseError:
        logger.error("Invalid XML feed: %s", source.name)

    except TimeoutError:
        logger.error("RSS request timed out: %s", source.name)

    except OSError as error:
        logger.error("RSS network error for %s: %s", source.name, error)

    return []


def fetch_adzuna(source: JobSource):
    """Fetch South African job listings from the Adzuna JSON API."""

    if not source.enabled or source.source_type != "api":
        return []

    if not validate_source(source):
        logger.warning("Invalid API source configuration: %s", source.name)
        return []

    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")

    if not app_id or not app_key:
        logger.error("Adzuna credentials are missing from .env")
        return []

    params = {
        "app_id": app_id,
        "app_key": app_key,
        "results_per_page": 20,
        "what": "Data Analyst",
        "where": "South Africa",
        "content-type": "application/json",
    }

    request_url = f"{source.url}?{urlencode(params)}"

    request = Request(
        request_url,
        headers={"User-Agent": USER_AGENT},
    )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            content = response.read(MAX_FEED_SIZE + 1)

        if len(content) > MAX_FEED_SIZE:
            logger.warning("Adzuna response exceeds maximum size")
            return []

        payload = json.loads(content.decode("utf-8"))

        if not isinstance(payload, dict):
            logger.error("Unexpected Adzuna response format")
            return []

        results = payload.get("results", [])

        if not isinstance(results, list):
            logger.error("Adzuna results field is not a list")
            return []

        records = []

        for job in results:
            if not isinstance(job, dict):
                continue

            records.append({
                "title": job.get("title"),
                "company": job.get("company"),
                "location": job.get("location"),
                "description": job.get("description"),
                "source_url": job.get("redirect_url"),
                "date_posted": job.get("created"),
                "contract_time": job.get("contract_time"),
                "contract_type": job.get("contract_type"),
                "source": source.name,
            })

        logger.info(
            "Adzuna reported %s matching jobs; collected %s records",
            payload.get("count", "unknown"),
            len(records),
        )

        return records

    except HTTPError as error:
        logger.error("Adzuna HTTP error: %s", error.code)

    except URLError as error:
        logger.error("Adzuna connection error: %s", error.reason)

    except TimeoutError:
        logger.error("Adzuna request timed out")

    except (json.JSONDecodeError, UnicodeDecodeError):
        logger.error("Adzuna returned invalid JSON")

    except OSError as error:
        logger.error("Adzuna network error: %s", error)

    return []


def collect_all_sources(sources):
    """Collect records using registered provider collectors."""

    api_collectors = {
        "adzuna": fetch_adzuna,
    }

    all_records = []

    for source in sources:
        if not source.enabled:
            continue

        if not validate_source(source):
            logger.warning(
                "Skipping invalid source: %s",
                source.name,
            )
            continue

        if source.source_type == "rss":
            records = fetch_rss(source)

        elif source.source_type == "api":
            collector = api_collectors.get(source.provider)

            if collector is None:
                logger.warning(
                    "No API collector implemented for provider: %s",
                    source.provider,
                )
                continue

            records = collector(source)

        else:
            logger.warning(
                "No collector implemented for source type: %s",
                source.source_type,
            )
            continue

        all_records.extend(records)

    return all_records

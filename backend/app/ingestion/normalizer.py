import re
import html

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


SKILL_KEYWORDS = [
    "Python", "SQL", "PostgreSQL", "MySQL", "BigQuery",
    "Snowflake", "Microsoft Fabric", "Azure", "AWS",
    "Power BI", "Tableau", "Excel", "DAX", "dbt",
    "Apache Spark", "PySpark", "Kafka", "Airflow",
    "ETL", "ELT", "Machine Learning",
    "Data Modelling", "Data Modeling",
    "Data Warehousing", "Data Analysis",
]


CATEGORY_RULES = {
    "Data Engineering": [
        "data engineer", "etl developer", "data pipeline",
        "data platform",
    ],
    "Data Analytics": [
        "data analyst", "analytics analyst", "data analysis",
    ],
    "Business Intelligence": [
        "business intelligence", "bi analyst",
        "power bi developer", "tableau developer",
    ],
    "Data Science": [
        "data scientist", "machine learning",
    ],
    "Analytics Engineering": [
        "analytics engineer",
    ],
    "Database Development": [
        "database developer", "database administrator",
        "sql developer",
    ],
    "Data Architecture": [
        "data architect",
    ],
    "Data Governance": [
        "data governance",
    ],
}


LOCATION_ALIASES = {
    "cape town": "Cape Town",
    "johannesburg": "Johannesburg",
    "joburg": "Johannesburg",
    "pretoria": "Pretoria",
    "durban": "Durban",
    "paarl": "Paarl",
    "soweto": "Soweto",
    "gqeberha": "Gqeberha",
    "port elizabeth": "Gqeberha",
    "east london": "East London",
    "bloemfontein": "Bloemfontein",
    "polokwane": "Polokwane",
    "nelspruit": "Mbombela",
    "mbombela": "Mbombela",
    "george": "George",
    "stellenbosch": "Stellenbosch",
    "sandton": "Sandton",
    "midrand": "Midrand",
    "remote": "Remote - South Africa",
}


def clean_text(value):
    if not value:
        return ""

    value = html.unescape(str(value))
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value.strip()



def extract_location_data(value):
    """Extract location name and country from text or API data."""

    country = None

    if isinstance(value, dict):
        location_name = value.get("display_name", "")
        areas = value.get("area") or []

        if isinstance(areas, list):
            if any(
                str(area).strip().lower() == "south africa"
                for area in areas
            ):
                country = "South Africa"
    else:
        location_name = value or ""

    location = clean_text(location_name)
    location_lower = location.lower()

    for alias in sorted(LOCATION_ALIASES, key=len, reverse=True):
        if alias in location_lower:
            country = country or "South Africa"
            return LOCATION_ALIASES[alias], country

    if "south africa" in location_lower:
        country = "South Africa"
        return "South Africa", country

    return location or None, country



def normalise_location(value):
    if not value:
        return None

    location = clean_text(value).lower()

    for alias, standard_name in LOCATION_ALIASES.items():
        if alias in location:
            if alias == "remote":
                return "Remote - South Africa"

            return standard_name

    if "south africa" in location:
        return "South Africa"

    return clean_text(value)


def identify_category(title, description):
    text = f"{title} {description}".lower()

    for category, keywords in CATEGORY_RULES.items():
        if any(keyword in text for keyword in keywords):
            return category

    return "Other"


def extract_skills(title, description):
    text = f"{title} {description}".lower()
    found_skills = []

    for skill in SKILL_KEYWORDS:
        pattern = r"(?<!\w)" + re.escape(skill.lower()) + r"(?!\w)"

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills



def normalise_employment_type(value, text):
    combined = f"{value or ''} {text}".lower()

    if "contract" in combined or "contractor" in combined:
        return "Contract"

    if "part-time" in combined or "part time" in combined:
        return "Part-time"

    if "internship" in combined or "intern " in combined:
        return "Internship"

    if "temporary" in combined:
        return "Temporary"

    if "full-time" in combined or "full time" in combined:
        return "Full-time"

    return "Not specified"


def normalise_work_mode(value, text):
    combined = f"{value or ''} {text}".lower()

    if "remote" in combined:
        return "Remote"

    if "hybrid" in combined:
        return "Hybrid"

    if "on-site" in combined or "onsite" in combined:
        return "On-site"

    return "Not specified"



def parse_posted_date(value):
    if not value:
        return None

    try:
        parsed = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )
        return parsed.date()

    except ValueError:
        pass

    try:
        parsed = parsedate_to_datetime(value)

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed.date()

    except (TypeError, ValueError, OverflowError):
        return None



def normalise_job(raw_job):
    title = clean_text(raw_job.get("title"))
    description = clean_text(raw_job.get("description"))

    combined_text = f"{title} {description}"

    company_value = raw_job.get("company") or raw_job.get("company_name")

    if isinstance(company_value, dict):
        company_value = company_value.get("display_name")

    location, country = extract_location_data(
        raw_job.get("location")
    )

    employment_value = (
        raw_job.get("employment_type")
        or raw_job.get("contract_time")
        or raw_job.get("contract_type")
    )

    return {
        "title": title,
        "company": clean_text(company_value) or None,
        "location": location,
        "country": country,
        "category": identify_category(title, description),
        "employment_type": normalise_employment_type(
            employment_value,
            combined_text,
        ),
        "work_mode": normalise_work_mode(
            raw_job.get("work_mode"),
            combined_text,
        ),
        "description": description,
        "skills": extract_skills(title, description),
        "source": clean_text(raw_job.get("source")),
        "source_url": clean_text(raw_job.get("source_url")),
        "date_posted": parse_posted_date(
            raw_job.get("date_posted")
        ),
    }


import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

if not APP_ID or not APP_KEY:
    raise SystemExit(
        "Missing Adzuna credentials. Check ADZUNA_APP_ID "
        "and ADZUNA_APP_KEY in the root .env file."
    )

endpoint = (
    "https://api.adzuna.com/v1/api/jobs/za/search/1"
)

params = {
    "app_id": APP_ID,
    "app_key": APP_KEY,
    "results_per_page": 5,
    "what": "Data Analyst",
    "where": "South Africa",
    "content-type": "application/json",
}

url = f"{endpoint}?{urlencode(params)}"

request = Request(
    url,
    headers={"User-Agent": "DataJobsHub/1.0"},
)

print("Testing Adzuna API...")
print("Country code: za")
print("Search term: Data Analyst")
print("Location: South Africa")
print("Requests used by this script: 1")

try:
    with urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))

    results = payload.get("results", [])

    print("\nAPI connection successful!")
    print("Total results reported:", payload.get("count", "Unknown"))
    print("Results returned:", len(results))

    for index, job in enumerate(results, start=1):
        company = job.get("company") or {}
        location = job.get("location") or {}

        print(f"\nJob {index}")
        print("Title:", job.get("title", "Unknown"))
        print(
            "Company:",
            company.get("display_name", "Unknown")
        )
        print(
            "Location:",
            location.get("display_name", "Unknown")
        )
        print("Has application URL:", bool(job.get("redirect_url")))

except HTTPError as error:
    print("\nAdzuna returned HTTP error:", error.code)
    print("Response:", error.read().decode("utf-8", errors="replace")[:1000])

except URLError as error:
    print("\nConnection error:", error.reason)

except TimeoutError:
    print("\nThe API request timed out.")

except (json.JSONDecodeError, UnicodeDecodeError):
    print("\nThe API response was not valid JSON.")

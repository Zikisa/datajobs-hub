from backend.app.ingestion.collector import parse_feed

xml = b"""
<feed xmlns="http://www.w3.org/2005/Atom">
    <entry>
        <title>Junior Data Analyst</title>
        <link href="https://example.com/jobs/456" />
        <summary>SQL, Power BI and Excel required</summary>
        <published>2026-11-25T08:00:00Z</published>
    </entry>
</feed>
"""

jobs = parse_feed(xml, "Atom Test Source")

print("Jobs collected:", len(jobs))
print("Job details:", jobs)

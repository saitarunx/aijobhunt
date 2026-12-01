"""Daily job finder: scrape -> score -> save only NEW matches to today's CSV."""
import re
from datetime import date
from pathlib import Path

import pandas as pd
from jobspy import scrape_jobs

HERE = Path(__file__).parent
MASTER = HERE / "all_jobs.csv"  # every job ever seen, so each run shows only new ones

SITES = ["linkedin", "indeed", "naukri"]
TERMS = ["AI Engineer", "GenAI Engineer", "LLM Engineer", "Agentic AI Developer",
         "Python Full Stack Developer", "Python React Developer"]
LOCATION = "India"
MIN_SCORE = 5

MUST = ["python"]
BONUS = {"react": 2, "fastapi": 2, "django": 1, "llm": 3, "agent": 3, "mcp": 4,
         "graphql": 2, "apollo": 2, "rag": 2, "langchain": 2, "genai": 3}


def score(text: str) -> int:
    t = (text or "").lower()
    if not all(m in t for m in MUST):
        return 0
    # word-start match: "rag" must not hit "storage", but "agent" still hits "agentic"
    return sum(w for k, w in BONUS.items() if re.search(r"\b" + k, t))


def scrape() -> pd.DataFrame:
    frames = []
    for site in SITES:
        for term in TERMS:
            try:  # one blocked site must not kill the whole run
                frames.append(scrape_jobs(site_name=site, search_term=term, location=LOCATION,
                                          country_indeed="India", results_wanted=30, hours_old=48,
                                          fetch_description=True, verbose=0))
            except Exception as e:
                print(f"skip {site}/{term}: {e}")
    return pd.concat(frames) if frames else pd.DataFrame()


def main():
    jobs = scrape()
    if jobs.empty:
        print("no jobs fetched")
        return
    jobs = jobs.drop_duplicates(subset=["job_url"]).drop_duplicates(subset=["title", "company"])
    jobs["score"] = (jobs["title"].fillna("") + " " + jobs["description"].fillna("")).map(score)
    jobs = jobs[jobs.score >= MIN_SCORE]

    # reposts come back under new URLs, so also treat a known (title, company) as seen
    old = pd.read_csv(MASTER) if MASTER.exists() else pd.DataFrame(columns=["job_url", "title", "company"])
    seen_pairs = set(zip(old.title, old.company))
    is_new = ~jobs.job_url.isin(set(old.job_url)) & ~pd.Series(
        [p in seen_pairs for p in zip(jobs.title, jobs.company)], index=jobs.index)
    new = jobs[is_new].sort_values("score", ascending=False)
    cols = ["score", "title", "company", "location", "site", "date_posted", "job_url"]
    new[cols].to_csv(HERE / f"new_jobs_{date.today()}.csv", index=False)
    new[cols].to_csv(MASTER, mode="a", header=not MASTER.exists(), index=False)
    print(f"{len(new)} new matching jobs -> new_jobs_{date.today()}.csv")


assert score("Python FastAPI React MCP agent") == 11 and score("Java only") == 0
assert score("python storage average leverage") == 0 and score("python agentic RAG") == 5

if __name__ == "__main__":
    main()

# Job Hunt Automation

Goal: land a **Python Full-Stack (React) / AI Engineer** job within 30 days (started 2026-12-01).
Profile: Python, FastAPI/Django, React, GraphQL/Apollo, LLM apps, MCP servers, AI agents & workflows.

---

## 0. Fresh setup (new machine / new person) – start here

Needs: Windows, Python 3.10+, Git, Google Chrome.

```powershell
# 1. Get this repo
git clone https://github.com/saitarunx/aijobhunt.git D:\AI\job-hunt
cd D:\AI\job-hunt

# 2. Job finder
pip install -U python-jobspy pandas
python find_jobs.py                     # first run, creates new_jobs_<date>.csv

# 3. Download the LinkedIn bot (separate open-source project, NOT stored in this repo)
git clone --depth 1 https://github.com/GodsScion/Auto_job_applier_linkedIn.git linkedin-bot

# 4. Apply our search + safety settings to it
Copy-Item bot-config\search.py, bot-config\settings.py linkedin-bot\config\ -Force

# 5. Install the bot's dependencies
cd linkedin-bot
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Then:
- Fill in **your own** details in `linkedin-bot/config/personals.py`, `questions.py`, `secrets.py` (see section 2). These stay on your PC – `linkedin-bot/` is git-ignored on purpose.
- Schedule the daily finder (optional):
  ```powershell
  $a = New-ScheduledTaskAction -Execute (Get-Command python).Source -Argument "find_jobs.py" -WorkingDirectory "D:\AI\job-hunt"
  Register-ScheduledTask -TaskName "JobHunt-Daily" -Action $a -Trigger (New-ScheduledTaskTrigger -Daily -At 8:00am) -Settings (New-ScheduledTaskSettingsSet -StartWhenAvailable)
  ```

**What's in git vs. not:** code, README and `bot-config/` are in git. Job CSVs (regenerated daily) and `linkedin-bot/` (third-party code + your password/personal data) are **not**.

---

## 1. What's in this folder

| Path | What it does | Status |
|---|---|---|
| `find_jobs.py` | Scrapes LinkedIn + Indeed + Naukri (India), scores each job against your skills, saves **only new** matches | ✅ Working, scheduled daily 8am |
| `new_jobs_YYYY-MM-DD.csv` | Today's new matches, best score first | Created each run |
| `all_jobs.csv` | Every job ever seen (so you never see one twice) | Grows each run |
| `bot-config/` | Our edited `search.py` + `settings.py` for the LinkedIn bot (no personal data) | ✅ In git |
| `linkedin-bot/` | Open-source LinkedIn Easy Apply bot ([GodsScion/Auto_job_applier_linkedIn](https://github.com/GodsScion/Auto_job_applier_linkedIn)) | ⚠️ Configured, deps not installed, personal data not filled |

### How the job finder scores jobs
- Must mention **python**, otherwise score = 0
- Points: `mcp` 4 · `llm`, `agent`, `genai` 3 · `react`, `fastapi`, `graphql`, `apollo`, `rag`, `langchain` 2 · `django` 1
- Kept if score ≥ 5. Tune `TERMS`, `LOCATION`, `BONUS`, `MIN_SCORE` at the top of `find_jobs.py`.

### LinkedIn bot settings already applied
- Search terms: AI Engineer, GenAI Engineer, LLM Engineer, Agentic AI Developer, Python Full Stack Developer, Python React Developer, Python Developer, Full Stack Developer
- Location India · Past 24 hours · Most recent · Easy Apply only · random term order
- Safety: 5 applications per term (~25/day), `click_gap = 3`, `close_tabs = True`
- **Dry run ON** (`stop_before_submit = True` in `config/settings.py`) – fills forms but doesn't submit

---

## 2. How to run

### Job finder (already automatic)
- Runs daily at 8:00 via Windows Task Scheduler task **`JobHunt-Daily`** (runs at next boot if PC was off).
- Manual run: `python D:\AI\job-hunt\find_jobs.py`
- Stop it: `Unregister-ScheduledTask -TaskName JobHunt-Daily`

### LinkedIn bot – one-time setup (you must do these)
1. **Install dependencies** (blocked for Claude, run yourself):
   ```
   cd D:\AI\job-hunt\linkedin-bot
   py -3 -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. **Replace the author's personal data** (otherwise it's sent with your applications!):
   - `config/personals.py` – name, phone, city
   - `config/questions.py` – years of experience, current & expected CTC (₹), notice period, headline, summary, cover letter, website/LinkedIn URLs
   - `config/search.py` – `current_experience` (your years) and `did_masters`
3. **Resume**: save as `linkedin-bot/all resumes/default/resume.pdf`
4. **Login**: either fill `config/secrets.py` (plain-text password – careful) or set `safe_mode = False` in `config/settings.py` to use your own logged-in Chrome profile (close Chrome first).

### LinkedIn bot – running
1. Double-click `linkedin-bot\start.bat` → control panel at http://127.0.0.1:5000
2. **First run = dry run**: watch it fill 2–3 applications, check the answers.
3. If answers look right, set `stop_before_submit = False` in `config/settings.py`.
4. Run once a day. **Do not exceed ~25 applications/day** – LinkedIn can restrict your account.

### Your daily routine (~1 hour)
1. Open today's `new_jobs_*.csv`
2. Let the bot handle LinkedIn Easy Apply
3. Manually apply to top Naukri/Indeed/company-site jobs
4. For score ≥ 15: message the recruiter or an engineer there (referrals beat volume)

---

## 3. How many Claude tokens does it use daily?

**Running it daily uses zero Claude tokens.**

| Piece | Uses Claude? | Cost |
|---|---|---|
| `find_jobs.py` (Task Scheduler) | No – plain Python | Free |
| LinkedIn bot (Selenium) | No | Free |
| Bot's optional AI answers (`use_AI` in `config/secrets.py`) | No – uses OpenAI/Gemini/**Ollama** | Off by default. Use Ollama (local) for free |

Claude tokens are spent **only** when you open Claude Code to change or extend things. Rough guide:

| Task | Model | Approx. usage |
|---|---|---|
| Change a search term / score weight | Haiku or do it yourself | Tiny |
| Summarize today's CSV / logs | `haiku-worker` | Small |
| Add a feature (Telegram alert, Naukri bot) | Sonnet | Medium |
| New architecture / stuck on bug | Sonnet + Opus advisor / plan mode | Large |
| This setup session (long, many tools, advisor) | Mixed | Large – don't repeat it daily |

Avoid: asking Claude to "run and read the jobs" every day, `/loop`, or cloud `/schedule` – those burn tokens on work Task Scheduler does for free.

---

## 4. Low-token workflow (skills & settings)

| Tool / skill | Use it for |
|---|---|
| **`haiku-worker` agent** (`~/.claude/agents/haiku-worker.md`) | Small jobs: "use haiku-worker to count today's jobs by site", summarize logs, find a config value |
| **Sonnet (default)** | Normal coding |
| **Plan mode (Shift+Tab) → Opus** | Big new features – plan once, then Sonnet builds |
| **`/advisor opus`** | Only on complex tasks; turn off (`/advisor`) for small sessions |
| **`ponytail` skill** | Smallest-diff answers, short replies |
| **`/clear` between tasks** | Each advisor/subagent call re-sends the whole history – short sessions are cheap |
| **Edit config yourself** | Changing a word in `search.py` costs 0 tokens if you do it in Notepad |
| **Don't paste CSVs into chat** | Ask for counts/top-10 via `haiku-worker` instead |

Optional: to make Claude route small tasks to Haiku automatically, add this to `C:\Users\pc\.claude\CLAUDE.md` yourself (Claude isn't allowed to edit it):

```markdown
# Model routing (standing instruction)
- Small, mechanical sub-tasks: delegate to the `haiku-worker` subagent. This counts as my explicit request to spawn it.
- Medium tasks: do them yourself on Sonnet.
- Complex tasks: call the Opus `advisor` before committing to an approach and before declaring done.
```

---

## 5. Risks & next steps

**Risks**
- LinkedIn may restrict accounts that use automation (the bot uses `undetected-chromedriver`). Keep ≤ 25/day, watch the first runs.
- `secrets.py` stores your password in plain text – prefer `safe_mode = False` with your own Chrome profile.
- LinkedIn sometimes rate-limits the job finder (HTTP 429); if LinkedIn counts drop to 0, reduce `TERMS`.

**Possible next steps**
- Telegram/email daily digest of top jobs (also tells you if the 8am run failed)
- Naukri auto-apply
- Tailored resume per job (Resume-Matcher / RenderCV)
- Wrap the whole pipeline as an **MCP server + React dashboard** → portfolio project for interviews

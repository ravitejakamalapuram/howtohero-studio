# Job: daily build run

Git owns this job. The routine only says "clone the repo and follow this file".

| Setting | Value |
| --- | --- |
| Where it runs | A Claude scheduled routine ("How To Hero daily build run"), cloud container with the full-access environment |
| When | Every day 11:03 Asia/Kolkata (`CRON_TZ=Asia/Kolkata 3 11 * * *`), after the morning Telegram approvals |
| Model | Sonnet (about $0.8 for 2 videos) |
| Environment | `INBOX_URL`, `INBOX_TOKEN`; optional `HTH_ADVISOR_KEY`. Network: npm, PyPI, GitHub, Hugging Face (Kokoro), Edge TTS, Drive upload (see `SETUP.md`); `generativelanguage.googleapis.com` for the Gemini voice of the format experiment (`flow.json` `experiment`, SKILL.md step 0d; the full-access environment adds `GEMINI_API_KEY` by itself, optional extra keys in `GEMINI_API_KEYS`) |
| Needs | A real Linux box: Node 22, Python 3, ffmpeg, Chromium, Noto fonts. Run `ops/bootstrap.sh` first |

## The routine prompt (paste this, nothing else)

```
You are the daily How To Hero build run. Clone https://github.com/ravitejakamalapuram/howtohero-studio into /home/user/howtohero-studio (git clone --depth 1, 10 minute timeout; add_repo only if available), then follow /home/user/howtohero-studio/ops/jobs/build.md. INBOX_URL and INBOX_TOKEN are already in the environment; never write them or an upload link into the repo, an item, a commit or your reply.
```

## Steps

1. `cd /home/user/howtohero-studio && ops/bootstrap.sh && . ops/env.sh && ops/doctor.sh`. Stop and say what is missing if doctor fails on a required line. (It reinstalls apt, pip and npm packages every time, so it needs the network listed in `SETUP.md` plus the apt mirrors, github.com, Playwright's CDN; ideally make it the cloud environment's setup script so it runs once, cached.)
2. Read `.claude/skills/how-to-hero-video/SKILL.md` and follow "Build run", "Worker steps" and "Build one video" exactly (and `NEWS.md` "Build a story" for news cards). The run's limits come from `python3 .claude/skills/how-to-hero-video/jobsettings.py` (the owner's Inbox card "How To Hero · Jobs"; `flow.json` holds only defaults and the pipeline, style and voice tables). Fix rejected videos first (`FIXES.md`). Claim each approved card before building it; news first; at most `build.maxPerRun` videos. Propose no new ideas or stories. Save each video's recipe zip to Drive (SKILL.md says how); git is not written to. Post nothing.
3. If the first Inbox call is refused or an upload fails, stop and say exactly what failed.
4. Reply with SKILL.md's final reply.

# Setup: keys and running the jobs anywhere

This page lists every key the How To Hero jobs use, where each one lives today and how to make a new one. Use it to move a job to another AI platform (ChatGPT, Codex, Gemini, another Claude account) or to rotate a key. Real values are never written in this repo.

## The jobs and the keys they need

| Job | Runs on today | Keys |
| --- | --- | --- |
| Daily scout (`SCOUT.md`) | Claude scheduled task, 05:47 IST | `INBOX_URL`, `INBOX_TOKEN`, optional `HTH_ADVISOR_KEY` |
| Daily growth to-dos (`ops/jobs/growth.md`) | Claude scheduled task, 07:17 IST | `INBOX_URL`, `INBOX_TOKEN` |
| Daily build run (`SKILL.md` "Build run") | Claude scheduled task, 11:03 IST | `INBOX_URL`, `INBOX_TOKEN`, optional `HTH_ADVISOR_KEY` |
| Auto-publisher (`social-media-publisher/scheduler/publisher/publish.py`) | GitHub Actions (`publish.yml`), 3 times a day | `INBOX_URL`, `INBOX_TOKEN`, `SOCIAL_URL`, `SOCIAL_TOKEN` |
| Daily stats (`social-media-publisher/scheduler/publisher/stats.py`) | GitHub Actions (`stats.yml`), once a day | same four as the publisher |

The scout and the build run only talk to the Inbox. Video uploads also go through the Inbox: `inbox.sh up` asks it for a one-time Drive upload link (`uploadUrl`), so the build run needs no Google or Drive key of its own. Only the publisher talks to Social Media Publisher.

## What each key is

- **`INBOX_URL`**: the Inbox web app's API link (the `/exec` URL, no login). The same for every job.
- **`INBOX_TOKEN`**: a client token for the Inbox. Each job or platform gets its own, with its own name.
- **`SOCIAL_URL`**: the Social Media Publisher web app's `/exec` URL.
- **`SOCIAL_TOKEN`**: a client token for Social Media Publisher. Only the publisher needs one.
- **`HTH_ADVISOR_KEY`**: an Anthropic API key (console.anthropic.com > API keys) for `advisor.py`, the second opinion at the scout's cards and each script (`SKILL.md` "Advisor"). Optional: without it, or once the credits run out, the jobs ask a stronger model in-session instead. Use this name, never `ANTHROPIC_API_KEY`, which Claude Code itself would pick up and bill.

Keys that stay inside the two Apps Script projects (Script Properties) and never go to a job: `TELEGRAM_BOT_TOKEN` (Inbox), and the YouTube, Meta and LinkedIn app secrets and sign-ins (Social Media Publisher). Moving a job to another platform never touches them.

## Where they live today

- **Scout and build run:** environment variables of the Claude cloud environment the scheduled tasks run in (`INBOX_URL`, `INBOX_TOKEN`, `HTH_ADVISOR_KEY`).
- **Publisher:** repository secrets in this repo (Settings > Secrets and variables > Actions): `INBOX_URL`, `INBOX_TOKEN`, `SOCIAL_URL`, `SOCIAL_TOKEN`.
- **Admin tokens** for both apps stay with the owner. They are only for making and revoking tokens.

GitHub secrets can only be read by GitHub Actions runs in this repo. A Claude, ChatGPT or other hosted scheduled task can't read them, so each platform needs the keys pasted into its own secret store or task prompt.

## Make a token for a new platform

Give every platform its own named token, so one can be revoked without breaking the others.

1. With the Inbox admin token, call `{"action":"createToken","token":"<admin token>","name":"scout-chatgpt"}`. The new token is shown once; paste it straight into the new platform. (See the inbox repo's `docs/FAQ.md`, "Tokens and safety".)
2. For Social Media Publisher (publisher only), the same call with its admin token.
3. To rotate or cut off a platform: `revokeToken` with its name, then make a new one. Nothing else stops working.

**Warning:** don't use `createTokenForClaude` in the Apps Script editor for this. It deletes every existing token named "claude", which breaks the running Claude tasks and the publisher secret if they share that name.

## Running the scout or build run on another platform

The job instructions are plain Markdown and work for any agent:

- Scout: `.claude/skills/how-to-hero-video/SCOUT.md` (with `NEWS.md` "Finding stories").
- Build run: `.claude/skills/how-to-hero-video/SKILL.md` "Build run" (with `NEWS.md` "Build a story").
- Numbers (cards per day, videos per run): `flow.json` next to them (checked by `node pipeline2/flow.mjs check`).

A task prompt on the new platform only needs: "Clone `howtohero-studio`, set `INBOX_URL` and `INBOX_TOKEN` from the secrets, and follow `<file>`." The `.claude/skills` folder name is only where Claude looks; other agents just read the files.

What the platform must provide:

- **Scout:** web browsing to read sources, and a shell with `bash`, `curl` and `python3` (for `inbox.sh` and `dupcheck.py`). It builds nothing, so it is light.
- **Build run:** a real Linux machine, not just chat. It needs Node and `npx`, Python 3 with `pip`, `ffmpeg`, and Chromium (HyperFrames renders in it), about 2 GB of disk, and minutes of CPU per video. A chat-only scheduled task (for example ChatGPT's) can't render videos; the build needs an agent with a container, such as Claude Code or Codex.
- **Network access** to: the Inbox (`script.google.com`, `script.googleusercontent.com`), Drive uploads (`www.googleapis.com`), npm (`registry.npmjs.org`), PyPI (`pypi.org`, `files.pythonhosted.org`), Hugging Face for the Kokoro voice (`huggingface.co` and its file CDN), and the news and science sites the scout reads.

Run one platform at a time for each job. Two build runs won't build the same card (the claim prevents it), but two scouts would propose twice as many cards.

## A new machine, from a fresh clone

```
git clone https://github.com/ravitejakamalapuram/howtohero-studio && cd howtohero-studio
ops/bootstrap.sh            # pinned Python 3.13 tools into ops/.venv (add --anaadi for the Telugu voice; its torch and coqui-tts are version-ranged, not exact)
. ops/env.sh                # PATH, HYPERFRAMES_PYTHON
cp .env.example .env        # fill the values in, then:  set -a; . ./.env; set +a   (or set them in the cloud environment)
ops/doctor.sh               # says what is still missing; prints names, never values
```

Then run a job by following `ops/jobs/scout.md` or `ops/jobs/build.md`; they hold the schedule, the environment and the routine prompt. What is not in git (art, the 1.5 GB voice checkpoint, Google-side state) is listed in `ops/ASSETS.md`. The publisher, stats and weekly report run in GitHub Actions and only need the four repo secrets.

## Before a new YouTube channel posts anything

Do these once per channel, in YouTube Studio with that channel selected (check the name under the picture on the left; one Google account can hold several channels, and the switcher lists them by Google account).

1. Settings, Channel, Feature eligibility: "2. Intermediate features" must say **Enabled**. If it says Eligible, press Verify phone number there and enter the code. Verification counts per channel, not per Google account; one phone can verify two channels a year. Without it every custom thumbnail fails with 403 "doesn't have permissions to upload and set custom video thumbnails" while the video still posts (Anaadi, 25-27 Nov 2026: verified the wrong channel first).
2. Connect the channel to Social Manager under its own account name (`connectYouTubeAccount`, see the Social Manager FAQ) and add it to `platforms/youtube.json` `channels`.
3. Post one test video, then read the job's `warnings`: they must be empty. A thumbnail or playlist warning means a step above was missed.

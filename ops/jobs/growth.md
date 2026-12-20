# Job: daily manager run (growth to-dos, comment replies, promotion)

One run a day. This is the social media manager for every channel: it reads where each one stands, checks what the platforms currently reward, and hands the user a short, deduplicated list of to-dos in the Inbox, each one a step only the user can do (see 4b). It also drafts the replies to viewer comments on every channel, writes one promotion pack a week, and watches the festival calendar for the two Telugu channels. It adds at most a few new to-dos, closes the ones that are done or stale, and never builds a video or posts anything. Settings a browser can change are done in the user's Chrome when this run has it (4b), otherwise named in the final reply.

The user's rule (26 Nov 2026): the manager gives the user tasks; the user does not chase the manager. So anything a job or Claude in the user's Chrome could do itself is not a to-do. This run cannot change git, so name code changes in the final reply instead, for a thread to pick up; the same goes for Chrome work it could not do (4b).

Git owns this job. The scheduled task only says "clone the repo and follow this file", so changing the job means changing git.

| Setting | Value |
| --- | --- |
| Where it runs | A Claude scheduled task ("Daily growth tasks"), cloud container with the environment that holds the Inbox keys |
| When | Every day 07:17 Asia/Kolkata (`CRON_TZ=Asia/Kolkata 17 7 * * *`). Once a day on purpose: platform advice changes over weeks, so more runs would mostly repeat. To run more often, change only the task's schedule; the caps below keep the list short |
| Model | The project's model |
| Environment | `INBOX_URL`, `INBOX_TOKEN` |
| Needs | `bash`, `curl`, `python3`, web access. It builds nothing |

The file keeps the name `growth.md` and its to-dos keep `source` "growth", because the scheduled task and the to-do history point at them.

## The task prompt (paste this, nothing else)

```
Daily growth tasks run. Clone https://github.com/ravitejakamalapuram/howtohero-studio into /home/user/howtohero-studio (git clone --depth 1, 10 minute timeout), then follow /home/user/howtohero-studio/ops/jobs/growth.md. INBOX_URL and INBOX_TOKEN are already in the environment; never print them or write them into the repo, an item or a commit.
```

## What this job does not do

The other jobs already cover these, so leave them alone: video ideas and news cards (the daily scout), which formats and hooks win and the weekly numbers (the Monday `learn` card, `publisher/learn.py`) and collecting stats (`stats.py`). YouTube Studio's own ideas, niche outliers and title suggestions come from the weekly Chrome job `ops/jobs/studio.md` (cards with `source` `yt-studio`). The exceptions are the breakout follow-ups of step 2b, the viewer-ask ideas of step 2c and the weekly lookahead of step 4a. A to-do may point at one of them ("approve the 19 Chinni Slokalu cards waiting"), never redo it. Never propose pausing or cutting back a channel: How To Hero gets the focus, the others keep their current routine.

## Numbers

| Name | Value | Why |
| --- | --- | --- |
| New to-dos per run | at most 3 | Each pending to-do is a Telegram message |
| Open growth to-dos | at most 6 | Telegram shows only 20 unanswered messages, oldest first, so to-dos must not crowd out video approvals. At the cap, add only by replacing a lower priority one |
| How To Hero share | at least 2 of every 3 new to-dos; a run that adds 1 or 2 adds at least 1 for How To Hero, unless it has no worthwhile candidate | The agreed plan focuses on it |
| Stale after | 14 days pending (by `createdAt`) | An undone to-do that old was not wanted, and it holds a Telegram slot |
| Viewer-ask cards | at most 3 new per run and 6 pending (`data.origin` "viewer"); lookahead ideas at most 3 per Sunday; neither counts as a to-do | Each pending card is a Telegram message |
| Web searches | at most 8 for steps 3 and 4, plus at most 2 for the festival watch, plus at most 4 more on Sundays for the lookahead. plus at most 1 per viewer-ask card. Reply fact-checks are not counted | Keeps the run cheap |

## Steps

Call the Inbox with `I=.claude/skills/how-to-hero-video/inbox.sh; $I call '<json>'` (it adds the token). If the first call is refused, stop and say exactly what failed.

### 1. Read where things stand

- `{"action":"channels"}`: per channel `followers`, `stats`, `totals`, `posted`, `queue`, `daysSinceLast`, `icon`.
- `{"action":"channelConfig"}`: where each channel posts (`postTo`) and is measured (`statsFrom`; empty means it falls back to `postTo`).
- The newest weekly card per channel: `{"action":"list","type":"flow-tune","order":"newest","limit":5}`; read its summary for what wins (there may be none yet).
- Every growth to-do so far, in any status: `{"action":"list","type":"todo","source":"growth","order":"newest","limit":1000}`. This is the memory of the job. "Open" below means status `pending`.

### 2. Close what is finished

For each open growth to-do (status `pending`):

- If its `data.doneWhen` can be checked from step 1 (for example "How To Hero Instagram followers at least 150" or "Chinni Slokalu has 0 cards pending"), and it is now true, set it `done` with `note` "done: <what you saw>".
- If its `createdAt` is more than 14 days ago, set it `archived` with `note` "stale: not picked up in 14 days".
- If a newer to-do replaces it (step 4, at most one a run), set it `archived` with `note` "replaced by <new title>".

Use `{"action":"update","id":"<id>","ifVersion":<version>,"set":{...}}`. On `version_conflict`, read the item again and retry once. Never touch to-dos that other jobs added, except the breakout to-dos of step 2b.

### 2b. Follow up breakouts

The stats run (owner setting `statsTime`, 06:53 IST by default; its last step is this check, so a stats run after this job means its breakouts wait for tomorrow's run) adds a to-do with id `breakout-<video id>-<platform>` and `data.breakout` (`item`, `platform`, `views`, `usual`, `times`) when a video posted in the last 3 days has far more views than its channel usually gets (owner settings `breakoutRatio`, `breakoutMinViews` on the Studio publisher card). Read open ones with `{"action":"list","type":"todo","status":"pending","order":"newest","limit":1000}` and keep those whose `id` starts with `breakout-`.

For each, read the video (`{"action":"get","id":"<data.breakout.item>"}`): its title, summary, `data.series`, `data.topic`, hook and the channel's rules. First check it was not followed up already: list `{"action":"list","type":"idea","order":"newest","limit":1000}` once per run (save it to a file and filter it with python3; don't read every card) and look for cards whose `data.followUpOf` is this video, in any status. If there are any, set its breakout to-dos `done` with `note` "follow-ups: <those ids>" and draft nothing (a video can break out on a second platform a day later, or a run can stop after adding ideas). Otherwise draft up to 3 follow-ups that keep what won (the same subject, series or hook shape) and change one thing each, so they are not repeats:

- How To Hero: up to 3 `idea` cards exactly as SCOUT.md step 4 writes them, run through `dupcheck.py` and the advisor like any idea, with `data.followUpOf` = the breakout video id and `data.why` starting "Follow-up to a breakout (<times>x usual views)". Approving one starts a build through the existing approve hook.
- Chinni Slokalu: up to 3 `idea` cards in the form the Chinni build job reads, with `data.app` "Chinni Slokalu" and the same `data.followUpOf`.
- Anaadi (and any channel without a build routine): up to 3 `idea` cards with `data.app` set, the series in `data.series` and `data.followUpOf`; list them in the final reply under "Builds for a thread", because nothing builds them on approval.

A video that broke out on several platforms has one to-do per platform: group them by `data.breakout.item`, draft once for the video, and set every one of its breakout to-dos `done` with `note` "follow-ups: <the ids added>" (fewer than 3 when `dupcheck.py` or the advisor drops some). These cards do not count toward the caps of step 4, and are one of the exceptions to "this job writes no video ideas" (see above). Never draft more than 3 per video, and never for a video whose breakout to-dos are all closed.

### 2c. Track what viewers ask for (and tell them when it is made)

Viewers ask for videos in comments ("do the nine gems too", "what about Avadhuta"). Each such ask becomes an idea card, so none is lost, and the viewer gets a reply when it is made. This step reads the replies that earlier runs drafted and posted.

1. **Collect.** List `{"action":"list","type":"reply","order":"newest","limit":1000}` once (save to a file, filter with python3). Take every reply whose `data.tag` is `idea` or `question`, which has `data.replied` (the first reply was posted) and no `data.ask`, and whose comment asks for something not yet covered: a new topic, a deeper look ("tell us more about Shani"), a part 2. Skip answered questions and questions that only need a fact (the reply is enough). Skip asks outside the channel's scope (other religions' afterlife on Anaadi, say) and asks already linked: any `idea`, `story` or `video` item whose `data.asks` holds that reply id. After deciding each one, set `data.ask` on the reply item to `card:<id>` or `declined:<why>` (`get`, then `update` with the whole `data` and `ifVersion`), so it is not judged again.
2. **Ledger.** Several viewers asking the same thing share one card. For each ask, first look for an existing card that covers it (`dupcheck.py`, any status, plus its `data.asks`); if one does, add the ask to it. Otherwise add an `idea` card (same shape as SCOUT.md step 4, `source` "growth", `data.app` the channel, `data.origin` "viewer", English `data.topic`, sources required, scripture claims marked verified or not) with `data.asks` = a list of `{"replyId","commentId","platform","account","videoId","author"}` taken from the reply item's `data`. Run it through `dupcheck.py` and the advisor like any idea. Make the card a long-form (16:9, 6 to 9 minutes, `data.format` "long") by default, since watch hours need it; fold related asks into one card, and cut Shorts from its chapters later. Every list or group in it gets a chart (`data.chart`: a table, family tree, map or numbered board) built up one row at a time with the current row highlighted, at most 5 to 9 items per chapter, a recap after every 3 new names and one full chart at the end: the owner loses interest when a video piles on names with nothing to hold them (20 Dec). At most 3 new viewer-ask cards per run; they do not count toward the 3 to-dos. Never promise a date in a reply.
3. **Close the loop.** List `idea`, `story` and `video` items with a non-empty `data.asks`. The build turns the card itself into the video (same id, same data), so the loop closes when that item is `posted`; for a channel with no build routine (Anaadi), match a posted video by `data.topic` and read it to be sure. Per run: at most 5 ask-fulfilled replies, oldest ask first; one per `commentId` and one per author per video (mark the others' `closed` "dup"). For each ask without `closed`, add a reply item that answers the original comment: `{"action":"add","id":"reply-ask-<idea id>-<n>","type":"reply","status":"pending","source":"growth","title":"Reply to <author> on <video title> (your ask is made)","summary":"💬 <author>: <comment>\n\n↩️ Draft reply: <reply>","data":{"app":..., "icon":"💬","platform":...,"account":...,"commentId":...,"author":...,"comment":...,"videoId":...,"videoTitle":...,"reply":"<reply>","tag":"ask-fulfilled"}}`, where `<n>` is the ask's index in `data.asks` (asks are only appended) and the other fields are copied from the original reply item. The reply is one or two sentences in the viewer's language, worded differently each time: "You asked for X. It is up now: <title>, <link>." On Instagram name the video instead of linking. The publisher posts it on approval, and a text different from the first reply is posted as a second reply under the same comment (never reuse the first text). Then set `data.asks[i].closed` to the new reply item id on the card (`get`, then `update` with the whole `data` object: `update` replaces it). On `conflict` the reply item already exists: only set `closed`. A rejected ask-fulfilled reply is never redrafted (SKILL.md "Comment replies").
4. **When an ask is declined** (out of scope, cannot be sourced), add nothing beyond the `declined:` marker of step 1.

### 3. Check what the platforms reward now

Find the current monetisation thresholds and recent official advice. Prefer official sources: YouTube Help and the Creator Insider channel, the YouTube Official Blog, Instagram's @creators and the Instagram blog, Meta for Creators and the Facebook Help Centre. Use third-party articles only to find an official page, never as the source of a threshold. Thresholds to confirm each run, because they change:

- YouTube Partner Programme: the lower tier (fan funding) and the full tier (ad revenue), both the watch hours route and the Shorts views route.
- Instagram: the follower and age bars for Gifts, Subscriptions and the bonus or creator programmes open in India.
- Facebook: content monetisation and Stars eligibility in India.

### 4. Pick at most 3 new to-dos

For each channel and each platform it posts to, compare where it stands with the nearest threshold and ask: what one action this week moves it closest? Good to-dos are concrete, doable in one sitting (mostly by Claude in the user's Chrome, see 4b), and tied to a number: "Turn on the YouTube channel trailer and add a subscribe end screen to the 5 top Shorts", not "post consistently".

Drop a candidate when:

- an open or done growth to-do already says the same thing for the same channel and platform (compare meaning, not words), unless the number it fixed has gone back down;
- a `rejected` one, or one archived as "stale", says the same thing (the user did not want it; read its `note` for why). One archived as "replaced" does not block;
- it is a video idea, a weekly report or stats work (see "What this job does not do");
- it needs breaking a platform's rules (buying followers, follow-for-follow, automatic follows or likes, engagement pods, reuploading others' content);
- a job, a code change or Claude in Chrome could do it without the user (then it is not the user's task: do it or name it in the final reply, see 4b).

Rank the rest: P1 moves a threshold this month, P2 helps within the quarter, P3 is nice to have. Keep at least 2 of every 3 for How To Hero. If 6 growth to-dos are already open, add one only if it beats the lowest ranked open one, and archive that one in step 2's way. Zero new to-dos is a fine result.

### 4b. Who does each step (Claude first, the user only for the last click)

The user's standing rule (26 Nov 2026): every step a browser can do is Claude's, done in the user's own Chrome (Claude in Chrome, signed in to every channel). A to-do hands the user only what a browser agent may not or cannot do:

- a Google or Meta permission screen (OAuth "Allow" or "Continue", the account or brand-channel picker inside it), accepting a site's terms, or creating an account or profile;
- copying or pasting a secret (token, password, one-time code);
- phone-only actions (pinning Instagram posts; Instagram web has no pin);
- content decisions (approving Chinni Slokalu or any other video stays the user's), and anything that publishes content: Claude never posts publicly from Chrome.

Everything else (YouTube Studio settings, featured channels, related videos, playlists, Cloud console switches, Apps Script runs, Script properties, following accounts on a profile that exists) is "Chrome work", and Chrome work is never a to-do:

1. If this run has the Chrome tools (ToolSearch `mcp__claude-in-chrome__`), do the Chrome work now and list what changed in the final reply.
2. Without them (the usual scheduled cloud run), list the Chrome work in the final reply under "Chrome work for a thread", with the channel and exact steps, and add no to-do for it. It does not count toward the caps.
3. Only a user-only step left over becomes a to-do, written as one line of clicks naming the page ("On threads.com in Chrome, press Join"). A Google sign-in link from `connectYouTube` lasts 10 minutes, so a Claude thread opens it while the user is there; never paste one into a to-do.

### 4a. Standing checks (they share the cap of 3 new to-dos)

- **Related video, Mondays.** YouTube lets each Short link one related video, only in Studio (there is no API, and the channel needs advanced features turned on). On Monday, for How To Hero, pick this week's best Short by day-7 views (from the weekly card or `channels`) and set it as the related video on the Shorts posted in the last 7 days. This is Chrome work (4b), not a to-do.
- **Promotion pack, Thursdays.** Follow `ops/PROMO.md`: no How To Hero pack while Reddit and X are off (PROMO.md); add a pack for Anaadi or Chinni Slokalu only in a week when a festival to-do (below) is open for it. Such a pack holds only its THREADS post (no REDDIT or X block); the Anaadi Threads profile (@anaadikatha) and How To Hero's (@howtohero.official) both exist. A pack the user rejects with a note changes the next ones as the note says; two packs archived as stale in a row mean stop writing them and say so in the final reply.
- **Festival watch, every run.** Anaadi and Chinni Slokalu ride festivals the way How To Hero rides news. Look up the Hindu festivals of the next 14 days on drikpanchang.com (name the page in `sources`; never take a date from memory). Only 3 to 14 days ahead, because a to-do older than 14 days is archived as stale. Chinni Slokalu posts one video at a time, so for a festival it has a fitting video for, in its approved queue or pending review (list `type` video, `data.app` "Chinni Slokalu"), add one to-do: which video, and the slot to give it, 1 to 2 days before the festival. If it has none, the to-do asks the user to approve a card for it instead (name the sloka). Anaadi posts strictly in episode order, so never ask to move an episode: its to-do only suggests a festival line for that week's Threads post or community post, which the user posts, or is skipped when no episode in the window fits. Id `growth-<channel-slug>-festival-<festival-slug>-<YYYY>`. One festival to-do per channel at a time.
- **Weekly lookahead, Sundays.** Once a week, look 15 days ahead for every channel and plan for it, so a video lands before its moment, not after. Look at (a) the festival calendar (the festival watch above), (b) seasons and observances people follow that panchangams do not list: Ayyappa mala and Sabarimala season (to Makara Jyothi), Dhanurmasam, Sankranti and Pongal, school exams and holidays, (c) real-world events for How To Hero: launches, eclipses and meteor showers, space missions and anniversaries, big sport and film releases (from agency or press pages, with the page named), and (d) what is trending in the niche: Google Trends for India (trends.google.com/trending?geo=IN, and Telugu-language topics) and Google search suggestions for our topics, for the Telugu channels and How To Hero. Count these web searches within the run's limit, adding up to 4 for the lookahead on Sundays. Every date comes from a named page, never from memory. Then write one `plan` card `growth-lookahead-<ISO year>-w<NN>` (if it already exists, skip the whole lookahead) (`status` "approved", `source` "growth", `data.app` "All", `data.kind` "lookahead"): the next 15 days as a dated list with the event, the channel it suits, the idea card or video that covers it (or none), and its source. Add up to 3 `idea` cards for the best gaps (long-form with a chart where the topic is a list, as in step 2c; `dupcheck.py`, advisor, sources, `data.origin` "lookahead", no `data.asks`, id `idea-lookahead-<event-slug>-<YYYY>`, `data.event` = `{"name","date","source"}`, `data.occasion` where it applies), and mention them in the final reply. Skip a gap if no video can be built and approved in time; say so in the card. Never move a series Part or a festival video for it.
- **Same-genre cross-promotion.** Anaadi and Chinni Slokalu may point to each other; How To Hero and they never do (`ops/PROMO.md`). Never describe Anaadi as a kids' channel: it is Telugu mythology for every age (the user's correction, 26 Nov 2026). While either Telugu channel is under 100 subscribers, the only step worth doing is each featuring the other in YouTube Studio, which is Chrome work (4b). It was done on 26 Nov 2026 (to-do `growth-anaadi-youtube-feature-chinni-slokalu` is done); redo it only if a channel page lost the section. Since 27 Nov 2026 the publisher also does the rest by itself on every new post: each YouTube description ends with a line pointing to the sister channel (`crossLink` in `social-media-publisher/scheduler/publisher/channels.json` and `platforms/youtube.json`), and each Instagram Reel invites the sister account as a Collab (`collaborators`). A Collab invite only shows on the other profile once that account accepts it: accepting the open invites on @chinnislokalu and @anaadikatha is Chrome work (4b) where Instagram web shows them, otherwise it is phone-only and goes in the final reply, never a to-do. An invite left open costs nothing.

### 5. Add them

One call each, best first:

`$I call '{"action":"add","id":"growth-<channel-slug>-<platform>-<short-action-slug>","type":"todo","status":"pending","source":"growth","title":"<P1|P2|P3> · <Platform> · <the action, at most 70 chars>","summary":"<what to do, in at most 3 steps>. Why: <the threshold or number it moves, with the current value>. Done when: <a checkable condition>. Sources: <url>, <url>","data":{"app":"<channel name as in channels>","icon":"<that channel icon>","platform":"<youtube|instagram|facebook|all>","priority":"<P1|P2|P3>","doneWhen":"<same condition>","sources":["<url>"],"addedBy":"growth"}}'`

The `id` is the second guard against duplicates: lowercase letters, digits and dashes only, at most 100 characters. A `conflict` error means it already exists, so skip it. When re-adding a done to-do because its number went back down, add `-2` (then `-3`) to its id.

### 6. Draft comment replies

Follow `.claude/skills/how-to-hero-video/SKILL.md` "Comment replies" for every `reply` item in status `building`, whatever its channel, and to redraft rejected replies. New drafts go to the user for approval; never post one. They are not to-dos and do not count toward the caps.

### 7. Final reply

One short message: how many to-dos were added, closed and archived, the titles of the new ones, how many growth to-dos are open per channel, and how many replies were drafted or skipped as spam. Then the breakout follow-ups drafted (2b), the viewer-ask cards added and the ask-fulfilled replies drafted (2c), the lookahead card and its ideas on Sundays (4a), any "Builds for a thread" (2b), any "Chrome work for a thread" (4b) and code changes a thread should pick up.

# Job step: Anaadi trend radar (newsjacking)

Part of the daily scout run (`ops/jobs/scout.md`, step 6), not a separate routine. When pop culture spikes interest in a mythological character (a film or series release, a viral Reel, a festival), Anaadi tells that character's real story from the primary text while people are searching for it. Cards only: it builds and posts nothing.

## Signals (cloud-safe; no Chrome)

1. **Google Trends India**: fetch `https://trends.google.com/trending/rss?geo=IN` and keep terms that name a mythological character, epic, god or film. Also search the web for the same term plus "Telugu".
2. **Release calendar**: search news for mythology films, series, OTT titles and trailers in the next 21 days and the last 14 (for example "Ramayana", "Mahabharat", "Hanuman", "Karna"), and note which characters the coverage keeps naming (the film's trailer and poster coverage is a signal even when the film is not out yet).
3. **Festival calendar**: already watched by `growth.md` (drikpanchang.com). Reuse a festival only when it adds to a trend.
4. **YouTube and Instagram trending** need the owner's Chrome, so they come from the weekly `studio.md` run (Outliers in my niche) and from Reels the owner shares in chat. The scout counts both as signals when their cards or files exist; it does not open Chrome.

## Picking

Keep a trend only when ALL are true:
- It names a character or episode with a primary text we can read and cite (Valmiki, Vyasa, Bhagavatam, Upanishads, Puranas). Folk or film-only details are labelled folk or left out; flag late layers too (for example Uttara Kanda material); a film's invented scenes are never presented as scripture.
- There is a spike with a named source (Trends term, article URL, outlier Reel) seen within 7 days.
- No Inbox card (idea, story, video, any status) already covers the character and angle: list them and compare by meaning (the same dupcheck as `studio.md` step 3).
- The angle answers what viewers ask during the spike ("who was Jatayu?", "why could Ravana not touch Sita?"), not a summary of the film.

Rank by: spike size, how well the text answers a real question, fit with Anaadi's every-age tone, how many new art sheets it needs (fewer is faster). Sectarian framings and pseudo-science are dropped.

## Copyright

Never use film footage, stills, posters, music, dialogue, character designs or branding. Name the film only in the title or caption as context (a judgement call: it is the hook, but never its look or sound) ("after Ramayana Part 1, who really was Jatayu?"), never in the art or voice. Use Anaadi's own painted style and our own voice.

## Card

At most 2 new trend cards a day and 4 open at once; they are Anaadi cards and do not count toward How To Hero's `maxPendingIdeas`/`maxIdeaBacklog` (count by `data.app`). Hashtags and film names stay out of YouTube search fields; the film may appear in the caption as context only. Id `idea-anaadi-trend-<slug>`, status `pending`, `data.app` "Anaadi", `data.icon` "🪔", `data.channel` "anaadi", `data.kind` "story", `data.source` "trend", and:
`data.trend` = `{"topic":..., "signal":..., "url":..., "seenAt":"<ISO date>", "window":"<days the wave should last>"}`, `data.why` naming the signal, `data.sources` = URLs of the fetched text with kanda/sarga/verse (never cite a verse from memory), `data.topic` = an English slug of the character and angle (`dupcheck.py` in `.claude/skills/how-to-hero-video/` only reads Latin letters, so it is blind to Telugu titles), and a `proposedPost` date. Not `origin: owner` unless the owner asked in chat. The summary lists sources to verify, because Anaadi stories are sourced (`story.md` first).

## Fast lane (what it costs)

Voice and Gemini art are the bottleneck (about 40 voice lines a day, 20-minute Gemini slots), not editing. Nothing in code reads a "fast" flag: the voice queue runs by post date and a thread books the slots, so the lane is a convention the thread follows after the owner approves a trend card (`data.trendLane` is only a label for it).
- A trend card gets the lane only when it needs no new character sheet (Anaadi starts no episode before every character is approved), so it can post within about 3 days. A trend that needs sheets is carded normally and is slower.
- One trend card holds the lane at a time. It never moves a festival card (`data.occasion`) or a Part N of a running series. It posts as a one-off special (`data.youtubeAt`, a group no series uses), not by renumbering anything.
- Cost: each use pushes the next queued Short back by about one voice slot (9 lines is under a quarter of a day) and one Gemini slot.

## If signals fail

If the Trends RSS or search is blocked or empty, say so in the final reply and add no card; never invent a trend.

## Final reply

Step 6 runs after SCOUT.md's own final reply: append this one to it. "Builds for a thread" is the list from `growth.md` 2b.


Trends seen (term, source, used or dropped and why), the cards added, and anything under "Builds for a thread".

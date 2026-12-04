# Job: weekly YouTube Studio research (ideas and titles)

YouTube Studio's own AI sees what our scout cannot: our channels' comments, what our viewers also watch, and which videos outperform in our niche. Once a week, a Claude thread reads it in the owner's Chrome and turns it into Inbox cards. It runs weekly, not per video, because the owner's Chrome is shared with the Gemini art slots and Studio's answers change little day to day.

| Setting | Value |
| --- | --- |
| Where it runs | A weekly scheduled wake ("YouTube Studio research, weekly") of a project thread that has the Claude in Chrome tools. The scheduled cloud jobs (scout, growth) have no Chrome, so they don't run this |
| When | Mondays 09:10 Asia/Kolkata. If a Gemini slot is running in Chrome, wait for it to finish first |
| Channels | Anaadi, How To Hero, Chinni Slokalu (switch channel via the avatar menu > Switch account; Chinni shows "You're a manager") |
| Needs | Claude in Chrome (owner's profile, signed in), `INBOX_URL`, `INBOX_TOKEN` |

## Rules

- Studio is read-only in this job: never press Apply, Save, Publish or Post there, and never edit a video, comment or setting.
- Never copy another channel's video, footage or title word for word; outliers are only a signal.
- Stop rules: if the first Inbox call is refused, Chrome is not signed in, a channel will not switch, or Ask Studio is missing, stop that channel and say exactly what failed. Wait at most 30 minutes for a running Gemini slot, then skip this week's run.

## Steps, per channel

1. **Ask Studio ideas.** In Studio, press "Ask Studio" (top bar) and ask: "Suggest 8 new Shorts video ideas for my channel based on my viewers' comments, what my audience watches, and my best performing videos. For each give a title and say which comment or signal it comes from." Read the answer with `get_page_text` or `innerText` of the panel.
2. **Niche outliers.** Insights > Research > "Outliers in my niche" (Shorts). Note the top 10 by multiplier (for example `42x`): title, channel, views. Use them only as a signal for which subjects and title shapes win now; never copy a video, its title word for word, or its footage.
3. **Pick and dedupe.** Keep at most 4 ideas per channel, preferring ones that answer a question our own viewers asked. Drop an idea when an Inbox card already covers the subject: list `{"action":"list","type":"idea","limit":1000}`, `{"action":"list","type":"story","limit":1000}` and `{"action":"list","type":"video","limit":1000}` and compare meaning, not words. Drop ideas that would renumber or reorder a running series (Anaadi episodes follow the series bible), pseudo-science framings, and anything sectarian.
4. **Add the cards.** One `add` per idea, status `pending`, `source` `yt-studio`, id `idea-<channel-slug>-ytstudio-<short-slug>`, `data.addedBy` `yt-studio`, `data.why` naming the signal ("Asked by viewers on <video> (Ask Studio)"). Not `origin: owner`: these queue behind the owner's ideas.
   - How To Hero: an approved idea starts a build, so write the card exactly as SCOUT.md step 2 (`kind`, `topic`, `angle`, `hook`, `search`, `why`, `sources` as real URLs, `fact`, `maxSeconds`, `rank`, `geo`), run `dupcheck.py` and the advisor as growth.md 2b does.
   - Anaadi and Chinni Slokalu: `data.app`, `icon` and `channel` as the channel's other cards, and a summary that lists the primary sources to verify, because every story must be sourced before it is built. Nothing builds them on approval, so list them in the final reply under "Builds for a thread".
5. **Title check for the coming week.** List approved, unposted `video` cards of the channel that post to YouTube in the next 7 days (`schedule` or `calendar`). Skip a card that already has `data.titleWas`: at most one change per card. The current title is `data.meta.youtube.title`, else `data.yt`, else the card's `title` (the publisher's order). Ask Ask Studio: "Suggest 3 YouTube Shorts titles for a video about: <topic and hook>. Current title: <current title>." Change it only when Studio's (or a blend) is clearly better: the searchable noun earlier, a real question viewers asked, or shorter. The new title is at most 70 characters (`platforms/youtube.json` `metadata.title`), in the channel's language, with no `<` or `>`; it keeps the ending ` #shorts` exactly when the old title had it and never adds it to one without it (the publisher uses it to tell a Short from a long-form), and keeps any `Anaadi Ep N` part.
   To write it, `get` the card, change only `meta.youtube.title` inside its full `data` (create `meta.youtube` if missing; leave `data.yt` as is), add `titleWas` = the old title and `titleBy` = "yt-studio", and send `{"action":"update","id":"<id>","ifVersion":<version>,"set":{"data":{<the whole data>}}}`. `update` replaces all of `data`, so never send a partial one. On `version_conflict`, read again and retry once. Leave `note` alone (it holds the owner's words) and never touch Instagram or Facebook text.
6. **Close the tab** when done.

## Final reply

Per channel: the cards added (title, signal), ideas dropped as duplicates, titles changed (old → new), and the 3 strongest outlier patterns in one line each.

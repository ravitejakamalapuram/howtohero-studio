# Job: weekly YouTube Studio research (ideas and titles)

YouTube Studio's own AI sees what our scout cannot: our channels' comments, what our viewers also watch, and which videos outperform in our niche. Once a week, a Claude thread reads it in the owner's Chrome and turns it into Inbox cards. It runs weekly, not per video, because the owner's Chrome is shared with the Gemini art slots and Studio's answers change little day to day.

| Setting | Value |
| --- | --- |
| Where it runs | A weekly scheduled wake ("YouTube Studio research, weekly") of a project thread that has the Claude in Chrome tools. The scheduled cloud jobs (scout, growth) have no Chrome, so they don't run this |
| When | Mondays 09:10 Asia/Kolkata. If a Gemini slot is running in Chrome, wait for it to finish first |
| Channels | Anaadi, How To Hero, Chinni Slokalu (switch channel via the avatar menu > Switch account; Chinni shows "You're a manager") |
| Needs | Claude in Chrome (owner's profile, signed in), `INBOX_URL`, `INBOX_TOKEN` |

## Steps, per channel

1. **Ask Studio ideas.** In Studio, press "Ask Studio" (top bar) and ask: "Suggest 8 new Shorts video ideas for my channel based on my viewers' comments, what my audience watches, and my best performing videos. For each give a title and say which comment or signal it comes from." Read the answer with `get_page_text` or `innerText` of the panel.
2. **Niche outliers.** Insights > Research > "Outliers in my niche" (Shorts). Note the top 10 by multiplier (for example `42x`): title, channel, views. Use them only as a signal for which subjects and title shapes win now; never copy a video, its title word for word, or its footage.
3. **Pick and dedupe.** Keep at most 4 ideas per channel, preferring ones that answer a question our own viewers asked. Drop an idea when an Inbox card already covers the subject: list `{"action":"list","type":"idea","limit":1000}` and `{"action":"list","type":"video","limit":1000}` and compare meaning, not words (How To Hero also runs `dupcheck.py`). Drop ideas that would renumber or reorder a running series (Anaadi episodes follow the series bible), pseudo-science framings, and anything sectarian.
4. **Add the cards.** One `add` per idea, status `pending`, `source` `yt-studio`, id `idea-<channel-slug>-ytstudio-<short-slug>`, `data.app`/`icon`/`channel` as the channel's other cards, `data.addedBy` `yt-studio`, `data.why` naming the signal ("Asked by viewers on <video> (Ask Studio)"), and a summary that lists the primary sources to verify, because every story must be sourced before it is built. Not `origin: owner`: these queue behind the owner's ideas.
5. **Title check for the coming week.** List approved, unposted `video` cards of the channel that post to YouTube in the next 7 days (`schedule` or `calendar`). Ask Ask Studio: "Suggest 3 YouTube Shorts titles for a video about: <topic and hook>. Current title: <data.meta.youtube.title>." Change a title only when Studio's (or a blend) is clearly better: the searchable noun earlier, a real question viewers asked, or shorter, within `platforms/youtube.json` `titleMax` and the channel's language. Write it with `update` to `data.meta.youtube.title` only, add a `note` "Title from YouTube Studio suggestion, was: <old>", and never touch Instagram or Facebook text.
6. **Close the tab** when done.

## Final reply

Per channel: the cards added (title, signal), ideas dropped as duplicates, titles changed (old → new), and the 3 strongest outlier patterns in one line each.

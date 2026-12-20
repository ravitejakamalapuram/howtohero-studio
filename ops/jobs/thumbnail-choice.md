# Job: thumbnail choice for long-form videos

Owner rule (20 Dec 2026): every **long-form** video, on every channel, gets a second Inbox card where the owner picks the thumbnail. The video card goes out exactly as before. Shorts and Reels never get one. The owner can take the new thumbnail, keep the current one, or reject the new one (with a reason) to get a better one.

| Setting | Value |
| --- | --- |
| Where it runs | Every build run (`SKILL.md` step 5b of the how-to-hero-video skill, the existing scheduled build), and right after any build of a long-form video |
| Needs | `INBOX_URL`, `INBOX_TOKEN`, the video's frames (the build's MP4), and the Inbox with the `thumbnail` card type (inbox PR "thumbnail choice card") |

## Steps

1. **Plan.** `inbox.sh call '{"action":"list","type":"video","limit":1000}' > /tmp/v.json`, the same for `"type":"thumbnail"` into `/tmp/t.json`, then `cat /tmp/v.json /tmp/t.json | python3 ops/thumbnail_choice.py`. It prints `make`, `push` and `stop`. Long-form means a documentary (`series` DOC or `format` doc) or an Anaadi card whose YouTube title lacks `#shorts`; the missing tag means nothing for How To Hero. A video already uploaded to YouTube but not public yet (`youtubeAt` or `publishAt` in the future) still gets a card; once the owner picks the new one, the `push` step sends it to YouTube.
2. **Make** (one per `make` entry). The card's `currentThumb` is the build's thumbnail (variant A). Make a different one (variant B) from the same video with `pipeline2/thumb.mjs` (How To Hero, 1280x720) or `.claude/skills/anaadi/tools/thumb.py` (Anaadi). Change at most two levers on purpose and say which: the frame (`--at`/`--focus`), the words (2 to 5, a different curiosity angle, the accent word), the tag. Follow `THUMBNAILS.md` rules; look at both at 160 px wide. On round 2 or more, read `reasons` and `data.rejections` and do not repeat what was rejected. Never use a thumbnail that promises more than the video shows (YouTube ranks by watch time).
3. **Upload and add the card.** `inbox.sh upload out/<stem>.thumb-b.jpg <video id>` prints a Drive file id. Then add:
   `{"action":"add","id":"<newId>","type":"thumbnail","status":"pending","title":"Thumbnail: <video title>","summary":"What changed vs the current one: <levers>. <one line why it should get more clicks>","link":"<Drive view link of the new file>","data":{"app":"<the video's data.app>","icon":"<its icon>","channel":"<its data.channel>","target":"<video id>","thumb":"<new file id>","links":{"Current":"https://drive.google.com/file/d/<currentThumb>/view","New":"https://drive.google.com/file/d/<new file id>/view"}}}`. Use the Inbox's own actions only; never edit the video card by hand.
4. **Push** (one per `push` entry): the video is already on YouTube (posted, or uploaded ahead for its publish time), so the Inbox swap changed only the card. Send Social Media Publisher `publish` with `"platform":"youtube"`, the video's account, `videoId` and `thumbnail` only (see the Anaadi skill, "Thumbnails"). Then read the card, and `update` it with its full `data` plus `"pushed": true`.
   A card left `approved` (not `done`) after Use new had no usable target video: set the video's `data.thumb` yourself with the Inbox's `update` (full `data`), then `update` the card to `done`.
5. **Stop** entries (4 rejected rounds): add one Inbox to-do for the owner naming the video, saying every round was rejected and asking what they want to see. Do not make a fifth.

What the owner's tap does (the Inbox does it, nothing to run): **Use new** puts the new file on the video card (`data.thumb`, `data.links.Thumbnail`, old kept as `data.thumbWas`) and marks the card done. **Keep current** marks it done. **Reject new** marks it rejected with the reason in `note`; the next run of this job makes round 2.

## Measuring (owner's 20 Dec ask: learn which thumbnails work)

Each decided card is a data point: record, per long video, which variant won. When 10 are decided, compare what the winners changed (frame, words, tag) and write the pattern into `THUMBNAILS.md`. Pair it with YouTube's Test & compare for the winner's real watch time once a channel qualifies.

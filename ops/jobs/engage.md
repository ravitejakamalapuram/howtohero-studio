# Job: engage with our own audience (heart comments, follow back)

Runs in the owner's Chrome (Claude in Chrome), never in a cloud container: Instagram and YouTube have no API for hearting a comment or following someone. The job is a thread's task, started by the owner or by a scheduled local task. It does nothing while the "Engagement on" switch on the Inbox card "Engagement" (Settings, Publishing rules) is off, which is the default. The owner turns it on only after the channels are monetised (owner decision, 20 Dec 2026).

Why it is small: a heart or follow back is a courtesy that makes real people feel seen, and it can lift repeat comments. It does not change who the algorithm shows Reels to, and bulk following gets accounts action-blocked. So following everyone who liked is out by default (cap 0), and every number lives on the card, never in this text (owner rule, 2 Dec 2026).

## Before anything

1. `python3 ops/engage_settings.py left '<today counts as JSON>'` (needs INBOX_URL, INBOX_TOKEN). Exit 2 or `enabled: false`: stop and say so. The counts come from today's `engagelog` item for the account (below); a new day starts from `{}`.
2. Work one account at a time, only while that account is signed in in this Chrome. Never switch accounts mid-run, and never touch an account that is not ours.

## What it does, in this order (owner priority, 19 Dec 2026: commenters first)

Each step spends its own daily cap, and what the caps leave undone is the backlog: tomorrow's run rebuilds it from the live lists (comments not yet hearted, followers not yet followed back), oldest comment or newest follower first within a step, so nothing needs storing and nothing is lost. A step never borrows from another's cap.

1. **Commenters**: heart each real comment on our own posts (Instagram heart under the comment; YouTube heart in Studio, Comments), up to `left.heartsPerDay`, and follow the commenter, up to `left.followCommentersPerDay`, only when the comment is real and relevant and the profile has its own posts. Heart a comment only when all of these hold: it is clearly positive or appreciative (thanks, praise, a sincere kind or devotional remark, a thoughtful point about the content); it is about the post; it is in good faith. Do not heart: questions (the reply job answers those), complaints, corrections, criticism, sarcasm or jokes at our expense, neutral one-word or emoji-only noise you cannot read as positive, disputes about religion or politics, anything sectarian, spam, links, ads, abuse or off-topic comments. A comment in Telugu or another language you cannot read with confidence is skipped, never guessed. When unsure, skip: a missed heart costs nothing, a heart on the wrong comment endorses it publicly. Leave already-hearted ones alone, and never un-heart.
2. **Follow back real followers** (Instagram, Followers list, newest first), up to `left.followBackPerDay`. Skip an account that is private with no posts, has no profile photo, a name ending in 6 or more digits, a bio with a link and "dm for", or looks like a shop or giveaway bot. When unsure, skip.
3. **Likers**: only up to `left.followLikersPerDay`, which is 0 unless the owner raised it.

Pace: wait a random time between `minGapSeconds` and `maxGapSeconds` after every action, scroll like a person, no more than one tab, and never run two accounts at once.

## Stop at once

On any "Try again later", "Action blocked", "We limit how often", a login or checkpoint screen, a CAPTCHA, or a follow that silently does not stick, stop that account for the day, whatever is left. With `stopOnWarning` on (default), also add one Inbox `todo` "On your phone: Instagram warned @<account>; do not use it for engagement for 24 hours" (see `ops/jobs/growth.md` step 4b for the to-do shape). Do not retry and do not try another way round it.

## Log

One Inbox item per account per day: `{"action":"add","type":"engagelog","status":"done","title":"Engage @<account> <date>","data":{"app":"Engagement","account":"<handle>","date":"<YYYY-MM-DD>","heartsPerDay":n,"followBackPerDay":n,"followCommentersPerDay":n,"followLikersPerDay":n,"stopped":"<reason or empty>","skipped":{"spam":n,"bot":n}}}` (`update` it on later runs the same day, sending the whole `data` back). Never put comment text, names or links in it; handles of people stay out.

## Final reply

One line per account: hearts, follow backs, follows, skipped as spam or bot, and whether it stopped early and why.

## Not built yet

Facebook can heart comments through the Graph API (a Page may like a comment, `pages_manage_engagement`). That needs a change to the Social Media Publisher (deploys to production on merge), so it waits for the owner's go-ahead. Threads has no API for it.

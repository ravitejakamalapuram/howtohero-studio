# Anaadi character-sheet style (Gemini Style) and how it improves

Gemini now has reusable **Styles** (Library > Styles). A style is a set of reference images plus a Guidelines text (and optional colours, fonts, assets) that is applied to every image made with it. We keep one for character sheets: **Anaadi Character Sheets** (`@anaadicharactersheets`, owner's account `/u/0`).

This file is the source of truth. The style in Gemini is a copy of the text below. Change it here first, then paste it into the style, and add a line to the change log.

## What the style does and does not do

- It replaces "attach two approved turnarounds and paste the house-style paragraph" (ASSETS.md, "House style"). Pick **Use style** (or type `@anaadicharactersheets` after "Create an image using") and the look comes with it.
- It carries the **look and the sheet layout only**. Everything that is about one character (colours, crown, weapon, number of faces or arms) still goes in the prompt, every time.
- It is a soft prompt, not a lock. Gemini can still drift or miscount, so every sheet is still looked at and counted (ASSETS.md, "Checking").
- It does not hold a character's identity. For a second sheet or a frame of an approved character, attach that character's approved turnaround as before.
- Styles live per Google account. Share the style link from `/u/0` to import it on `/u/1` and `/u/2` (Library > the style > Share), and keep the three copies identical.
- Gemini's "Set up in chat" route for creating a style failed twice with an internal error (18 Dec 2026). Create or edit styles on the style page itself.

## Look to lock (decision needed from the owner)

ASSETS.md describes a flat vector look. The sheets that were actually approved are not that look. On 18 Dec 2026 the Drive turnarounds showed four different looks: soft painted semi-realistic on light grey (Rama, Sita, Hanuman v3), a heavier inked comic look on grey (Shiva), cream calendar-art on cream (Bhrigu, Vishnu, Lakshmi) and dark painterly on navy or black (Yama, Vasuki). Version 1 of the style locks the first one, because it is the newest approved set (3 Dec 2026) and the one with the plainest background for cut-outs. If the owner prefers another, replace the two reference images and the first paragraph below, nothing else.

## Guidelines text (paste into the style)

```
Character design sheets for an Indian mythology animated series (v1). Semi-realistic painted illustration: realistic adult proportions (about seven and a half heads tall), detailed faces with a real nose, lips, brows and eyelids, finely detailed ornaments, cloth folds and hair strands, clean thin dark outlines, soft two-tone cel shading. Plain light grey background with a soft ground shadow. Full body from head to feet, every figure fully inside the frame, same scale, evenly spaced in one row: front, three-quarter and side views.
Do: keep skin tone, crown, ornaments, clothes and held objects identical in every view. Draw exactly the number of faces, arms and held objects the prompt asks for. Keep a child or an animal in its own proportions, with the same detailed rendering.
Don't: no text, labels, captions, watermarks, borders or frames. Not cartoon, not chibi, no big round head, no big baby eyes, no flat unshaded fills. Do not copy the characters, faces or costumes of the reference images.
```

References (v1): `rama-sita-1-turnaround.png` and `hanuman-1-turnaround.png` (Drive, Inbox folder). Add a third only when it shows the same look on a different body type (an old sage, a child). Never use a sheet that is waiting for approval.

## Prompt template

```
Create an image using @anaadicharactersheets: a 16:9 character turnaround sheet of <who, in words, no deity name if Gemini errors>. Exactly <N> faces, <N> arms. Holding <objects, each named>. Skin <colour>, crown <colour/shape>, clothes <colours>, ornaments <list>. Show three views: front, <three-quarter or side>, back.
```

Sheets 2 (expressions) and 3 (poses): same chat, "this exact same character, same design and colours, same style", and name the faces or poses.

Wording that avoids Gemini errors (from earlier runs, see project memory `gemini-browser-tips`): describe instead of naming the deity ("this same young prince"), avoid weapon-action verbs ("holding a bow", not "drawing the bow to shoot"), no child close-ups with stern or angry wording.

## How it improves over time

The style text only changes through this loop, so it gets better and never just grows.

1. **Score every sheet** when it is checked, against the Checking rules in ASSETS.md. Record a line in the table below: character, pass or fail, and the failure in a few words ("7 faces, asked 10", "text label on the sheet", "navy background", "side view is a different face").
2. **A failure seen twice** becomes one short rule in Do or Don't (or a line in the prompt template if it is about wording). Keep the text under about 150 words: if a rule goes in, the weakest one comes out.
3. **A failure that Gemini keeps making in spite of the rule** (a count it cannot do) is not fixed in the style. Put the workaround in the Known limits list below (for example "ask for an edit until the count is right").
4. **When the style text changes**, bump `(vN)` in the first line, paste it into all three accounts, and add a change-log line. Judge the change on the next five sheets, not one.
5. **When an owner rejection note names a style problem** (too cartoon, wrong background, drifts to painted), treat it as a scored failure with the owner's words.
6. Review the table at the start of each Anaadi build run (it fits next to `LEARNINGS.md` line 0): if a rule has not been needed in ten sheets, it can go.

### Score log

| Date | Character | Style version | Result | Failure or note |
|---|---|---|---|---|
| 2026-12-18 | four-faced creator (test) | v1 | pass, first try | Grey background, no text, three views at one scale, 4 arms with all 4 objects, 4 faces implied (3 visible front, 2 plus hair at back). Weaker than Rama v3: faces simpler, closer to cartoon. Same prompt without the style failed twice (internal error, then "hard time fulfilling"): one trial, so suggestive only. File: /mnt/project-files/anaadi/style-tests/four-faced-sage-v1-with-style.png |

### Known limits (not fixable by wording)

- Face and arm counts above about eight: Gemini stops at 7 or 8 (Ravana, 5 Dec 2026). Ask for an edit until the count is right, or accept "many heads" in wide shots.
- References are added from Gemini's own Library media or by upload. The agent cannot drive the upload file picker, so references were added by screenshotting the Drive full-screen view and sending it to the hidden file input (wait 8 s after entering full screen so the "press Esc" toast is gone, and delete references that show it).

### Change log

- 2026-12-18 v1: first version. Two references (Rama and Sita, Hanuman), guidelines as above. Next candidate rule if faces stay cartoonish on the next sheets: add "faces as detailed as the reference images" to Do and a third reference with a close face.

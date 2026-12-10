# Cast It clips

Repo for the Cast It faceless short-video pipeline (Instagram Reels and TikTok). Brand: castitprayer.com, Bible-based worry-to-grounding tool.
This repo is public on purpose: Buffer fetches each video from its raw GitHub link. Never commit anything secret here.

## Layout
- `calendar.json`: 30-day calendar (Dec 1 to Dec 30, 2026). Day 1 = 2026-12-01. Regenerate with `python3 build/gen_calendar.py`.
- `build/build_clip.py N`: renders day N to `clips/dayNN-<slug>.mp4` plus `clips/dayNN.json` (row plus IG and TikTok captions).
- `build/scenes.py`: procedural faith backgrounds (storm, lake, pasture, candle). `assets/`: brand fonts, (unused) worship-style audio bed, logo script.
- Needs: python3, numpy, ffmpeg (with drawtext).
- Look: bright, fresh palettes, same illustrated style. `scenes.py` has 6 palettes per scene (storm, lake, pasture, candle); the palette is chosen by `((Day-1)//4) % 6` so the colors change every time a scene comes around. Keep scenes seamless (no hard horizontal edges, soft horizon and rays), keep the soft center scrim, text has a dark border and shadow for legibility. Do not go back to the dark navy overlay.

## Content rules (do not break)
- Verse text is exact World English Bible wording from the verified bank, with "the LORD" instead of "Yahweh". Never write or edit a verse from memory.
- Validate first, never "just stop feeling this." Panic and depression clips carry "Call or text 988 (US) if it feels too heavy." (already in the calendar).
- The first on-screen line is a question headline stored in the calendar field `Topic word` (for example "Struggling with panic attacks?"). Randy asked for this style on 2026-11-29, so never go back to single topic words. Headlines wrap to 2 to 3 lines at size 92.
- Hooks stay as written in `calendar.json`. Randy reviews the calendar, so do not rewrite copy during a daily run.
- No em dashes in captions. No bold stars.
- TikTok is a personal account (full sound library, no clickable link until 1,000 followers): no "link in bio" in TikTok captions. Instagram captions include "link in bio".
- Every video must end with the Cast It wordmark and castitprayer.com fully visible through the last frame (the generator does this; check it in the visual check).
- Mark AI-generated on both platforms (`isAiGenerated: true`).

## Delivery (email, not Buffer)
- Randy decided to stop using Buffer for posting. Each morning at 8:00 AM America/Detroit he gets an email (to castitapp@gmail.com, via the Gmail connector) with the day's video link and both captions. He saves the video, adds trending music natively in Instagram and TikTok, pastes the captions, turns on the AI label, and posts himself.
- Videos are rendered SILENT (no audio track). Randy always adds music in the app.
- Video must be a public URL: `https://raw.githubusercontent.com/castitapp-pixel/castit_clips/main/clips/<file>.mp4`. The email ALSO attaches the mp4 using the Gmail connector's file reference: attachment `content` = `sha256:<64 lowercase hex of the file>:<absolute path>` (get it with `sha256sum`), `filename` = the mp4 name, `mimeType` = `video/mp4`. Never type base64. The email still includes the link as a backup.
- Do NOT schedule anything in Buffer anymore. (Buffer org 6b09fdc743223ca0e28ed25f, IG channel 6b09ff758541f09ecbc8cf29, TikTok channel 6b09ff5b8541f09ecbc8cd90 still exist but are unused.)

## Daily run (evening, America/Detroit; builds TOMORROW's clip, no posting)
1. Make sure this repo is attached with push access (`add_repo` castitapp-pixel/castit_clips, access push) and cloned to `/home/claude/castit_clips`.
2. target = tomorrow's date in America/Detroit. N = (target - 2026-12-01) days + 1. If N < 1 stop quietly (calendar starts Dec 1). If N > 30 or no row, stop and say the calendar is used up and needs the next 30 days.
3. If `clips/dayNN-*.mp4` already exists in the repo, reuse it. Otherwise `python3 build/build_clip.py N`, then check it: ffprobe duration 20 to 35 seconds and no audio stream, extract frames at about 2, 8, 14, 20 and 26 seconds and look at them. Text must not be clipped, overlap, or be unreadable, and the wordmark plus castitprayer.com must be fully visible on the last frame. If bad, fix `build/build_clip.py` and rebuild. Never ship a bad clip.
4. Commit the mp4 and json, push (`git -c push.negotiate=true push`), and confirm the raw URL returns HTTP 200.
5. Best effort: set the day's Status to "Video made" in the calendar Sheet (artifact 3309ad98-fa54-43b6-b080-e94e3332ec1b) if Claude Docs tools are available.
6. Final message: day number, topic, verse reference, any problems. If anything failed, say exactly what and do not retry blindly.

## Morning email (8:00 AM America/Detroit, separate scheduled task)
1. Clone or pull the repo. N = (today - 2026-12-01) days + 1 in America/Detroit. If N < 1 stop quietly. If N > 30 or no row, email Randy that the calendar is used up.
2. Read `clips/dayNN.json`. If the mp4 is missing from the repo, build and push it first (Daily run steps 3 and 4). Confirm the raw URL returns HTTP 200.
3. Gmail `send_message` to castitapp@gmail.com, plain text body (no markdown, no em dashes, no bold stars). Subject: `Cast It Day N: <Topic word>`. Attach the mp4 (see Delivery). Body: the verse reference, "Save the video: open the attachment in Mail, tap Share, tap Save Video", the backup video link, then the Instagram caption, then the TikTok caption (each copy-ready, under a plain label), then a SOUND IDEAS section, then a reminder: add trending music, turn on the AI-generated label, post.
   SOUND IDEAS: use WebSearch to find uplifting Christian or worship songs that are trending right now on TikTok or Instagram Reels (search for this week's trending worship songs, then check the artist or song exists). Pick 2 that fit the day's mood (calm and steady for panic or anxiety, gentle for depression, restful for burnout). Give song title and artist only, never lyrics. Say once that Randy must confirm the sound is in the app's library, since availability changes. If the search finds nothing current, say so and suggest well-known worship artists instead (for example Brandon Lake, Forrest Frank, Chris Tomlin).
4. Best effort: set the day's Status to "Scheduled" in the calendar Sheet. Final message: day, topic, sent or failed.

Lessons from the first runs get appended below.
- Buffer notification reminders failed until the Buffer iPhone app was installed and notifications allowed; errored Buffer posts cannot be edited or deleted. This is why delivery moved to email.
- 988 safety line was only fully visible for about 0.3s before fading out. Fixed 2026-12-09: it now appears with the soft ask and stays through the last frame. Check it on the last frame of Panic and Depression clips.

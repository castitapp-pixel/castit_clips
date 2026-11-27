# Cast It clips

Repo for the Cast It faceless short-video pipeline (Instagram Reels and TikTok). Brand: castitprayer.com, Bible-based worry-to-grounding tool.
This repo is public on purpose: Buffer fetches each video from its raw GitHub link. Never commit anything secret here.

## Layout
- `calendar.json`: 30-day calendar (Dec 1 to Dec 30, 2026). Day 1 = 2026-12-01. Regenerate with `python3 build/gen_calendar.py`.
- `build/build_clip.py N`: renders day N to `clips/dayNN-<slug>.mp4` plus `clips/dayNN.json` (row plus IG and TikTok captions).
- `build/scenes.py`: procedural faith backgrounds (storm, lake, pasture, candle). `assets/`: brand fonts, (unused) worship-style audio bed, logo script.
- Needs: python3, numpy, ffmpeg (with drawtext).

## Content rules (do not break)
- Verse text is exact World English Bible wording from the verified bank, with "the LORD" instead of "Yahweh". Never write or edit a verse from memory.
- Validate first, never "just stop feeling this." Panic and depression clips carry "Call or text 988 (US) if it feels too heavy." (already in the calendar).
- Hooks stay as written in `calendar.json`. Randy reviews the calendar, so do not rewrite copy during a daily run.
- No em dashes in captions. No bold stars.
- TikTok is a personal account (full sound library, no clickable link until 1,000 followers): no "link in bio" in TikTok captions. Instagram captions include "link in bio".
- Every video must end with the Cast It wordmark and castitprayer.com fully visible through the last frame (the generator does this; check it in the visual check).
- Mark AI-generated on both platforms (`isAiGenerated: true`).

## Buffer
- Organization: 6b09fdc743223ca0e28ed25f. Instagram channel: 6b09ff758541f09ecbc8cf29. TikTok channel: 6b09ff5b8541f09ecbc8cd90.
- Free plan: 3 channels, 10 scheduled posts per channel. Schedule only one day ahead so the queue never fills.
- Post time: 7:00 AM America/Detroit. Use `customScheduled` with a `dueAt` that has the right offset (-05:00 in winter, -04:00 after the March DST change). Never use `shareNow`.
- Buffer needs a public video URL: `https://raw.githubusercontent.com/castitapp-pixel/castit_clips/main/clips/<file>.mp4`.
- Instagram metadata: `{"instagram": {"type": "reel", "shouldShareToFeed": true, "isAiGenerated": true}}`. TikTok metadata: `{"tiktok": {"isAiGenerated": true, "title": <hook>}}`. `schedulingType: "notification"` on both (Randy asked for reminders so he can add a trending worship sound natively in each app before posting; videos are rendered SILENT (no audio track at all); Randy always adds music natively in the app). Buffer pings his phone at post time and he publishes from the app.

## Daily run (evening, America/Detroit; builds TOMORROW's clip)
1. Make sure this repo is attached with push access (`add_repo` castitapp-pixel/castit_clips, access push) and cloned to `/home/claude/castit_clips`.
2. target = tomorrow's date in America/Detroit. N = (target - 2026-12-01) days + 1. If N < 1 stop quietly (calendar starts Dec 1). If N > 30 or no row, stop and say the calendar is used up and needs the next 30 days.
3. Buffer duplicate check: list posts for both channels scheduled or sent on the target date. If both already exist, stop.
4. If `clips/dayNN-*.mp4` already exists in the repo, reuse it. Otherwise `python3 build/build_clip.py N`, then check it: ffprobe duration 20 to 35 seconds, extract frames at about 2, 8, 14, 20 and 26 seconds and look at them. Text must not be clipped, overlap, or be unreadable. If bad, fix `build/build_clip.py` and rebuild. Never post a bad clip.
5. Commit the mp4 and json, push (`git -c push.negotiate=true push`), and confirm the raw URL returns HTTP 200.
6. `create_post` for Instagram and TikTok with the captions from `clips/dayNN.json`, `schedulingType: notification` (reminder, not auto-publish), scheduled for 7:00 AM on the target date.
7. Best effort: set the day's Status to "Scheduled" in the calendar Sheet (artifact 3309ad98-fa54-43b6-b080-e94e3332ec1b) if Claude Docs tools are available.
8. Final message: day number, topic, verse reference, scheduled time, any problems. If anything failed, say exactly what and do not retry blindly.

Lessons from the first run get appended below.

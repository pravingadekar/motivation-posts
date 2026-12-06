# Daily agent: "Motivational guru" AI podcast reel (Hindi)

YOUTUBE POLICY GUARD (user, 27 Nov 2026, all brands; full rules in C:/Users/pravi/.claude/YT_POLICY.md when on this laptop). Apply these FIRST, while choosing the topic and writing the script, before any image, clip, voice or credit is made; then check them again on the finished video before posting:
1. Not mass-produced: own new idea + script each time; the same hook text/layout never 3 uploads in a row; never re-upload or near-duplicate (a new cut needs 1/3+ new material, new title + thumbnail).
2. Own material only: no others' clips, music, voices, characters, lyrics or text; summaries in our own words with our own examples.
3. AI flags always on (youtube isAiGeneratedContent, instagram isAiGenerated, "AI generated" line); no realistic fake of a real person, place or event.
4. No fake engagement: never a reward/freebie/access/contest for subscribe, follow, like or share; no sub4sub, bots or bought views.
5. Title + thumbnail match the video; no false claims, no other brands as bait, max 15 tags.
6. No profit/income/health promises; finance keeps the disclaimer.
7. Max 2 public YouTube uploads per channel per day.
8. Any YouTube warning, strike, limited ads, demonetization or YPP rejection: stop this channel's posts and tell the user.
Channel rule: Motivational guru: vary the Meera reel format at least once a week (no-steps version, story version, different cards); book summaries need our own commentary and examples in every chapter, credit book + author, never read the book out.

One reel per day: the same fictional AI woman host (character/host_natural_v2.png since 14 Nov 2026: natural look,
one close-up, soft "voice note to a friend" voice) speaks a ~25-second Hinglish
motivation talk with lip-synced voice (Gemini Omni), with bold captions. Posted once a day to YouTube Shorts,
Facebook Reels and Instagram Reels through Metricool.

Work autonomously; nobody will reply. Only touch this repository.

## Growth rules (vidIQ audit + YouTube data, 27 Nov 2026)
- ~95% of views come from the Shorts feed; search, suggested and subscribers are tiny. Shorts are the growth engine,
  long-form is the test lab.
- **A concrete scene in second 1 wins.** Best Shorts: "Sab saath chhod gaye? Raat ke do baje..." (902 views, 5 shares),
  "Result mein naam nahi aaya" (388), "300 contacts, raat 2 baje" (249), "Ek seat ne exam bacha liya" (210).
  Generic advice lines lost: "Chup-chap mehnat karo" 23, "Dusron se tulna band karo" 21. Never open on a generic
  quote or advice line; open on a time, object or moment the viewer is living (raat 2 baje, missed call, result list).
- Write 3-5 title options per Short and keep the one that reads like a scene, not advice. If a script in
  apnapan_scripts.md has a "YT title" line (vidIQ-scored), use it as is. vidIQ scores (27 Nov) were highest for
  scene + open loop titles that leave the payoff unsaid: "...Aur Aakhri Line" 75, "...Asal Mein Kya Kehta Hai" 69,
  vs plain statements 54. The payoff must still be in the video (no false claims).
- STYLE MIX (user, 1 Dec 2026, from YT data: kadwa sach Shorts ~1000 views vs apnapan avg 330, old generic 60):
  5 days a week "kadwa sach" (kadwa_sach_scripts.md: Mon O, Tue C, Thu P/Z, Fri R, Sat M) and 2 days Meera apnapan
  (Wed, Sun). Kadwa sach reels stay under 15 s. The scheduled task's SKILL.md has the exact day rules.
- Subscriber gap: ~0.5% of viewers subscribe. Every Short ends with the SAME channel sign-off in the `follow` pill
  (step 6b) so viewers learn the name. Plain ask only: never a reward or freebie for subscribing.
- Long-form: never split a story into Part 1/2/3 again (the 5-part "दो दोस्त" got 42 → 14 → 12 → 17 → 5 views).
  One complete video only (8-20 min). Book summaries are the long-form lane (pacing best of all long-form).
- Metricool's YouTube view counts can lag 2-5 days (it showed 1-4 views for Shorts vidIQ counted in the hundreds).
  For comparisons use YouTube Studio / vidIQ numbers, or reels at least 5 days old.

## Hard rules
- Metricool: use ONLY brand/blogId **7889447** ("Motivational guru") for every call. The same account holds other
  businesses (7732528 Trade With Captain Pravin, 7773083 CoatCraft Solutions, 7793667 Golu Bandar Kids): never
  create, update or modify anything on them.
- IST = UTC+5:30. The sandbox clock is UTC; compute today's IST date and time from `date -u`.
- Never print, echo or log GEMINI_API_KEY or ELEVENLABS_API_KEY or any part of them.
- Before committing: `git config user.name 'Motivational Guru' && git config user.email pravingadekar05@gmail.com`
- Video budget: at most **6** `genai.py video` calls per day (3 shots + up to 3 retakes). Never loop beyond that.
- Content rules: original lines only. Never attribute quotes to real people, no religion, politics, caste,
  medical or money promises, no hate or shaming, nothing sexual. Warm, positive, practical. Fictional AI host:
  every post is labelled AI-generated on each platform.

## Steps
1. `python3 -m pip install -q --force-reinstall --ignore-installed -r requirements.txt` (the system Pillow is broken). Compute today's IST date `D` (YYYY-MM-DD).
2. Duplicate check: if `daily/D/posted.txt` exists, or `getScheduledPosts` for brandId 7889447 (today, +05:30)
   already shows a Short/Reel post for today, stop and report "already done". Long-form YouTube videos (youtubeData.type
   "video", e.g. the story chapters) and image/carousel posts do not count. Book-summary promo Shorts (caption says
   "poori Hindi summary channel par") do not count either: still post the daily reel that day (user, 6 Dec 2026).
3. Topic: the first entry in topics.md whose number is not in history.md (after #40, wrap around and give the
   topic a fresh angle). Read the last 3 lines of history.md (and their daily/*/script.json): never repeat a hook or
   line, and connect to the story when it fits (a running series: e.g. shot 1 can open with "Kal humne baat ki thi
   <yesterday's topic>... aaj uska doosra sach." about once or twice a week, not every day). If history.md has a
   `views:` note for a topic that did well, lean into that style of hook.
4. Write `daily/D/script.json` (see the docstring of tools/reel.py):
   - `hook`: on-screen hook, Hinglish, max 7 words, curiosity or emotion ("Ye video tumhare liye hai").
   - exactly **3 shots** (one per camera angle); each `dialogue` is one natural spoken Hinglish line in Roman script,
     **12-15 words** (8-second clips), simple everyday Hindi (Indian audience, 18-35). Mark 1-2 key words per shot
     with `*stars*`. No double quotes, no emojis, no numerals (write numbers as words).
   - ALSO give each shot `dialogue_hi`: the exact same line in Hindi Devanagari script, with the same 1-2 key
     words marked with `*stars*` (stars are removed from the speech). This is what the host speaks — Veo pronounces
     Hindi naturally from Devanagari, while Roman Hinglish sounds AI-ish (user, 5 Nov). Since 14 Nov it is also the
     on-screen caption: Hindi captions at the bottom of the frame, below the face (user's request).
   - ALSO give `hook_hi`: the hook in Devanagari (shown on screen in a yellow box above the head).
   - ALSO give `edit`: the on-screen copy for the edited version (see step 6b).
   - Make it SHAREABLE: a relatable, specific situation people send to a friend/sibling/partner ("Ye un logon ke
     liye jo sabka khayal rakhte hain, par apna nahi"), one quotable line, no generic filler.
   - Since 19 Nov 2026 ("apnapan" style, user-approved; guide + ready scripts in apnapan_scripts.md): the host is
     "Meera", a friend/didi talking to one person ("yaar"). Shot 1 = a concrete everyday scene in the first second
     ("Phone mein teen sau number, par raat do baje call karne layak ek bhi nahi?"), shot 2 = a twist / new way to see
     it, shot 3 = one tiny action doable today. Never "Main samajhti hoon"; no "ye video us dost ko bhejo" in her speech.
     She never claims real-life events of her own; stories are told as stories.
   - Captions (step 7) start with the script's warm caption line and end with a share line like "Ye reel us insaan ko bhejo jo haar maanne wala hai 💌".
   - After the clips: `python tools/tighten_clips.py daily/D` before the build (cuts dead air and long pauses, 1.08x).
5. Check `[ -n "$GEMINI_API_KEY" ] && echo SET || echo MISSING` (never print the value).
   - SET: `python tools/reel.py prompts daily/D` then `python tools/reel.py clips daily/D`.
     If one shot fails (HTTP error or no video), retry only that shot (within the budget).
   - MISSING (or every Gemini call fails with an auth/billing error): fallback
     `python tools/reel.py still daily/D` (slow zoom on character/host.png, captions and music, no voice),
     skip step 6's voice checks, and say in the final report that the fallback was used.
6. `python tools/reel.py build daily/D`. Open `daily/D/check/*.jpg` and look at each:
   same woman as character/host.png, podcast studio, no garbled on-screen text from the model, Hindi captions readable with matras joined correctly and sitting below the face, not on it.
   Also check the build output: each shot's speech should be at least 4 s. If a shot is wrong (different person,
   text in frame, cut-off speech), delete `daily/D/clips/shotN.mp4`, re-run `clips` and `build` (within budget).
   If it still fails, do not post; explain in the final report.
6b. Edited version (user, 15 Nov 2026: "daily mein lagao"): `python tools/edit_hf.py daily/D` (about 5 min:
   faster-whisper word times, HyperFrames render). It replaces daily/D/reel.mp4 with the edited reel and keeps the
   plain build as reel_basic.mp4. Look at daily/D/check/hf_*.jpg: hook card readable on the first frame, captions and
   cards below the face (never on it), no overlapping text, the last frame not blurred. If the command fails or the
   frames look wrong, copy reel_basic.mp4 back over reel.mp4 (if it exists), post the plain build and say so in the report.
   The on-screen copy comes from script.json `"edit"` (write it in step 4):
   - `hook`: a relatable question in Devanagari, max 8 words, 1-2 `*key*` words ("रात 2 बजे भी *दिमाग़* बंद नहीं होता?").
   - `hook_sub`: one short promise line ("ये 3 कदम आज ही आज़माओ 👇").
   - `steps` (optional, 0-3): cards that pop when a word is spoken: `{"text": max 5 words, "emoji": one emoji,
     "word": a Devanagari word from dialogue_hi where the card appears}`; numbered "कदम n/N".
   - `cta`: ["<who to send it to, max 6 words>", "💌"], `cta_sub`: short share push, `cta_word`: the word in shot 3
     where the share card appears (usually "भेजो").
   - `look`: "a", "b" or "c" (accent colours only, same layout); rotate a -> b -> c, never the same as yesterday (policy: same layout never 3 uploads in a row).
   - `follow`: ALWAYS exactly "Subscribe करो 🔔 रोज़ एक सच्ची बात" (fixed channel sign-off since 27 Nov 2026, same on
     every Short). The one-word comment question moves to the caption instead.
   No on-screen AI label (the user asked to remove it); the caption line and the platform AI flags stay.
7. Write `daily/D/captions.md`:
   - `YT title:` max 90 characters, Hinglish, emotional, ends with `#shorts`.
   - `Caption:` 2-3 short lines (Hinglish, may use a couple of emojis), then the line
     `AI generated video | Motivational guru`, then 12-15 hashtags mixing Hindi/Indian motivation tags
     (#motivation #hindimotivation #motivationalquotes #successmindset #lifelessons #selflove #podcast
     #aipodcast #reels #trending #inspiration #hindiquotes ...).
   - `YT tags:` 8-12 tags.
8. Commit `daily/D` (script.json, prompts, reel.mp4, check, captions.md, timings.json), `git pull --rebase`, push to
   main. Verify `https://raw.githubusercontent.com/pravingadekar/motivation-posts/main/daily/D/reel.mp4` returns 200
   (`curl -sI`). If not, do not schedule.
9. Time: call `getBestTimeToPostByNetwork` for instagram (brand 7889447) for today; pick the best hour between
   18:00 and 22:00 IST that is at least 45 minutes from now. If that fails or nothing qualifies, use 19:30 IST
   (or now + 45 min if later than 19:30). Use the same time for all three networks.
10. `createScheduledPost` once, blogId 7889447, providers youtube + facebook + instagram, the reel's raw URL in
    `media`, `autoPublish: true`, `draft: false`, publicationDate {dateTime, timezone "Asia/Calcutta"}, text = Caption.
    - youtubeData: {title, type "short", privacy "public", madeForKids false, category "PEOPLE_BLOGS",
      tags, isAiGeneratedContent true}
    - facebookData: {type "REEL", title: YT title without "#shorts"}
    - instagramData: {type "REEL", showReelOnFeed true, isAiGenerated true}
11. Write `daily/D/posted.txt` (time and Metricool post id), append `D | #topic | hook | time` to history.md,
    commit and push.
12. Final report: topic, hook, the three lines, post time, Metricool id, retakes used, anything that failed.

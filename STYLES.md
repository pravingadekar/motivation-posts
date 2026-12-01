# Styles + voices catalogue (Motivational guru)

Pravin can ask by code: "E2 style, V2 voice". Before making new test samples, check this list and the samples
folder `C:\Users\pravi\OneDrive\Desktop\AI Video Editor\Reference\samples\` (README.md there; Captain styles too).
Every new style or voice test gets one line here (and the sample file goes in that folder).

## Edit styles

| Code | Name (Pravin says) | Used for | How | Sample | Status |
|---|---|---|---|---|---|
| E1 | HF edit / normal edit | daily Shorts (kadwa sach + Meera) | `python tools/edit_hf.py daily/D` (hook card, karaoke captions below face, step cards, share CTA, fixed follow pill) | samples/edit/motivation_A_old_edit.mp4 | **DEFAULT** |
| E2 | pro edit | only if Pravin asks | script.json `edit` gets `"pro": true` + `"broll"` list (phone-call / chat cards over blurred host, framing per shot, grade, grain, riser/boom) | samples/edit/motivation_B_pro_edit.mp4 | not used (1 Dec decision below) |
| E3 | plain / basic | fallback only | `tools/reel.py build` output, kept as `reel_basic.mp4` | any `daily/*/reel_basic.mp4` | fallback |
| E4 | book cover style | book summaries (long-form) | `tools/book_video.py voice/build/thumb DIR` (black + glow, cover left, typing Hindi captions right, magenta key words, waveform) | longform/book-03-five-regrets/video.mp4 | **DEFAULT** for books |
| E5 | story illustrations | old long-form stories | `tools/story_video.py` (ChatGPT images, neutral colours, no golden tint) | longform/do-dost/full/do_dost_full.mp4 | paused (books replaced it) |
| E6 | news reel | local news reels | `tools/news_reel.py` + `tools/news_voice.py` | news/2026-11-30-akurdi-bhukamp/ | test |

Script formats (what she says, not the edit): **kadwa sach** (`kadwa_sach_scripts.md`, Mon/Tue/Thu/Fri/Sat, under 15 s) and
**Meera apnapan** (`apnapan_scripts.md`, Wed/Sun). Vary the format at least once a week (YT policy).

Fixed look rules for every style: captions below the face, no on-screen AI label (caption line + platform flags stay),
Flow watermark stays, no yellow/gold tint, same `follow` sign-off "Subscribe करो 🔔 रोज़ एक सच्ची बात".

## Voices

| Code | Voice | Used for | Settings | Status |
|---|---|---|---|---|
| V1 | Veo voice (Meera, lip-synced from Flow) | daily Shorts | comes with the Veo clip; `tighten_clips.py` 1.08x | **DEFAULT** (Sarvam dub rejected 16 Nov: "pahila hi thik hai") |
| V2 | Sarvam anand_hi_documentary | book summaries | script.json `"voice": "sarvam:anand_hi_documentary"`, bulbul:v4-flash, pace 1.1 | **DEFAULT** for books (0.9-0.95 too slow) |
| V3 | Sarvam ratan | stories; also Captain reels | bulbul:v3; stories pace 0.9, Captain pace 1.25 temp 0.9 | kept after 21-voice roster (1 Dec) |
| V4 | Sarvam priya (female) | news reel | `"voice": "priya"`; `tools/dub_voice.py` can dub Meera | rejected as Meera dub, OK for news |

Rejected: Edge Madhur, edge-tts (robotic), Kokoro (Golu only).
Not tested: ElevenLabs "Pari M - Relatable Hindi Friend" (`tools/voice.json`) and Gemini TTS, because the keys on this
laptop are placeholders. Sarvam costs ~Rs 3 per 1000 characters (key in user env SARVAM_API_KEY; never print it).
Voice samples to play: samples/voice/ (21-voice male roster, old male/female, ratan energy).

## Decision (Pravin, 1 Dec 2026)
"Jada editing, different different, sirf Trade With Captain pe; baaki sab ka most time same hi rahega."
- Motivational guru stays on its fixed look: E1 for Shorts, E4 for books. Do not try new edit styles here unless asked.
- Weekly variety for YT policy comes from the script format (kadwa sach / apnapan / story-type line), not the edit.

## Policy check (YT guard, done 1 Dec 2026)
| Policy point | How we meet it |
|---|---|
| Vary Meera format at least once a week | kadwa sach (no steps, bitter line) 5 days + apnapan (steps, warm) 2 days, so the format changes every week |
| Same hook text/layout never 3 uploads in a row | new hook line every day; `hook_sub` rotates (never same as last 2); title endings vary; E1 `look` a/b/c rotates the accent colours daily (a = yellow, b = sky blue, c = pink key words; sample samples/edit/motivation_E1_looks_abc.jpg) |
| Own new script each time | kadwa sach / apnapan banks used in order, never repeated; new lines when a lane runs out |
| AI flags, honest title, no reward for subscribe | unchanged (AGENT.md rules) |
- Edit experiments (new themes, pro styles) go to Captain Pravin (AI Video Editor folder).

## Baaki
- ElevenLabs / Gemini voice tab test karna jab asli key ho.

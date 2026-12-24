# Run notes 2026-12-24 (Thu, lane P paisa, seekh format kept until user decides; late run 20:18 IST of the 12:15 schedule)

Before-making checks (QUALITY FIRST A):
1. Idea new + strong: PASS. New S18 "restaurant bill dikhawe mein bhar diya" - not in history (S11 = shaadi ki EMI, P4 = udhaar wala bhai, S7 = dost ki car: different scenes). Year-end party season; one idea through 3 shots.
2. Hook in first second: PASS. Shot 1 opens "रेस्टोरेंट में बिल आया, तुमने हँसकर भर दिया..."; card "बिल भर दिया, फिर *बैलेंस* देखा?" on frame 1.
3. Clean output plan: PASS. Locked host_natural_v2 close-up, Veo 3.1 Lite 3x8 s, no on-screen text from the model, energetic+warm voice, tighten --speed 1.0 --max-gap 0.45 --keep-gap 0.3, look c (yesterday b), hook_sub "आख़िरी लाइन सुनना 👇" (last two: पूरा सुनना, किसकी याद आई?).
4. Title: "Bill Hanskar Bhar Diya… Phir Balance Dekha? 💸 #shorts" - exactly the scene she tells; no money promise.

Flow: dishghule (Disha GHULE) 50 -> 20 credits, Veo 3.1 Lite, 3 clips, 0 retakes. Flow's prompt box now cuts at 5000 characters (reel.py writes ~5970): sent one shared prompt + 3 lines (2408 chars), same template words. First send gave "Something went wrong" (no credits used), Try again worked.
Clips: 8 s 720x1280 with audio, md5 differ, same host; whisper large-v3 transcript = script word for word.
Pacing: tighten --speed 1.0 --max-gap 0.45 --keep-gap 0.3; shot 1 tail (1.2 s non-speech) trimmed by hand to 6.25 s: 6.25 + 6.42 + 6.71 s.
Edit: edit_hf.build + WATERMARK FIX in hf/index.html only (as 19-23 Dec) + new "बैलेंस ₹4,850 -> ₹420" countdown chip in shot 1 (variety). prompt-motion.com blocked by McAfee WebAdvisor again, not bypassed.
QUALITY FIRST B (after making): PASS. Final reel 20.7 s 1080x1920, -18.0 dB. Hook on frame 1 readable, captions below face, सीख card from "याद" (~13.1 s) to the end (~7.5 s), no overlap, last frame sharp, Veo mark visible, title matches.

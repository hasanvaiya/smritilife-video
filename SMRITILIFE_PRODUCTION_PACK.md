# smritiLife — 30-Second 2D Motion Graphics Production Pack

## 1. Visual Design System
- **Style:** Flat 2D Illustrator vector art + clean After Effects motion graphics (NO 3D cartoon look).
- **Color Palette:**
  - Cream background: `#FAF6EC` (deep cream `#F0E8D7`)
  - Primary dark green: `#134E3A` (accent `#24A86B`)
  - Muted pastel sage: `#C4DACB`
  - Muted pastel sand: `#F3E1BD`
  - Muted pastel coral: `#ECA18B`
  - Muted pastel sky: `#C5DAE1`
  - Overdue alert red: `#D64545`
- **Typography:** `Hind Siliguri` (Bengali) + `Plus Jakarta Sans` (English)
- **Audio:** Natural, friendly Bangladeshi Bengali voiceover + light upbeat electronic background music (116 BPM, soft marimba/pluck chords, ducked under VO).

---

## 2. Full Bengali Voiceover Script (with Direction)

| Time | Scene | Tone & Pacing | Exact Voiceover Line |
| :--- | :--- | :--- | :--- |
| **00–05s** | Scene 01: সমস্যা (Hook) | Relatable, slight urgency on first line, curious sigh on second | "বিলের তারিখটা আবার ভুলে গেছেন? এত কিছু মনে রাখবেন কীভাবে?" |
| **05–10s** | Scene 02: সমাধান | Bright, relieved, energetic lift | "এবার সব এক জায়গায়! আপনার WhatsApp-এ, স্মৃতি লাইফের সাথে।" |
| **10–17s** | Scene 03: স্মার্ট রিমাইন্ডার | Clear, confident, rhythmic cadence on *প্রতিদিন, প্রতি সপ্তাহে, প্রতি মাসে* | "একবার বলে দিন, একবারের জন্য কিংবা প্রতিদিন, প্রতি সপ্তাহে, প্রতি মাসে। মনে করিয়ে দেবে ঠিক সময়ে।" |
| **17–23s** | Scene 04: ফাইল স্টোরেজ | Warm, reassuring | "দরকারি ফাইলও রাখুন এক জায়গায়। প্রয়োজন হলে মেসেজ করেই ফিরে পাবেন।" |
| **23–30s** | Scene 05: ফাইনাল রিভিল | Upbeat, crisp call to action (English phrase clear & modern) | "লিখে বলুন, কিংবা ভয়েস মেসেজে। চারটা অ্যাপের কাজ, এক চ্যাটে। Chat with smritiLife today!" |

---

## 3. Gemini Omni 1.2 Flash / Google Flow Prompts (When `GEMINI_API_KEY` Is Ready)

> **Tip:** Generate Scene 01 as a 5s base clip, then extend sequentially (5s → 10s → 17s → 23s → 30s) or generate each clip separately and composite Bengali subtitles/logo cleanly in CapCut / Premiere / `index.html` (AI video models can sometimes warp Bengali typography).

- **Style Anchor (append to every prompt):**
  `Flat 2D Illustrator vector animation, After Effects motion graphics aesthetic, crisp dark ink outlines, subtle paper grain texture, cream (#FAF6EC), dark forest green (#134E3A), and muted pastel sage/sand/coral color palette. No 3D rendering, no photorealism, no cartoon exaggeration.`

- **Scene 01 (00–05s):**
  `A young Bangladeshi man sitting at a minimal wooden desk with a laptop and coffee mug. Four flat-vector cards — calendar, utility bill, to-do checklist, and clock — float around him in gentle chaos. Midway through, the utility bill card zooms slightly, turns alert red with an overdue visual pulse, and the man raises one hand in mild surprise with a tiny sweat drop.`

- **Scene 02 (05–10s):**
  `Smooth dark-green circular wipe transition to a clean minimal flat-vector smartphone displaying a WhatsApp-style chat interface. Four muted-pastel app icons (calendar, bill, checklist, clock) swoop in along smooth bezier curves and merge into the chat bubble with a soft green ripple, transitioning into a minimal geometric green leaf-spark chat emblem reveal.`

- **Scene 03 (10–17s):**
  `Split flat-vector motion graphic composition. Left side: smartphone WhatsApp chat where a message pops in and receives a checkmark reply, followed by a clean notification banner dropping from the top. Right side: four minimal pastel frequency cards lighting up sequentially, above an illustrated flip calendar and a minimal clock whose hands sweep smoothly to 9:00.`

- **Scene 04 (17–23s):**
  `Centered flat-vector smartphone. Three crisp illustrated document cards (an ID card, a utility bill, and a payment receipt) glide smoothly into the phone screen with green confirmation ripples. After a short pause, the ID card pops cleanly back out of the phone chat as a highlighted instant attachment preview.`

- **Scene 05 (23–30s):**
  `Minimal smartphone centered inside dotted elliptical orbit lines while small flat-vector icons (calendar, bill, microphone with audio waves, checklist, clock, document) smoothly orbit around it. The icons gracefully converge into a clean minimalist brand end card on a warm cream background with a dark green pill CTA button shape.`

---

## 4. How to Mix Real Bengali Voiceover into `index.html`
1. Record or generate your 30-second Bangladeshi Bengali voiceover as an `.mp3` or `.wav`.
2. Open `index.html` in Chrome or Edge.
3. Set your **Aspect Ratio** (`16:9` or `9:16`) and real **Website URL** in the right panel.
4. Click **Upload Bengali VO (.mp3 / .wav)** — the built-in upbeat electronic music automatically **ducks underneath** your voice!
5. Click **Export Video (.webm)** to save the complete 30-second video with animation, burned-in Bengali subtitles, music, SFX, and voiceover.

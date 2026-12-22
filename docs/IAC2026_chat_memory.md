# Chat memory: IAC 2026 volunteer video + Cutroom editor

Paste this into a new chat so it knows where we left off.

## Who I am / context
- I'm Murtaza. I volunteered at **IAC 2026** (International Astronautical Congress) in **Antalya**.
- **IAC 2027** is in **Poznań, Poland**.
- The video is a vertical (9:16, 1080×1920) social-media reel about my volunteering experience. I'll post it on Instagram, TikTok and LinkedIn.

## Current state
- **Latest version: v21** (62.6 s, 1877 frames at 30 fps, about −14 LUFS).
  - `IAC2026_edit_by_Claude_v21.mp4` (1080p, 52 MB) is **the one to post**.
  - `IAC2026_v21_preview_720p.mp4` (15 MB) is a quick-check copy with the same edit.
- v21 uses my newest daylight clips plus my re-exported takes from "I would like to thank" to the end. The audio is from my separate mic recordings, synced to the video.
- In v21 the lighting is locked to one wall colour frame by frame for the whole video, so there's no visible change at the thank-you cut.
- Optional idea I haven't approved or declined: to lift the energy at the end, trim "or interested or just want to see the experiences" and raise the music at the end.
- Possible improvement: the "I'm leaving IAC" clip was a 720p export. A 1080p export would be sharper.

## Script (what I say)
1. "Hello everyone, my name is Murtaza and volunteering for the IAC 2026 was an amazing opportunity that I got to experience."
2. Seeing projects and abstracts by brilliant engineers and students fuelled my passion for aeronautical and astronautical engineering.
3. The best part was networking, meeting astronauts, professors and engineers.
4. "I would like to thank TÜBİTAK, T3 and DIF for their immaculate support and efforts. Also a big thank you to all of the professors and students that helped me along the way."
5. "I'm leaving IAC 2026 with a promise to myself to come back next year. If you're passionate about aerospace or interested or just want to see the experiences, I would like to see you and all my friends in Poznań, Poland, IAC 2027."

## Edit structure (v21 timeline)
| Time | What's on screen |
|---|---|
| 0–1.5 s | **Intro:** jacket hanging on the wall. Floor cropped out, accelerating push-in, transition into me talking. |
| 1.5–30.5 s | **Talking, first take.** Inserts and scenes listed below. |
| 31.1 s onward | **Thank-you take.** Logo cards appear as I thank each one: TÜBİTAK (~32 s), T3 (~33 s), DIF (~34 s). |
| ~44.5 s onward | **"I'm leaving IAC" take.** |
| 60.4 s to end | **End card** with a rocket. |

Photo-collage scenes (polaroids on a starfield, cyan tag, aerospace sound effects):

| # | Scene | Time | Notes |
|---|---|---|---|
| 1 | EXHIBITION FLOOR | 9.3–12.8 s | |
| 2 | TO THE STARS | 15.3–18.5 s | Rocket fly-by |
| 3 | NETWORKING | 21.5–24.6 s | |
| 4 | ASTRONAUTS I MET | 26.9–31.1 s | |
| 5 | MY CREW | 40.8–44.5 s | Photos with the students and friends |
| 6 | SEE YOU AT IAC 2027 | 57.4–60.3 s | |

There are also a few single video and photo inserts at the moments where they fit what I'm saying.

## My style preferences (keep these)
- **Captions:**
  - Word-by-word, white text with the current word highlighted **cyan** to match my blue shirt (ASS colour `&HE6CD2D&`).
  - Bold font (Inter Black), max 3 words or 16 characters per chunk, placed in the lower-middle of the frame.
  - Spellings: **MURTAZA, TÜBİTAK, POZNAŃ POLAND** (caption says "POZNAŃ POLAND", not "Poland Poland").
- **Hook:** short.
- **Pacing:** leave small gaps (~0.6 s) between lines, nothing rushed, no surprise cuts of my lines.
- **Look:**
  - Bright, light mood, not dark.
  - Lighting must stay the same through the whole video, with no visible change between takes. This is very important to me.
- **Voice:**
  - Clear, not foggy.
  - Use my mic recordings rather than camera audio.
  - Light EQ and compression, no heavy noise reduction.
- **Music and sound:**
  - Background music ducked under my voice.
  - Aerospace-style sound effects on the scenes, with a riser into the intro.
- **Framing:** consistent framing.
- **Deliverables:** always send a 720p preview (~15 MB) along with the full 1080p file.
- **Feedback:** be brutally honest when I ask you to judge the edit.

## Technical notes (for whoever continues the edit)
- **Tools:** ffmpeg, faster-whisper ("small") for word timings, and Python/PIL for collages, logo cards and sound design.
- **Mic sync:** GCC-PHAT cross-correlation between the mic audio and the camera audio (accurate to about 1 ms).
- **Lighting lock:**
  - For each frame, measure the median colour of the bright, near-neutral wall pixels.
  - Smooth those values per take.
  - Apply a per-channel gain that holds the wall at one target colour.
  - Apply it **once**, to the un-locked base. Applying it twice made the first half too dark.
- **Old HDR clip:** the original thank-you clip was iPhone HDR (HLG, bt2020). That was part of why its lighting looked different. The re-exported clips are SDR, which matches better.
- **Final audio mix:**
  - Voice chain: high-pass 90 Hz, small low-mid cuts, +3.5 dB at 3 kHz, de-esser, compressor, loudnorm −16.
  - Music at −17 dB, sidechain-ducked under the voice.
  - Whole mix loudnorm'd to −14 LUFS, then limited.
- **Important:** the working files were in a temporary cloud container and may be gone. In a new chat I may need to re-upload:
  - the final v21 video
  - the raw clips
  - the mic audio
  - the photos and logos

## Other things from this chat
- **Cutroom:** an iPad-friendly, CapCut-style web video editor Claude built for me, published as a private artifact in my Claude account.
- **Offline version of Cutroom:** an offline (PWA) version was built but **not deployed**. Deploying it, or making any public repo for it, needs my explicit OK first.

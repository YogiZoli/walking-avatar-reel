---
name: walking-avatar-reel
description: Make a vertical Reel where a person's own HeyGen avatar walks naturally through their real location and speaks any language with accurate lip sync, cut into short clips between animations and motion graphics. Use for avatar walking Reels, clinic or shop promo Reels, or lip sync on generated walking footage.
---

# Walking Avatar Reel

A proven recipe (first approved December 2026 for a dental clinic) for short vertical Reels (9:16, about 30 s): the presenter's AI avatar WALKS naturally through their real location and speaks the script in their own cloned voice, in any language, with accurate lip sync. The presenter appears in short 2-4 s clips; between them come animations and motion graphics. Everything runs through the HeyGen MCP tools; cutting and assembly run in the HeyGen sandbox (sandbox_exec).

"Walking" means the person moves through the room. A spinning or sliding background behind a standing avatar is NOT walking.

## Rules
- Use only the presenter's own avatar and voice clone, made with their consent in their own HeyGen account.
- Before every paid HeyGen step, give an itemised credit estimate and wait for a clear yes.
- Never poll while a render runs: give a time estimate and wait until the user writes.
- Number versions (v1, v2 ...) and never delete older ones. Reuse existing assets; do not rebuild them.
- Deliver every finished video with a direct link and its location in HeyGen (Projects tab, project name, file name), plus a light preview (720p, about 3 MB).
- Honest content only: no invented results or testimonials. Health or before/after content only with real, consented material.

## 0. Setup (once per client and location)
Fill in this card and keep it in the project notes:
- HeyGen account (get_account_info), project name and project_id (create_project). Save every file there.
- Avatar group id (list_avatar_groups) and voice clone id (list_voices type=private).
- 3-6 photos or short phone videos of the real location (upload as assets).
- Brand: colours, font, CTA keyword, website or booking link.

Steps:
1. Make 2 looks of the presenter in the real location, from 2 viewpoints: create_prompt_avatar with avatarId = an existing look of the presenter, avatarGroupId = their group, referenceImages = one location frame, aspectRatio 9:16. Prompt: "The same person, identical face, same clothes. Caught mid-step, walking slowly toward the camera in exactly the room in the reference photo (name 3-4 room details). Keep the room layout unchanged. Eye-level camera, framed from mid-thigh up, whole head visible. Arms relaxed, hands visible, calm friendly face, mouth closed, looking into the lens. Natural daylight like a phone video, background only slightly soft, not a studio look. No text, no logos, no other people." About 1 credit each. Check the images before using them.
2. Make 2-3 walking base takes from those looks (section 2, step 4). These are reusable: later Reels only pay for voice and lip sync.

## 1. Approved structure (template, 25 fps, about 30 s)
| s | picture |
|---|---|
| 0.0-3.6 | presenter walks and says the hook (always on camera first) |
| 3.6-6.4 | presenter, viewpoint A |
| 6.4-9.7 | animation(s) |
| 9.7-12.4 | presenter, viewpoint B |
| 12.4-20.8 | offer graphic, supporting visuals |
| 20.8-23.2 | presenter, viewpoint A |
| 23.2-25.9 | urgency or detail graphic (avoid fixed dates that expire) |
| 25.9-28.1 | presenter, viewpoint B: the CTA line |
| 28.1-30.5 | big CTA keyword graphic |
One continuous master voice runs under the whole video. Presenter on screen about 13-14 s.

## 2. Recipe for a new Reel
1. Script: statements, not questions (a question mark makes cloned voices curl up). Have the client approve it.
2. Voice: one create_speech_without_player call for the whole script, with the voice clone, the script language, expressivenessBoost about 0.4 for a calm tone, withTimestamps true. Fix mispronounced words with inline IPA.
3. Plan which sentences are said on camera and which run under animations.
4. Walking take: image_to_video, model happywan-prime, 720p, first frame = a look image from setup. 5 s about 17 credits, 8 s about 27. Prompt core: "One continuous shot, no cuts. The person walks slowly and naturally forward through the real room, taking clear relaxed steps, while talking calmly into the lens the whole time. The camera glides backward in front of them at their walking pace, steady at eye level, so they stay the same size in frame. The room is solid and rigid: (room details) keep their shape and simply recede behind them with correct perspective. The room never spins, slides sideways, warps or changes. Arms swing slightly and loosely, no hand gestures. Calm friendly face, relaxed still eyebrows, small natural mouth movement, mouth unobstructed, eyes on the lens, head steady. Same face and clothes throughout. Natural daylight, realistic phone video look. No text, no other people." The take speaks invented English; that is expected.
5. Pace check: aim for about 1.0-1.4 steps per second. If slower, speed the take up in the sandbox BEFORE lip sync (setpts=PTS/1.35, atempo=1.35) and keep its own audio.
6. Walk audio: one WAV per walking take, exactly the take's length, with the presenter's sentences placed where the take will be cut. Silence between sentences is normal; the final video uses the master voice.
7. LIP SYNC RULE (this is what made it work):
   a. Video in = the walking take WITH ITS OWN ORIGINAL AUDIO. Never put the new voice on the video first: HeyGen then leaves the mouth unchanged. Never give a silent video: that failed.
   b. Audio in = the walk WAV from step 6, a separate file of the same length.
   c. create_lipsync with mode precision and disableMusicTrack true, no other options.
   d. Verify: compare mouth crops of the output with the source take. If they are identical, the lip sync did not run; do not use it.
8. Assemble with scripts/build_reel.py (edit the CONFIG block): frame exact segments (tpad plus trim), captions, brand overlay, master voice, loudness about -14 LUFS. Then check: every presenter clip's audio offset against the master is 0 ms, full decode OK, look at a contact sheet.
9. Save the final MP4 and a light preview to the project and deliver.

## 3. Measured costs (HeyGen, December 2026)
HappyWan Prime walking take 5 s about 17, 8 s about 27 credits. Precision lip sync on short clips about 0-1. Whole-script voice about 1. Look from a reference image about 1. Avatar 6 Turbo/Pro short clip about 1-3: good lip sync but the avatar stands still, so only for standing scenes. Sandbox editing and motion graphics: 0. A first Reel with 2 new walking takes: about 55-60 credits; later Reels reusing the takes: a few credits.

## 4. Lessons (do not repeat)
- Avatar III from a photo and Avatar 6 cannot walk. HeyGen Video 1 walking takes had jumping backgrounds; HappyWan Prime did not.
- Many gestures or eyebrow movement read as AI: ask for a calm face.
- A segment 0.12 s off its slot shifted sound against picture: keep every segment frame exact.
- Studio-looking backgrounds get criticised: use looks made from the real location.
- Dates in the video expire: prefer "for a short time only" wording.
- The sandbox expires after 10 minutes idle (1 hour max): save important files to the project and reload after expiry. Fonts must be downloaded again in each new sandbox.
- Never paste a new graphic over an already rendered video to replace an old one: an old frame can flash through at the cut. Rebuild with the build script, and always look at the very last frame.
- An English CTA keyword in a non-English voice can sound English: fix it with inline IPA, e.g. <pron ipa="/ˈʃtɔrt/">START</pron> for a Hungarian "start". Not every IPA phone is accepted (ɒ was refused); use the nearest accepted one.
- To change one sentence in an approved video: splice the new sentence into the old master voice in a silent gap, rebuild only the walk WAV of the clip that shows it, and lip sync that walk again (about 1-2 credits).

## 5. Approved formats (add-ons)

### Instagram comment CTA (approved December 2026)
What the viewer sees: during the presenter's CTA clip an Instagram-style comment sheet slides up over the presenter's chest (the face stays free). The viewer's comment box types the CTA keyword, it is posted, and the brand's account replies. The end card then shows the same keyword big.

Steps:
1. Build the Reel without the caption under the CTA clip (the card replaces it). Build the keyword end card as a normal segment of the build, never pasted over an old render.
2. In the sandbox, download Inter to fonts/Inter.ttf (https://github.com/google/fonts/raw/main/ofl/inter/Inter%5Bopsz,wght%5D.ttf) and run:
   python3 scripts/cta_comment.py IN.mp4 OUT.mp4 --start <CTA clip start s> --dur 2.2 --keyword <KEYWORD> --brand <handle> --brand_initial <letter> --reply "<reply text>" --brand_bg <hex> --brand_fg <hex>
   Localise the interface words with --title, --placeholder, --post, --author_tag, --you, --now (for Hungarian: Hozzászólások, Hozzászólás írása..., Közzététel, Szerző, te, most).
3. Timing defaults: typing starts 0.32 s after the card appears, posted at 1.05 s (while the voice says the keyword), reply at 1.35 s.
4. The keyword must be identical in the voice line, the lip sync, the comment card, the end card, the post caption and the comment-to-DM automation.

Cost: 0 credits. Pitfall: a narrower card let the caption below peek out at the side; the full-width, fully opaque card (x=40, width 1000, y=1060) fixed it.

### Stylised map zoom opener (approved December 2026)
What the viewer sees: the Reel opens on a clean drawn map. The camera zooms from the region to the client's country (gold highlight), a pin drops on the city, and a white card with the client's logo and the city name rises above the pin. The hook title sits on the map. A variant for patients from abroad starts in their country, a dotted gold arc flies to the client's city, then the same zoom and pin. After 2.0 s (3.2 s for the abroad variant) the map dissolves into the presenter's first walking clip.

Legal: draw the map yourself from Natural Earth data (public domain, no permission and no credit needed). Do not use Google Earth Studio or Google Maps imagery: they are not licensed for promotional videos and require on-screen attribution.

Steps:
1. In the sandbox download Lora.ttf, ne_50m_admin_0_countries.geojson and ne_50m_rivers_lake_centerlines.geojson (github.com/nvkelso/natural-earth-vector/geojson) and the client's logo.
2. python3 scripts/map_zoom.py map.mp4 --mode hu --logo logo.png --city <City> --title "<hook>" (edit the keyframes, the highlighted country codes and the city coordinates for another place; --mode dk is the abroad example with a flight arc and --from_label for the home city, written in the viewers' own language).
3. Join it in front of the finished Reel with a 0.2 s dissolve that starts 0.2 s before the map ends, and take the Reel from that same second, so the voice and the lip sync stay in sync: ffmpeg xfade=transition=fade:duration=0.2:offset=<map length - 0.2>, second input started with -ss <map length - 0.2>, audio copied from the Reel. Overlay the brand wave on the map too.
4. Check the first, the dissolve and the last frame.

Cost: 0 credits. Pitfalls: a very tight final zoom loses the country's shape (end at about 6 degrees of longitude); write the brand name exactly as the client writes it (or show their logo instead of typed text).

### Big title behind the walking presenter (approved December 2026)
What the viewer sees: during one walking clip, two big words of the spoken sentence rise and fade in behind the presenter, as if painted on the wall of the room. The presenter walks in front of them, so the head and shoulders cover part of the letters, which gives depth.

Steps:
1. Pick the walking clip whose sentence holds the key words (for example "you get a clear plan" becomes CLEAR / PLAN). Leave out the normal caption under that clip.
2. Export that clip's frames with exactly the scale and crop of your build, and make person masks for free with rembg u2net_human_seg (commands at the top of scripts/title_behind.py).
3. python3 scripts/title_behind.py fr mask walk_title.mp4 --lines "WORD1" "WORD2" --size 205 --y 150 --colors <dark hex> <accent hex>. The title starts 0.32 s into the clip and rises in over 0.4 s. The mask is smoothed over neighbouring frames and slightly blurred so the edge does not flicker.
4. Put walk_title.mp4 into the finished Reel at the exact frame range of that clip (ffmpeg overlay with enable='between(n,first,last)', brand wave on top) and copy the Reel's audio unchanged. Check the frame before, the first, the last and the frame after the range.

Cost: 0 credits. Pitfall: with the words in the middle of the frame (y about 330, size 250) the second word disappeared behind the body; the upper band (y about 150, size about 205) keeps both words readable.

### Freeze with colour pop (approved December 2026)
What the viewer sees: right after a key sentence the picture freezes for 0.8 s. A short white flash, the room turns grey, the presenter stays in full colour with a soft accent-coloured edge, and the picture punches in slightly. The sentence's caption stays in colour on top, then the next graphic starts.

Steps:
1. Find a silent gap right after the key sentence at the end of a walking clip (ffmpeg silencedetect on the master voice). The freeze starts there. Voice continuing over the frozen picture reads as a voiceover and is fine.
2. Take the clean frame (no caption) from the walking take at that moment, make its person mask with rembg, and run scripts/freeze_pop.py (commands at the top of the script).
3. Draw the caption on top again and overlay the brand wave. If the gap is shorter than the freeze, start the next graphic later and drop the same number of its last hold frames, so the total length and the voice stay unchanged. Overlay the block on the finished Reel at the exact frames, audio copied, and check the frames around both cuts.

Cost: 0 credits. Pitfall: a freeze frame taken from the finished video greys out the caption box too; use the clean walking take. Optional format: some brands may not want it, so follow the client's choice.

### Infographic loop (approved December 2026)
What the viewer sees: on the brand background a title and three numbered steps appear one by one, each exactly when the voice names it. Each step is a round picture (a centre crop of the client's own visual, or a drawn document icon with a check) with a number badge and a label. An accent-coloured line draws itself down to the next step just as that step appears (no static placeholder line), a soft light keeps running along the finished line in a loop, and the active step gently pulses.

Steps:
1. Find the start time of each step's phrase on the master voice (ffmpeg silencedetect). The slot must last until the last step's phrase has been fully spoken; it may cover a short walking clip whose sentence it shows. Never cut back to the presenter in the middle of a phrase, and never leave the presenter on screen for less than about 1 s.
2. Run scripts/infoloop.py: python3 infoloop.py mg_info.mp4 --title "<title>" --step "<label>|<image or icon:doc>|<seconds>" ... --dur <slot length> --bg <hex> --dark <hex> --accent <hex>. Each step's seconds = its spoken start minus the slot start minus about 0.08 s.
3. Overlay the result with the brand wave on the finished Reel at the exact frame range, audio copied unchanged, and check the frames before, at each step and after.

Cost: 0 credits. Pitfalls: ending the slot at the old cut showed the last step for half a second and cut the presenter in mid phrase; a grey line that appeared before the fill looked static; test clips should start and end in a silent gap, 1-2 s wider than the slot.

### Pointing caption (approved December 2026)
What the viewer sees: the presenter walks, raises a hand and points to the empty space beside the shoulder. Just as the finger arrives, one big key word pops out there in a box in the client's brand colours and brand font, then gently pulses. The box never covers the face.

Steps:
1. One new walking take with a pointing gesture (reusable): image_to_video, happywan-prime, 8 s, 720p. Add to the walking prompt: the arms swing for the first 2 seconds, then the person calmly raises the right hand to shoulder height and points with the index finger to the empty space beside the shoulder toward the right side of the frame, glances at it, holds the pose about 3 seconds and lowers the hand for the last second; the hand stays away from the face.
2. Find where the finger arrives (contact sheet, 2 frames per second) and pick a window of the slot's length that starts just before the hand rises.
3. Walk WAV: silence, the slot's master voice at the window start, silence, total = the take's length. Precision lip sync with the take's own audio as the video input.
4. Run scripts/point_caption.py: python3 point_caption.py cap --text "<word>" --font <brand font .ttf> --size <about 100> --cx <x> --cy <y> --n <slot frames> --start <finger arrival frame> --bg <brand box hex> --fg <brand text hex> --pulse 0.06 --period 15. Colours and font always come from the client's brand; the defaults are neutral.
5. Overlay segment (lip-synced take, build filter, caption frames, brand wave) on the finished Reel at the slot's frame range, audio copied unchanged; check the frames around the slot and scan the caption area frame by frame.

Cost: walk 8 s about 27 credits once, lip sync about 1, caption 0. Pitfalls: a small caption was too small and a thin accent bar at the box's side looked like a stray stripe: no side bar, big bold letters, at most about half the frame width beside the head; never take frames from an already captioned segment.

### Text hook above the head (approved December 2026)
What the viewer sees: in the first seconds a big two-line hook sits in the empty space above the presenter's head and says what the video is about; the presenter walks and points up at it. The box pops in and gently pulses, in the client's brand colours and brand font.

Steps:
1. One new look in the opening location with headroom (create_prompt_avatar): ask for the person a little smaller in frame so the top quarter of the picture above the head is empty. Check that the head top sits at about 20-25% of the frame height.
2. One walking take from it (happywan-prime, 8 s, 720p): the person points upward with the index finger to the empty space above the head, glances at it, holds the pose until about 4 s, then lowers the hand; the hand stays beside the head. Make a contact sheet: the model may start the gesture later than asked.
3. Pick the opening window so the pointing covers what is on screen. Walk WAV: silence, the opening master voice at the window start, silence. Precision lip sync; confirm the area that changed most is the mouth.
4. Run scripts/hook_above.py: python3 hook_above.py hk --lines "<line 1>" "<line 2>" --cx 540 --cy <above the head> --n <frames> --start <first frame> --font <brand font> --size <about 120> --gap 0 --bg <brand box hex> --fg <brand text hex> --pulse 0.06 --period 15. Short text on two lines allows about twice the letter size of a one-line sentence.
5. Overlay the opening (take, brand wave, hook) on the finished Reel, audio copied unchanged. With a map opener, dissolve the map into the take and start the hook at the end of the map.

Cost: look about 1, walk 8 s about 27, lip sync about 1, text 0.

### Myth or fact (approved December 2026)
What the viewer sees: a full screen in the brand background. Top half: a big red X icon on its own row, the myth label below it, then the myth. Bottom half: a big green check icon, the fact label, then the fact. The X pops in, the myth slides in and a thick line strikes through each line in turn; when the voice starts the fact, the check pops in, then the fact pops in and gently pulses.

Steps:
1. Use a non-presenter slot where the voice says the fact, widened into the silent edges of the clips before and after it. Do not insert a pause into the voice to win reading time.
2. Keep both texts short, one word or short phrase per line, no hyphenation. Health or legal claims need the client's approval.
3. Run scripts/myth_fact.py: python3 myth_fact.py mg.mp4 --myth "<line>|<line>" --fact "<line>|<line>" --myth_label "<word>" --fact_label "<word>" --fact_at <frame> --n <slot frames> --speed 1.2 --font <brand font> --bg/--dark/--accent <brand colours> --safe_bottom <top of the brand wave>. It fits the text size and centres the layout with equal space above and below.
4. Overlay it with the brand wave on the finished Reel at the slot's frames, audio copied unchanged.

Cost: 0 credits. Pitfalls: left/right halves forced hyphenation; a thin strike placed by font size missed the letters; icons beside the labels looked uneven.

### Word-by-word captions (approved December 2026)
What the viewer sees: one to three words low on the chest; the spoken word jumps into an accent-coloured box and pops slightly, the others are white with a dark outline.

Steps:
1. Word times of the master voice: the voice tool's word timestamps, or a speech-to-text with word times (faster-whisper medium worked). Fix misheard words from the script, merge spoken numbers ("80 000"). Save [[start, end, "text"], ...].
2. Run scripts/word_caption.py: python3 word_caption.py words.json capW --first <frame> --last <frame> --font <brand font> --size 92 --cy 1460 --stroke <dark> --hl_bg <accent> --hl_fg <dark> --hide <frame ranges with other text>. It writes one transparent PNG per frame.
3. Overlay the PNG sequence only where no other text is on screen, audio copied unchanged.

Cost: 0 credits.

### Phone with the client's real website (approved December 2026)
What the viewer sees: a drawn phone (no brand marks) slides up; the client's own mobile website scrolls inside it; the address shows in a browser bar under the notch and in an accent label under the phone.

Steps:
1. Full-page mobile screenshot of the client's own site (Edge or Chrome headless: --window-size=430,5200 --force-device-scale-factor=2.5 --screenshot).
2. Run scripts/phone_scroll.py: python3 phone_scroll.py site.png mg_phone.mp4 --n <slot frames> --url <domain> --font <brand font> --bg/--dark/--accent <brand colours> --scroll_from 0 --scroll_to 2000 --wave wave.png.
3. Best just before the comment CTA. Overlay on the finished Reel, audio copied.

Cost: 0 credits. Pitfall: a short browser bar let the notch hide the address (use 104 px).

### Number counter (approved December 2026)
What the viewer sees: up to four real numbers count up one after another in one column, accent-coloured numbers, dark labels, a short accent line under each.

Steps:
1. Only numbers the client states and confirms.
2. Run scripts/number_counter.py: python3 number_counter.py mg_counter.mp4 --n <slot frames> --item "<value>|<LABEL>" --prefix "<'more than' in the client's language>" --num_font <title font> --lab_font <caption font> --max_size 180 --stagger 10 --count 22.
3. Leave about 1 s with all final numbers on screen. Overlay, audio copied.

Cost: 0 credits. Pitfall: a 2x2 grid made the numbers too small.

### Break out of a phone screen (approved December 2026)
What the viewer sees: a phone stands in the real room with the presenter on its screen; the glass shatters, the presenter steps through into the room, the frame falls away; then a short dissolve into a calm walking clip with the hook.

Steps:
1. Start frame: scripts/phone_start.py <real room photo with the presenter> start.jpg --screen_w 700 --ratio 2.3 --top 250 --crop "0.10,0.12,0.90,0.88". The phone must cover the presenter's figure in the blurred background.
2. image_to_video, HappyWan Prime, 5 s, 720p, first frame start.jpg, prompt: the glass screen cracks and shatters into shards toward the camera, the person steps through the broken screen into the real room as a full-size person, the empty frame falls away, mouth closed while the glass breaks, room rigid, calm face, no text, no other people. About 17 credits.
3. Use only the effect part (about 0-1.3 s), dissolve 0.12 s into an approved calm lip-synced walk that says the hook. Shift the rest of the Reel and the voice by the intro length.

Pitfalls: without the word "shatter" the phone only slid away. The talking part of the generated take had too much facial mimicry and a short silent tail showed silent mouthing: never use it for speech, and end every presenter clip within 0.05 s of the last word. A silent intro plus a room change can feel like two scenes: show the hook text during the shatter or start the sentence there if needed.

### Default Reel order
Open with the phone break-out dissolving into the presenter with the text hook (or straight on the text hook without it). Then pointing caption, myth or fact, title behind with word-by-word captions, number counter, offer graphic, infographic, phone with the website, comment CTA, end card. A map opener only for travel offers; otherwise the map can sit mid-video without a title (map_zoom.py --title "").

### CTA keyword
Always take the keyword from the client's setup card; the default is START. It must match the live comment-to-DM automation. When a new CTA sentence is spliced into an existing voice track, keep a natural pause of about 0.4-0.5 s before it, and move the lip-synced CTA clip's start by the same amount.

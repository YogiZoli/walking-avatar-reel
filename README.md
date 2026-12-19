# Walking Avatar Reel

A Claude skill for making short vertical Reels (9:16, about 30 seconds) in which a person's own HeyGen avatar walks naturally through their real location and speaks any language with accurate lip sync, cut into short clips between animations and motion graphics.

First approved in December 2026 on a real client project (a dental clinic Reel in Hungarian).

## What it solves
- Avatar from a photo cannot walk, and "moving background" tricks look fake. This recipe generates real walking footage from looks made of the actual location.
- Lip sync on generated walking footage often fails. The skill documents the exact input order that works (the walking take with its own original audio, plus the new voice as a separate file of the same length, precision mode), and how to verify that the mouth was really redrawn.
- Keeps the presenter in short 2-4 s clips with one continuous voice track, so the result stays in sync and looks natural.

## What you need
- Claude with the HeyGen connector (MCP), including the HeyGen sandbox tools.
- A HeyGen plan with credits. Measured December 2026: a first Reel with two new walking takes about 55-60 credits; later Reels that reuse the takes a few credits.
- The presenter's own avatar and voice clone, created with their consent in their HeyGen account.
- A few photos or short phone videos of the real location.

## Install
Add the folder as a skill in Claude (SKILL.md at the top level). Then ask Claude for a walking avatar Reel; it fills the setup card with you first.

## Files
- `SKILL.md`: the recipe Claude follows.
- `scripts/build_reel.py`: assembles the finished parts in the HeyGen sandbox (frame exact cuts, captions, brand overlay, master voice, loudness). Edit its CONFIG block.
- `scripts/cta_comment.py`, `scripts/map_zoom.py`, `scripts/title_behind.py`, `scripts/freeze_pop.py`, `scripts/infoloop.py`, `scripts/point_caption.py`, `scripts/hook_above.py`, `scripts/myth_fact.py`, `scripts/word_caption.py`, `scripts/phone_scroll.py`, `scripts/number_counter.py`, `scripts/phone_start.py`: the approved extra formats (comment CTA, map zoom, big title behind the presenter, freeze with colour pop, infographic loop, pointing caption, text hook above the head, myth or fact, word-by-word captions, phone with the client's website, number counter, break out of a phone screen). Usage is at the top of each script and in SKILL.md.

## Use responsibly
Only use avatars and voices of people who agreed to it. Keep content honest: no invented results or testimonials, and use only real, consented material for health or before/after content.

---
name: jarvis-static-ad-creator
description: Make image ads and short animated ads for Meta in the member's brand, from the approved offer and the same angles as their video scripts. Photo-led by default (the member's real photos, or scenes they generate from prompts Jarvis writes), with exact text rendered by script in 4:5 and 9:16, still and 7 second animated. Use when the member says "make my static ads", "image ads", "ad images" or "Meta ads without video". Not for video editing (video editor skill) or campaign setup (Meta campaign setup skill).
---

Version: 2026-11-26.7

# Jarvis Static Ad Creator

Module 5. Image ads that look like the winners on Meta, not like templates: a real scene, one idea, big exact words, and movement. Every ad is delivered as a still and a 7 second animated version, in 4:5 (Feed) and 9:16 (Stories and Reels).

## The order, every time

1. **Read HQ first** (jarvis-hq): the active Offer, the Funnel row (brand colours, font, logo, landing page URL) and the AdCreative script rows (their angles). Statics test the same angles as the videos. If the Funnel row has no brand, stop and ask the member to finish the landing page palette step first. Never invent a palette.
2. **Ask for images before anything else,** in one message:
   "Image ads work best with a real scene. Do you have photos I can use: you on a job, your van, your team, your work, a phone in hand? Send 3 to 6, and make sure anyone in them is happy to appear in an ad. No photos? I'll write you prompts to paste into ChatGPT or Gemini (free), or Higgsfield if you have it, and you send me what comes back."
   - Photos sent: go to step 3.
   - No photos: write 3 to 6 prompts from `references/image-prompts.md`, adapted to their niche and angles. Wait for the images.
   - The member wants none at all: say the text-only versions are the fallback and will likely do worse, then use them (end of this file).
   Never use Base44's built-in image generation. Never put a real person's face in an ad without their permission, and never generate a fake customer, a fake review or a fake screenshot of a real conversation.
3. **Look at every image** before planning. Check it fits the niche and the target market, has no text or gibberish in it, and has open space (sky, wall, desk) for the words. Reject a weak image and say why in one line.
4. **Plan 3 to 6 ads** across different formats and angles, never 5 recolours of one idea (Meta treats near copies as one ad). For each: format, angle, image, the exact on-image words, primary text, headline, the next step. Offer 3 headlines per ad, each a different type: specific, curiosity, identity, contrarian, mechanism, or proof (only with real proof). Then a plain-language pass on every line. Show the plan and wait for "go".
5. **Render** with `scripts/render_photo.py spec.json out_dir --motion` (spec below).
6. **Check against the benchmark** in `references/benchmark/` (approved 26 Nov 2026): open the stills and compare yours side by side. Each ad must pass all of these, or fix and re-render:
   - one idea, readable in a glance on a phone;
   - the words sit in open space, never over a face or the subject;
   - every word inside the safe area, nothing cut, no seam or streak where the photo was extended;
   - the image shows the problem or the outcome, not a random stock scene;
   - no price, no urgency, no invented number or result;
   - looks like the benchmark's level of finish, not like a template.
   Look at a frame of each MP4 too (early, middle, end).
7. **Deliver** both files of each ad and the copy, then **write to HQ**: one AdCreative row per ad (type static, name [Angle] Static[n], angle, file_link (9:16), feed_file_link (4:5), primary_text, headline), status ready once the member approves. Read the rows back before saying it's done.

## Formats (render_photo.py)

| Template | What it is | When |
|---|---|---|
| `headline` | The outcome in huge type in the open part of the photo, one word on an accent block, a short line, the next step on a dark pill | Offer-first: the most reliable winner on Meta |
| `notify` | Missed-call cards drop in over the photo, the phone in the photo glows with each call, then the cost line | Any offer about missed calls or slow replies |
| `postit` | A handwritten sticky note asking the question, the answer under it | Curiosity and native feel |

Not built yet (say so, offer the closest built one): us vs them split, before and after, carousel, testimonial (use the member's real, permitted screenshot laid out by hand).

Spec, one object per ad, with the brand from the Funnel row:
```json
{"brand": {"primary": "#0F2A44", "accent": "#F5B700", "name": "Jake Miller", "handle": "@roofcallpro"},
 "ads": [{"id": "roofer-headline", "template": "headline", "photo": "photos/roofer.png",
          "focus": [0.6, 0.6], "subject_top": 0.29, "phone": [0.657, 0.627],
          "line": "You can't answer the phone from up here.", "hero": ["phone"],
          "sub": "We answer every call and book the inspection while you work.", "next": "See if it fits your business"}]}
```
- `focus`: where the subject is, as fractions of the photo (x, y). `subject_top`: how far down the photo the subject starts (the top of the head); text never goes below it. `phone`: where a phone is, if any, for the glow. Read these off the image by looking at it: 0 is the left or top edge, 1 the right or bottom.
- `notify` adds `rows` ([label, time] per card) and `line`; `postit` adds `note` and `answer`.
- The full approved example is `references/benchmark/roofer-spec.json`.

What the renderer does on its own: a landscape photo in a tall frame keeps the subject whole (open sky is extended upward and feathered; a busy top gets a blurred fill instead); type shrinks until it fits above the subject; with no open space at all, text goes on a dark wash and it prints a note asking for a better photo; dark or light text is picked from what's behind it. It stops with a plain message if a photo is missing.

## Copy rules

Lead with the buyer's outcome or the cost of the problem, in their words. One idea per ad. Primary text: the first 40 characters must work alone (Reels shows about that much), about 125 characters in all. Headline: 40 characters or fewer. Match the ad's promise to the landing page. No price, discount, deposit, urgency, invented result, fake testimonial or fake engagement.

## Blake’s marketing preferences  -  confirmed 22 October 2026
For this programme’s student marketing: do not publish offer prices, deposits, retainers or dollar-valued fee waivers in ads, landing pages, VSLs or the public offer statement. Keep pricing/economics in private sales and planning documents. Lead with the buyer’s actual desired outcome (for example sold jobs and cash collected), then explain the mechanism. Intermediate metrics such as replies or appointments support diagnosis; do not automatically make them the main promise. Do not invent a revenue number to make the headline stronger.
A work-free remedy means continued agreed work without the specified management fee until the agreed result; define the target, measurement, responsibilities and costs behind the plain-language promise. Make material conditions accessible. Do not silently replace that remedy with a published price discount.

## Text-only fallback

Only when the member has no images and doesn't want to generate any. `scripts/render_static.py spec.json out_dir` (stills) and `scripts/render_motion.py spec.json out_dir` (animated) take templates `callout` (who, line, sub, next), `post` (a native text post from the member's own name and handle; text, dark) and `scene` (drawn missed-call cards, line, sub). Same sizes, safe areas and checks. Tell the member these usually do worse than photo-led ads.

## Funnel fit

Image traffic can arrive less educated than video traffic. Judge ads on applications and booked calls, not cheap clicks. Generating an image implies no performance claim.

---

## Appendix: static visual analysis
The frame files named below (static-cues/...) were inspected in October and are not shipped with this skill.

### Static creative references inspected 22 October 2026

Source: Jeremy Haynes, https://www.youtube.com/watch?v=4C-2ab6rD9M . Full native captions retrieved; relevant passages read; sampled and targeted frames inspected. Not a full motion watch. Performance rankings are his reported experience, not independent results or guarantees.

## Actual visual specimens
- 03:05, static-cues/frames/cue_0002.jpg: webinar acquisition ad with a recognisable presenter on the right, a concise outcome headline on the left, light background, one brand accent and a small action cue. The surrounding platform copy explains authority and next step. Lesson: the image is one persuasive idea, not a compressed landing page. Do not borrow the person, logos, client claims or copy.
- 11:58, static-lesson/frames/frame_0218.jpg: carousel slide uses a workday scene occupying the upper area and a contrasting bottom block listing specific felt symptoms. This makes the problem recognisable before explaining the product. Lesson: show a familiar situation and concrete consequences. It is an insoles example, not evidence for an AI offer.
- 12:10, static-cues/frames/cue_0004.jpg: social-post style carousel cover, black background, identity row, short lines, concrete claim then a reason to swipe. Lesson: native-looking content can carry an argument sequentially. Use original text and actual author identity; no fake verified badge or invented metrics.
- 14:28, static-cues/frames/cue_0005.jpg: a short genuine-looking testimonial screenshot dominates the frame. Lesson: one specific credible voice rather than tiny quote cards. Source authenticity/results not independently audited; use only authorised own testimonials in production.

## What the lesson says about funnel fit
02:27 to 03:35 discusses images and the risk that VSL-call leads arrive undereducated; evaluate the entire call funnel, not CPC alone. 03:37 to 05:08 distinguishes text-over-B-roll reels from still images and stresses readable, curiosity-led text. 11:47 to 12:28 discusses carousel sequences, including native-text presentations. 13:27 to 14:12 distinguishes curiosity from buying intent for memes. 14:14 to 15:06 says execution/context matter for testimonials.

## Blake's separate preference
Blake explicitly wants direct callout, story-post-like ads as an option. That is a user creative direction, not something verified from the inaccessible Scale Info Ad Library. Keep it in the skill and test it; don't incorrectly attribute it to an inspected Meta ad.
Suggested original treatment: plain strong background, clear audience address, one costly problem or outcome, short mechanism/next action. Large type, human sentence rhythm, generous margins. Avoid decorative step diagrams, a footer-sized disclaimer wall and three identical minimal posters masquerading as different formats.

## Access gap
The supplied Scale Info Meta Ad Library returned blank in two public Chrome routes; web retrieval was throttled. No Scale Info ad images were inspected. The library therefore remains incomplete for that specific advertiser. Do not label these screenshots as Scale Info swipes or proven winners.

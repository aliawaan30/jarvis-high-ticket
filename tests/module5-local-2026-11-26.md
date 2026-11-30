# Module 5 local test and QA, 26 Nov 2026

Local only (Linux sandbox, same kind of machine as Base44). No Base44 or student test is claimed here.

## Package consistency: 60 of 60 checks pass
Lesson prompts match the 4 pack skills; every AdCreative field and status the skills use is defined in jarvis-hq;
every Module 5 skill reads and writes AdCreative; no skill writes ads into the outreach Campaign table; CTAs go to the
landing page; no price, urgency or em dashes; skill versions match the index; pack layout installs cleanly
(SKILL.md directly in each folder, no song list, no caches, 4 MB). Two bugs found and fixed: feed_file_link was
missing from HQ, and the brain's version in the skill index was stale.

## Video editor, ad mode (synthetic recording: 3 hooks, one body, one CTA, room noise)
1. One recording, 3 ads: each storyboard kept its own hook plus the shared body and dropped the other hooks.
2. All 3 rendered with hook title, end card, captions, sound and a 4:5 feed copy. Sizes 13 to 14 MB (9:16) and
   about 10 MB (4:5), under the 22 MB target.
3. Gate: hook 3 PASS (after fixing captions in the button column and a frozen list). Hooks 1 and 2 first failed
   pacing; after the push-in fix hook 1 PASS. Remaining warnings come from the synthetic clip (no face, robot voice,
   no music library).
4. Safety rails: blake taste refuses hook titles and end cards; ad layers refuse before the cut; unknown taste or
   preset stops with a plain message; the dead silence check finds all 24 drops in the 25 Nov Base44 draft and 0
   in the new drafts.

## Ad scripting, simulated for a test student (AI receptionist for Texas roofers, no proof yet)
Six scripts, 3 hooks each, written to the skill and checked by script: 4 angles, proof skipped because there is no
proof, 6 different filming settings, no price, no invented numbers, no banned words. Script 6 came out under 75
words with every hook; the skill's review step now counts words per hook.

## Meta campaign maths, 4 scenarios
The skill's own example reproduces exactly ($500 per booked call, $167 per application, $100 a day, 3 or 4 ads).
Small budget triggers the outreach-first warning; the loss limit caps the budget; the kill, keep and scale rules
gave the expected decision for 4 simulated ads.

## Not tested
Base44 end to end; real faces and voices; transcription on Base44; a licensed song in the library; static ad
rendering (the skill has rules, no renderer yet); Ads Manager screens (Jarvis guides, the student clicks).

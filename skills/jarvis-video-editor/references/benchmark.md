# The benchmark: what proven short-form edits do

Built 25 Nov 2026 from 29 videos that already won: 14 organic reels at 5x to 80x their account's
median views, and 15 Meta ads that have run 30 to 414 days. Read frame by frame (no audio), so
music and sound effects are not measured yet, and cut counts miss some jump cuts. Treat the
numbers as ranges, not exact targets. The niche spread is still mostly AI, coaching and agency
offers; local business and service videos are being added.

## What almost every winner does (both tastes keep these)

| What | Benchmark | How the skill does it |
|---|---|---|
| Captions position | On the chest, mid frame (22 of 28) | `captions.y_center`, Instagram safe box |
| Caption size | 1 to 3 words at a time (most) | `captions.max_words` 3 |
| Caption motion | Word by word or phrase pop (most); static subtitles only on plain ads | word pop with a spring |
| Keyword highlight | About half the videos, one colour, sparing | one keyword a caption, max 40% of captions |
| Hook | Text on screen within 2s (23 of 29) | captions from the first word; hook title is optional (below) |
| Visuals | Real screenshots, UI cards, diagrams (17 of 29), not stock footage | `shot` pop-ins of real screenshots |
| Length | Median about 55s; reels shorter than ads | keep whole thoughts; reels aim under 60s |
| Clean cuts | Not every winner has them, many clip words | measured-silence cuts, flub removal, QA gate: this is our edge |

## Where winners differ: the three presets (benchmark taste)

| Preset | Cut pace | Punch-ins | Sound | Music | Benchmark examples | Use for |
|---|---|---|---|---|---|---|
| calm | single take to a few cuts, no floor | none | off | optional | Leila Hormozi podcast clip, Atom Acquisition ad (147 days), Maker School ad, ehmad_ai podcast | podcasts, testimonials, dentists, med spas, premium brands |
| standard | a change every 5 to 10s (max 12s held) | up to 3 | light: hook turn and punch-ins | recommended | nicholas.puru (80x), zeeeljain (27x), jasoncooperson (24x), Apex Prime real estate ad | most business owners and service providers (default) |
| energetic | 15+ changes a minute (max 6s held) | up to 5 | full | recommended | Colton T. Havens ad (240 days), SMB Team ad, Businessai ad | coaches, hard-selling offers, direct response ads |

Median across all 29: about 8 scene changes a minute. 5 of the 29 are single takes.

## Blake taste vs benchmark taste

Same engine and craft. They differ only here:

| Switch | blake | benchmark |
|---|---|---|
| Pace | a cut or punch-in every 2.5 to 5s, fail any shot held over 7.5s | set by preset |
| Music | required on every video | recommended (calm: optional) |
| Sound effects | full, required | by preset: off, light or full |
| Highlight colour | Blake's green | the creator's brand accent |
| Hook title at the top | never | on for ads (`hooktitle`) |
| Split screen | not used | face plus visual, two-person call (not built yet) |
| Animated list | never | `steps` when the speaker lists steps |
| CTA | none | end card on ads (`cta`); comment keyword pop not built yet |

Default taste is blake until the side by side test (5 clips, both tastes, blind panel plus real
posting) picks a winner.

## Picking a preset

Ask what the video is for only if it isn't obvious. Otherwise decide:

1. A podcast, interview, testimonial, or a calm premium brand: calm.
2. A business owner or service provider teaching or explaining: standard.
3. A coach, a hard offer, or an ad meant to stop the scroll: energetic.
4. When unsure: standard.

## Sources

The full sheets are in the project: Short_Form_Video_Benchmark (340 rows: 37 outliers, 303 ads)
and Shortlist_Edit_Breakdown (29 rows, 16 columns per video).

# Brand (set this up for the creator on the first run)

Jarvis asks the creator for their brand colour and name, then fills in the block below. If the
creator has a Funnel or Agency HQ record with a brand colour, use that instead of asking.

`accent` is the one highlight colour: the keyword in a caption, a big number. Pick a colour that
stays readable as text on skin and clothing (bright yellow, green, orange, pink or cyan work; navy,
dark red and grey don't). Default is yellow, the most common highlight in the benchmark.

```json
{
  "accent": "#FFD23F",
  "ink": "#FFFFFF",
  "bg": "#0E0E13",
  "name": "",
  "handle": ""
}
```

## Mishear list

Single words the transcriber gets wrong: the creator's name, business, product, niche words.
Add one row each. (Phrase fixes go in the job's edit.json under captions.fix.)

| Heard | Correct |
|---|---|
| base44 | Base44 |

## Fonts

Captions use assets/fonts/display.otf (Inter Display ExtraBold, free licence). To use a brand font,
replace that file with the creator's licensed .otf or .ttf, keeping the name display.otf.

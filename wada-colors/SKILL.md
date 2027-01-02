---
name: wada-colors
description: "Choose good-looking colors from Sanzo Wada's 348 Japanese color combinations and turn them into a usable light and dark theme. Use when picking or changing colors, a palette or a theme for an app, website, slide deck, chart, poster or logo, when a design looks bland or its colors clash, or when someone mentions Wada, Sanzo or Japanese color combinations. Includes a viewer that opens in the browser so people can see and choose the colors themselves."
---

# Wada colors

Pick from combinations that a colorist already balanced, instead of inventing hex values.

Colors that are already decided win. If the project has a brand guide, only use this for what the guide leaves open, or when the user asks to replace those colors.

## Steps

`scripts/wada.mjs` is in this skill's folder. Call it by its full path. It needs Node 18 or newer and nothing else, on macOS, Windows and Linux.

1. **Translate the request into filters.** Think about the mood, what the thing is for, and any color that must stay.

   ```
   node <skill>/scripts/wada.mjs find --hue blue --hue red --tone calm --count 3
   node <skill>/scripts/wada.mjs find --near "#1c4e80" --avoid pink
   ```

   Hues: red, orange, brown, yellow, green, teal, blue, purple, pink, neutral. Tones: calm, vivid, light, dark. Repeat `--hue` to require several. Few results? Drop the tone first.

2. **Shortlist three to five that really differ**, and look at each with `get <number>`. It shows how the colors work as background, text and accent. "Adjusted" means the original was not readable enough and was made lighter or darker.

3. **Let the user see them.** Hex codes mean little to people.

   ```
   node <skill>/scripts/wada.mjs show 28 60 144
   ```

   This opens the viewer with your shortlist on top and all 348 below it. On a machine without a screen, add `--no-open` and give the user the path. Recommend one and say why in a sentence. If the user left the choice to you, pick it and carry on.

4. **Apply it.** `get <number> --css` prints CSS variables for light and dark. For Swift, Tailwind or anything else, use `get <number> --json` and write the values in the project's own format. Put the combination number in a comment, so the source can be found again.

## Using the colors well

- Let the background take most of the space and the accent the least. A combination spread out evenly looks like a flag.
- Give each color one job. If red means recording, don't use it for links.
- Don't add colors from outside the combination, except for a status such as an error, or black and white.
- Don't rely on color alone to tell things apart. Add a word, an icon or a shape.
- Check text you color yourself with `contrast <text> <background>`: at least 4.5, or 3 for large text and icons.
- Two-color combinations suit posters and logos. For an app, three or four give more to work with.

The hex values are conversions of printed inks, so they are close to the book but not exact. Source and license: `data/LICENSE.md`.

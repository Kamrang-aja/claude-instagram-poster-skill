---
name: ig-poster
description: Plan and produce Instagram (and Threads) posts for any business in a bold "editorial poster" style that stays on-brand. Covers the brand profile, research into topics that are current, a monthly calendar with upload times, captions, and the 1080x1350 PNG visuals with a feed-grid preview. Use when the user wants Instagram posts, an IG feed, a content calendar with visuals, "postingan IG", "visual feed", "konten bulan ini", or "tebak-tebakan/kuis" posts, for SITUSKU or any other business.
---

# IG Poster Studio

Workflow for one person who posts manually. Claude prepares the calendar, captions, and images; the owner uploads them. Never post or schedule automatically.

Write in the language of the business's audience. For Indonesian businesses, use Indonesian and the form of address the business already uses ("Anda" or "Kak").

When the owner asks how to use the skill, point them to `PANDUAN.md` (recipes per post type, in Indonesian).

## News from a link (`foto-berita`)

Read the article, note every number, its date and the original data source. Use only numbers the source states; tell the user about any claim you could not confirm. Find a free-license photo (Unsplash/Pexels, not Unsplash+), never the article's own photo; download it only if the user asked for a photo or approves. Fill `sources` and `credit`, link the article and credit the photographer in the caption, and tie the summary to the business without inventing claims.

## 1. Brand profile (once per business)

Look for `brand.json` in the project's visual folder. If it is missing, ask for these or pull them from the business's website:
- name, Instagram handle, website/link-in-bio
- logo (PNG/SVG, preferably a light icon) and whether a dot sits after the name
- colors: **one** strong primary (plus lighter/darker shades), a paper off-white, ink, dark, and a glow accent used only on dark backgrounds
- fonts (Google Fonts): a display font for the condensed poster type, a heading font, a body font, and a mono font for labels
- what the business sells, its target customers, prices, and claims that must not be made

Template: `assets/example/brand.json`. If the brand has no condensed font, `Archivo` with `display_stretch: 66%` gives the poster look. **Colors and logo always come from the brand.** Reference images the user sends are for layout and mood only. Never copy their colors.

## 2. Research topics that are current

Before writing the calendar, do 2–4 WebSearches (the current year + industry + country, Instagram trends, how customers search: Google, Maps, AI assistants). Keep only what applies to this business and can be phrased without made-up numbers. Use `references/strategi.md` for the content mix and the interactive post ideas.

## 3. Calendar (markdown, one file per month)

- Mix: **~70–80% single images**, **at most 1 carousel a week** (3–6 slides, only for checklists, portfolios and step-by-step guides), **1 interactive post a week** (`tebak`, `pilih`, myth/fact).
- Pillars: education, proof/portfolio, behind the scenes, interaction, offer (offer ≤ 10–15%).
- For each IG post give: date, upload time, format, post ID (`MM-DD-short-name`), template, caption (hook in the first line, ≤ 2,200 characters, 3–5 hashtags), and a Story idea. For each Threads post give: time and text (≤ 500 characters).
- Verify every price or claim against the business's website before putting it in a visual. Ask the user when unsure.
- Caption rules: no em dashes, no empty bait ("Setuju?"), no "it's not X, it's Y", and no AI-sounding words. For a quiz, ask for answers in the comments and reveal the answer in a pinned comment or Story the next day. Sometimes close with a share CTA ("Kirim ke teman yang..."): sends/shares are a strong ranking signal.

## 4. Visuals (feed.json → PNG)

Write `feed-<bulan>.json` next to `brand.json` (complete example covering every template: `assets/example/feed.json`, result: `assets/example/grid.png`). Each post has an `id`, a `type` (template), and fields; a carousel uses `slides: [...]`. The full field list and when to use each template are in `references/templates.md`.

Short version: `foto-berita` (big photo + banner + headline band, for news), `vintage` (sepia photo + editorial labels + ornament band), `agency` (person on the right + mixed-weight title + services card), `pop` (duotone photo + outline text + shapes), `split` (color panel + slanted photo), `promo` (waves + confetti + product photo + discount sticker), `ulang` (repeated word + mockup), `kertas` (torn paper + tape), `berita` (newspaper + BREAKING NEWS banner), `quote` (highlighted quote), `spotlight` (client/portfolio + pill cards), `tebak` (guess the word), `pilih` (A/B/C, myth/fact, quiz), `daftar` (one-image checklist), `harga` (price list), `poin` (carousel slide), `teks` (big statement), `file` (an existing image), `keep` (leave the folder as it is).

**Avoid a monotonous feed:** follow `references/gaya-visual.md`. Never use the same template twice in a row; alternate typographic posters and photo posters. Photos must be the owner's own or free-license (Unsplash/Pexels, not Unsplash+); ask before downloading unless the user asked for photos. Reference images (Pinterest etc.) are for layout only: never copy their colors, logos or photos.

Render:
```
python ~/.claude/skills/ig-poster/scripts/render.py brand.json feed-<bulan>.json [--only ID-PREFIX]
```
Output: `<id>/01.png…`, `<grid>.png` (profile preview, newest first), and `<grid>-semua.png` (every slide). It needs Edge or Chrome; it uses no Playwright.

Text rules in the feed: `*word*` = accent (blue text on a light background, a highlight block on a blue or dark background), and `\n` = line break. Break headlines yourself with `\n` into 2–3 short lines. The renderer also shrinks headlines that are still too long.

## 5. Check before handing over

Open `<grid>-semua.png` and look at it yourself. Check for:
- text that overlaps or is cut off
- a label covered by a banner
- an accent that wrapped badly

Then open `<grid>.png`: backgrounds should alternate (paper / primary / dark) so the profile has a rhythm; avoid the same background 3 times in a row. Fix the feed and re-render only the post that changed, with `--only`. Send the grid to the user and keep the calendar file in sync with the feed (post IDs and text must match).

Style reference (approved): `assets/contoh-gaya.png`.

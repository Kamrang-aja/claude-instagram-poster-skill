# ig-poster

A [Claude Code](https://claude.com/claude-code) skill for planning and producing Instagram (and Threads) posts in a bold, clean **editorial poster** style that follows each business's own colors, logo and fonts. You can use it for any business.

![Contoh gaya](assets/contoh-gaya.png)

**Panduan lengkap (Bahasa Indonesia): [PANDUAN.md](PANDUAN.md)**: what to ask for each kind of post (news, quizzes, promos, portfolio, checklists, calendars), how to edit `feed.json`, content rules, and troubleshooting.

## What it does

1. **Brand profile**: asks for, or reads from the website, the colors, logo, fonts, products and target customers, and saves them to `brand.json`.
2. **Topic research**: searches for current topics and trends relevant to the business.
3. **Monthly calendar**: posting schedule and upload times, captions with a hook, and Threads posts. Mostly single images, at most 1 carousel a week, and 1 interactive post a week (guess-the-word, quiz, myth or fact).
4. **News posters**: reads a news link, checks every number against the source, finds a free-license photo, and shows the source on the poster.
5. **Visuals**: renders `feed.json` into 1080×1350 PNGs, plus a profile-grid preview.

Posting stays manual. This skill never posts automatically.

## Install

```bash
git clone https://github.com/Kamrang-aja/claude-instagram-poster-skill.git ~/.claude/skills/ig-poster
```

Requirements:
- Python 3.9+
- Microsoft Edge or Google Chrome (used headless for screenshots)
- An internet connection, to load Google Fonts

No other Python packages are needed.

## Usage

In Claude Code, just ask, for example: *"buatkan postingan IG bulan depan untuk usaha kopi saya"*. Claude will follow `SKILL.md`.

To render manually:

```bash
python scripts/render.py path/brand.json path/feed.json [--only PREFIX-ID]
```

Output:
- `<out>/<id>/01.png` (02.png and so on for carousels)
- `grid.png`: profile preview, newest post first
- `grid-semua.png`: every image

Try the example:

```bash
cd assets/example && python ../../scripts/render.py brand.json feed.json
```

![Contoh output](assets/example/grid.png)

## Templates

`foto-berita` · `vintage` · `agency` · `pop` · `split` · `promo` · `ulang` · `kertas` · `berita` · `quote` · `spotlight` · `tebak` · `pilih` · `daftar` · `harga` · `poin` · `teks` · `file` · `keep`

Fields and when to use each template: [`references/templates.md`](references/templates.md). Content strategy: [`references/strategi.md`](references/strategi.md).

## Structure

```
SKILL.md              instructions for Claude
PANDUAN.md            usage guide for the owner (Indonesian)
scripts/render.py     renderer (feed.json → PNG + grid)
references/           templates & content strategy
assets/contoh-gaya.png
assets/example/       brand.json, feed.json, logo.svg, foto-*.jpg, grid.png (example covering every template)
```

Example photos (Unsplash License):
- `foto-contoh.jpg`: Valentin Lacoste, [Unsplash](https://unsplash.com/photos/busy-airport-terminal-with-people-and-departure-boards-j-8hid1nHcM)
- `foto-pria.jpg`, `foto-wanita.jpg`: Vitaly Gariev, [Unsplash](https://unsplash.com/photos/flsmsEmZ044) and [Unsplash](https://unsplash.com/photos/qAuSGkePHV0)
- `foto-hp.jpg`: Swello, [Unsplash](https://unsplash.com/photos/hand-holding-phone-with-social-media-apps-on-screen-Ida7lqixzY4)

Style guide (which style to use when, and how to keep the feed varied): [`references/gaya-visual.md`](references/gaya-visual.md).

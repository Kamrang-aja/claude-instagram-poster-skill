# Template visual

All are 1080×1350. Common fields for every post:
- `id`: the output folder name; use the date, e.g. `01-15-tebak-domain`
- `type`: the template name
- `bg`: `paper` | `primary` | `dark`; each template has a sensible default
- `label`: small top-right text

Text: `*word*` = accent, `\n` = line break. Optional fields can be left out.

A carousel replaces `type` and the fields with `"slides": [ {type…}, {type…} ]`. The first slide automatically gets the label "Geser →", and the footer shows `01/05`.

| type | Use it for | Fields |
|---|---|---|
| `ulang` | Opening a new month, a strong statement, a campaign | `word` (repeated, short), `repeat` (5), `mockup` {img, mobile, url} **or** `card` (text in a white card), `sticker` {top, big, bottom} |
| `kertas` | Hard sell, CTA, a provocative question | `kicker`, `title`, `accent` (big primary-colored line), `sub`, `pill` (`*x*` = glow), `cta` (below the paper) |
| `berita` | Trends and real news, facts | `banner` ("Breaking news"), `masthead` [left, right], `headline`, `image`, `sub`, `sources` (list, e.g. ["bisnis.com, 17 Jun 2026"]). For real news, **check every number in at least one credible source**, always fill in `sources`, and put the full links in the caption |
| `foto-berita` | News with a large photo (the main news style) | `image` (a relevant photo, at least 1600 px), `pos` (object-position, e.g. "center 30%"), `banner` ("Breaking news"/"Waspada"), `headline`, `sub`, `sources`, `credit` (photographer's name), `photo_height` (900), `banner_size` (64). Only use photos with a free license (Unsplash/Pexels) or the user's own; never photos from news articles. Ask before downloading |
| `vintage` | Customer story, the business's history, behind the scenes (vintage editorial) | `image`, `pos`, `tags` (list of small labels), `estd` ("Sejak\n2019"), `eyebrow`, `title` (short, 1 line), `sub` (`*x*` = accent), `quote` (side quote), `foot_left`, `foot_right`, `band_top` (560). Photo is rendered sepia |
| `agency` | Offering a service, introducing the team ("Kami bantu…") | `image` (person on the right side of the photo), `pos`, `pre` (small line), `title` (`*x*` = highlight), `outline` (outlined word), `post` (italic word), `list_label`, `items` (3–5), `cta`, `contact`. Photo: black and white + brand tint |
| `pop` | Campaign, energetic call to action, launch | `image` (rendered duotone), `pos`, `top` (outlined repeated words), `word` (big, `*x*` = highlight), `bottom` (big dark word), `vertical` (side text), `sub` |
| `split` | Call to order, main service, simple ad | `image` (full color), `pos`, `script` (small italic word), `title` (2 short lines), `sub`, `cta`, `info` (list: website, address) |
| `promo` | Discounts, vouchers, new product, anniversary | `image` (product, full color), `pos`, `shape` ("circle"/"card"), `kicker`, `title`, `badge` ("Diskon\n20%"), `sub`, `cta` |
| `quote` | An expert's or client's quote (real attribution only) | `lines` [[text, "w"/"b"/"t"]] (w = white block, b = primary block, t = small text), `author`, `sub`, `icon` ("sad") |
| `spotlight` | Portfolio, client, template, product | `title`, `subtitle`, `mockup` {img, mobile, url, pos}, `pills` (max 3) |
| `tebak` | Interactive: guess the word | `word` with `_` for blank letters (e.g. `D_M_IN`), `title` ("Ayo\ntebak!"), `hint_label`, `hint`, `cta` |
| `pilih` | Interactive: A vs B, myth/fact, A/B/C quiz | `kicker`, `title`, `statement` (optional), `options` [{key, label, text}], `cta`. Two options = side-by-side cards; 3+ = stacked list, all white so the answer is not given away |
| `daftar` | One-image checklist/tips (replaces a carousel) | `kicker`, `title`, `items` (3–6, short), `item_size` (40), `cta` |
| `harga` | Packages/prices | `kicker`, `title`, `sub`, `rows` [[name, description, price]], `highlight` (index of the featured row, default 1), `note`, `cta` |
| `poin` | Carousel content slide | `num` (big outline number), `kicker`, `title`, `body`, `cta` |
| `teks` | Carousel cover/closing slide, greetings, announcements | `kicker`, `title`, `size` (160), `sub`, `mockup` {img, url}, `cta` |
| `file` | An image that already exists (e.g. a special holiday design) | `file`: path relative to the feed |
| `keep` | A post already rendered/posted, so its folder is not touched | `keep: true` |

Visual tips:
- Headline 2–3 lines, ≤ 16 characters per line. The font shrinks automatically if a line is too long, but short lines look stronger.
- One accent per headline. Too many accents make the post look noisy.
- Mockup: a 1440×900 screenshot (desktop) and a 390×820 screenshot (mobile). For an image with a frame/background, crop it first with PIL.
- Profile grid: alternate `paper` → `primary` → `dark`. A carousel cover must be strong enough to stand alone in the grid.

When to use which style, and how to vary them: [`gaya-visual.md`](gaya-visual.md).

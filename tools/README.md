# Embed generators

Python scripts that produce the CMS-ready HTML embeds in the repo root. No dependencies.

    python3 tools/gen_pages.py   # Sermons + Photo Gallery + Forms (also re-runs the Youth page)
    python3 tools/gen_youth.py   # Youth Ministry page only

Outputs per page: `fbc-<page>-embed.html` (full instructions in comments) and
`fbc-<page>-embed-clean.html` (no comments). The Youth page also has an `-annotated` copy.

**Photo Gallery** follows `fbc-photo-gallery-embed-clean-v3.html`, the version verified in the CMS.
To change albums, edit the `FEATURED` and `ALBUMS` lists near the bottom of `gen_pages.py`
(title, date, photo count, Lightroom share id, adobe.ly link; newest first) and re-run.

**Featured album, First Look, clickable slideshows.** The featured album is just one of the albums (it carries
`data-featured` and `data-feat-cats`, so the filter script never hides it). In the Page Editor, open any album and
choose "Make this the featured album": the two swap places and the old featured one goes back into Browse Recent
Albums in date order. Each album also has a "First Look" tick (`data-firstlook`) that shows a gold "First Look · more
to come" label while only a few highlight photos are up. Every slideshow has a transparent link over it
(`data-fbc-embed-link`, kept in place by the `fbcEmbedLinks` script) because a click inside an embedded slideshow never
reaches the page. In `gen_pages.py`, `firstlook=True` on an album (or on `FEATURED`) turns the label on. The editor
upgrades an older saved gallery page when it loads (`upgradeGallery`).

**Equal card heights.** Every album card reserves the same space: two lines for the title and a fixed slot for the First
Look label, whether or not it is used. The site theme puts a 40px margin under every table and pads cells, so tables
inside an album block get `margin:0`, cells get `padding:0`, and the label is a `span`, not a table. The `fbcEqualize`
script (`data-eq`) is the backup, for example when a title runs to three lines.

**Columns.** The CMS stylesheet (`cms_front.css`) forces `.pagecontent table` to `width:100% !important` on windows
1165px and narrower, so each album card carries its own inline `!important` width: three across, two when the column
is under 900px, one under 600px.

**Gallery filters** are script-driven (verified with `cms-script-test.html`: this CMS keeps `<script>` and `data-`
attributes but strips `<style>` blocks and inline `onclick`). Each album in `ALBUMS` has `cats="worship events"`
(space-separated keys); chip keys live in the `chips([...])` call. A card shows when its `cats` contains the chip key.

## Page editor (`tools/dashboard.html`)

A single-file web tool for updating the pages without touching code. Open it in a browser (or use the published copy),
paste the current page HTML from the CMS, fill in the fields, press **Copy updated HTML**, and paste the result back
into the CMS block. Nothing is uploaded; everything runs in the browser tab.

What it does:
- Finds every editable value by the invisible `data-fbc-*` labels the generators add (see below) and shows them as a form.
- YouTube fields accept a link, an embed code or a bare video ID (a `t=234s` start time is kept).
  Lightroom fields accept the embed code, a share link or the 32-character share ID. Email addresses become `mailto:` links.
- Message / album lists: add a new card at the top, duplicate, move, remove, and pick which filters it appears under.
- Live preview (desktop / tablet / phone) that runs the page's own scripts, plus a list of what changed.
- "Find & replace" works on any HTML, even a copy made before the labels existed.

The page HTML must come from a version generated **after** the labels were added (re-run `python3 tools/gen_pages.py`
and paste the new files into the CMS once; after that, edit through the dashboard).

### Edit labels
Plain `data-` attributes, invisible on the page:

| Attribute | Meaning |
|---|---|
| `data-fbc="group.name"` | text of this element is an editable field (`data-fbc-upper`, `data-fbc-long` tune it) |
| `data-fbc-href="group.name"` | this link's address is a field |
| `data-fbc-video="name"` / `data-fbc-lr="name"` | YouTube / Lightroom iframe |
| `data-fbc-img="name"` | image address and alt text |
| `data-fbc-item="list"` | one repeating card (`data-fbc-fixed` = no add/remove) |
| `data-fbc-page="sermons"` | which page this is |

Helpers for adding labels in the generators: `F()`, `FH()`, `FV()`, `FL()`, `FI()`, `FITEM()`, `SPANS()` in `gen_youth.py`.
Field names get their friendly labels from the `LABELS` table at the top of the script in `dashboard.html`.

The Forms page is generated from the `FORMS` list at the bottom of `gen_pages.py` (all links are "#" placeholders until you set the real ones).

The table-based Forms page (`fbc-forms-tables-recolored.html`) carries edit labels too: section headings, cards (`data-fbc-item="fs1"`..) and the footer. In the Page Editor, "Add a new form" puts a card first in its section and the cards re-flow into rows of three (a new row appears when the last is full). Search finds new cards by their title and description.

The Pastor's Pen page (`fbc-pastors-pen-embed-clean.html`) is generated from the `PENS` list in `gen_pages.py`. Each entry is one week's real Pen HTML saved in `pens_html/` (for now the library is five copies of the November 1 "3 A.M. Bench" Pen so the library can be tried out). The library list on the right builds itself from the Pens: each card is named from the Pen's own header, which has three lines: "1st Sunday · Sunday, November 1, 2026", the sermon title, and the verses. `images/pen/` holds the 400px preview pictures from the roadmap file.

Adding weeks: open `tools/dashboard.html` (FBC Page Editor), load the Pen page, and under "Sundays, newest first" use **+ Add Pen files** to pick one or many Pen HTML files (or paste one). Each Pen is placed by the date in its header, newest first, and its library card is named automatically. A Pen with no readable header is still added, with its three card lines left to fill in (the date is guessed from the file name or title). Move / Duplicate / Remove work on every Sunday. Open any Sunday to edit the three lines of its library card (they override the header; the Pen itself is not changed).

## Historical Highlights page (`fbc-historical-highlights-embed-clean.html`)

The church history, word for word from the old page: opening statement, the beginning (church photo), the 1879 and 1905 sites,
one row per pastor, Dr. Savage's leadership, and a closing band. No title (the CMS adds it) and no script. The short headings and
the pastor names and years beside each row are the only added words; years appear only where the history states them. The text is
in `gen_pages.py` (the `hx_` section), and every piece is editable in the Page Editor.

## Church Covenant page (`fbc-church-covenant-embed-clean.html`)

The covenant word for word: what it is, the four commitments as two rows of two cards, the pledge in a burgundy band, and one row
per "we engage" paragraph. No title, pictures or script. The section and row headings are the only added words, and the text after
each commitment now starts with a capital. The text is in `gen_pages.py` (the `cv_` section) and is editable in the Page Editor.

## Times & Location page (`fbc-times-location-embed-clean.html`)

The weekly schedule (Sunday service in a burgundy band, three class cards), the address and office hours, then `[map]`. That last
line is the site's own shortcode for the map and "Get directions" form: keep it, and keep it after the page table so the map
stays full width. The text is in `gen_pages.py` (the `tl_` section) and is editable in the Page Editor.

## What to Expect page (`fbc-what-to-expect-embed-clean.html`)

Welcome, Sunday mornings under a sanctuary photo, the common questions as rows, Who We Are, How to Get Connected and a "Questions?"
band, with the old page's three photographs. The old `[background]` parallax shortcode is replaced by its photo shown as a picture.
The `[form id="1" ...]` line at the end is kept from the old page (it showed nothing on the live page when the page was rebuilt).
The text is in `gen_pages.py` (the `we_` section) and is editable in the Page Editor.

## Sermons + Pastor's Pen, combined (two versions)

Both show the list of Sundays on the left (on top on phones) and that Sunday's video and Pen.

- `fbc-sermons-pen-embed-clean.html`, "The Library": the pen-logo header and a scrolling reading box, styled after the Pastor's
  Pen page.
- `fbc-sermons-pen-v1-embed-clean.html`, "Pick a Sunday": a centred title, with the video and Pen at full length.

**Starting from the current Pastor's Pen page:** paste its code from the CMS into `dashboard.html`, then under "Which version are
you updating?" choose The Library or Pick a Sunday. The Sundays, Pens and video links found in the Pens move into that layout.
Fill in any missing links under "Video links and sermon start times" and choose "Save these links". The small box beside each
link is where the sermon starts (such as 51:40). Services already posted have their times filled in; for a new Sunday, type
the time, or paste a YouTube link that carries one. The same picker moves a page back
to the Pastor's Pen or across to the other version (video choices are remembered; "More messages" cards are not kept in the
Pastor's Pen layout). The editor's copies of the three empty layouts are written by `gen_pages.py`.

**Each Sunday:** open `dashboard.html`, load the page from your CMS, and under "Sundays" choose "+ Add a Sunday from a Pen file"
(or paste the Pen). Date, title, preacher line and video link are read from the Pen; open the new Sunday to correct them, change
the video, or show a "Watch on YouTube" button when a video will not play inside the page. Adding a Pen for a date already on the
page replaces that Sunday's Pen. Remove the oldest to keep a rolling 12 months. Then copy the updated HTML back into the CMS.

The starting weeks come from `pens_html/library/` (`weeks.json` plus one `Pen_DATE.html` each). Regenerating with
`gen_pages.py` uses only those, so Sundays added in the editor live in the CMS copy, not in the repo. A link ending in
`#week-2026-12-27` opens that week. The separate Sermons and Pastor's Pen pages are unchanged.

## Pastor's Highlights page (`fbc-pastors-highlights-embed-clean.html`)

Same two-sided header (page name left, logo right) and call-to-action footer as the Pastor's Pen, with five tabs in place of the
library: this week on the left, the oldest on the right. Each tab shows one week's highlights HTML, which sits in a block marked
`data-hl` (its HTML goes in the cell marked `data-hl-body`; the tab name is the block's `label` field). The tab row is built by a
script; without scripts the five weeks simply stack. The header logo is `HL_LOGO` in `gen_pages.py` (placeholder address until the
logo is uploaded). The page starts with five empty weeks (grey placeholder, "Week 1" to "Week 5").

In the Page Editor (`tools/dashboard.html`) load the page, then under "Weeks, newest on the left":
- **+ Add highlight files**: pick one HTML file per week. Each becomes a tab, named from the first date found in it ("Nov 8") and
  placed newest-first; it replaces an empty week so there are five. A file with no date is added at the left for you to name.
- Or open a week and paste its HTML ("Use this HTML for this week"), edit its **Tab name**, move it, clear it or remove it.
- If you end up with more than five weeks, the editor says so; remove the oldest.

## Church Calendar page (`fbc-calendar-embed-clean.html`)

Same header and footer as the Pastor's Pen and Highlights pages, with small trapezoid (folder-style) tabs, left-justified. The page
starts with **no tabs**: every calendar you add becomes its own tab, most recent month on the left. Each calendar sits in a block
marked `data-cal`, its HTML in the cell marked `data-cal-body`. A tab shows its name exactly as typed (new ones start as "Nov",
or "Jan 2027" for another year; rename them in the **Tab name** field). Which month a calendar is for is kept apart, in
`data-cal-key="2026-11"`, so renaming a tab never breaks the ordering or the "current month opens first" rule. The header logo is `CAL_LOGO` in `gen_pages.py` (placeholder address).

In the Page Editor load the page, then under "Months, January to December":
- **+ Add calendar files**: pick one HTML file per month. The month comes from the file name, title, picture names or text
  (`Church_Calendar_2026-11.html`, `november.html`, a file that is all about April), the year from the same places (else this
  year). Each becomes a tab such as "November 2026", placed most recent first. Adding a month again replaces it. A file with no
  month in it is skipped with a note.
- **Or paste one month's HTML**: pick the month and year, paste, add. Open any month to replace its HTML, edit its **Tab name**,
  clear it, or remove it.

Like the Highlights page, if a CMS removes the invisible marks the page still finds each tab name from the visible title line, and
the editor puts the marks back and updates an older tabs script when you load the page.

## Call-to-action spacing (Pen, Highlights and Calendar pages)

The Page Editor shows three number fields (pixels) for the call-to-action band: space above, space below, and space inside (top and
bottom). They appear in the "Call-to-action band" section of any of those three pages, even one generated before the fields
existed. Use these to tune the spacing on a page you keep editing in the dashboard. Changing `pad=` in `gen_pages.py` only affects
pages you re-generate and paste in fresh; HTML you load from the CMS into the dashboard keeps whatever spacing it already has.

Calendar page call to action. The CMS this site uses removes every inline `display:` and `white-space:` style and removes backslashes
from scripts, so the band is built from things it keeps: the text and the two buttons are two cells of one table row with
`valign="middle"` (centred with no script), and each button's padding is on its table cell, not on the link. A small script
(`CTA_JS`, marker `fbcCtaCenter`, inside the calendar's tabs script) only stacks the two cells, buttons under the text, when the
band is 600px wide or less (with less room inside the band while stacked); styles a script sets are kept by the CMS. The calendar tabs script contains no backslashes.
The Page Editor has three more spacing fields for it: top and bottom inside the band, left and right inside the band, and the space to the left of the buttons.
When the editor loads a calendar page whose footer is an older layout (buttons in a floated column, or a separate centring script), it swaps in the current footer row (`CAL_FOOT`, kept in step by `gen_pages.py`) and copies across the page's own eyebrow, heading, text, button labels and addresses. Paste the updated HTML back into the CMS afterwards.
Loading a calendar page into the Page Editor replaces its tabs script with the current one. Pen and Highlights are unchanged.

## Sermons: video start time and cover photo
Every video in the Page Editor has two optional fields: a start time (written as `?start=SECONDS` in the embed address) and a cover photo (the address of an image, saved as `data-poster` on the iframe). With a cover photo, the page's script (`VC_JS`, marker `fbcVideoCover`, kept in step with the editor by `gen_pages.py`) shows the photo with a gold play button and loads the video, with autoplay, when it is clicked. Without the script, or without a cover photo, the normal YouTube player shows. The editor adds or refreshes that script when it loads a sermons page. The script contains no angle brackets, ampersands or backslashes.

## No empty lines inside scripts

WordPress starts a new paragraph at every empty line, including inside a `<script>`, and the script then stops working
(the calendar lost its tabs this way). `gen_pages.py` and the Page Editor both remove empty lines from scripts. If you
edit a script by hand in the CMS, do not leave an empty line in it.

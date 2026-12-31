import re, io, os, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from gen_youth import *          # reuse helpers (palette, T/TR/TD, btn, card, rounded, section ...)
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
def sec(content, **kw): return section(TR(TD(content)), **kw)
def c(s): return f"<!-- {s} -->\n"

# ---------- embed placeholders ----------
def embed(kind, height, label, note, radius=16):
    r = f"border-radius:{radius}px;"
    if kind == "yt":
        bg, fg, sub = DEEP, WHITE, CREAM
        play = T(TR(f'<td align="center" valign="middle" width="72" height="72" bgcolor="{GOLD}" style="width:72px;height:72px;background-color:{GOLD};border-radius:50%;font-size:28px;line-height:72px;color:{DARK};text-align:center;padding-left:4px;">&#9654;</td>'),
                 width="72", style="border-radius:50%;", extra=' align="center"')
        body = play + sp(14) + txt(f"[YOUTUBE EMBED: {label}]", 16, fg, "600", extra="text-align:center;") + txt(note, 13, sub, extra="text-align:center;padding-top:4px;")
    else:
        bg, fg, sub = LGRAY, MAROON, TGRAY
        body = txt("&#9638;", 40, GOLD, extra="text-align:center;line-height:1;") + sp(10) + txt(f"[ADOBE LIGHTROOM EMBED: {label}]", 16, fg, "600", extra="text-align:center;") + txt(note, 13, sub, extra="text-align:center;padding-top:4px;")
    td = f'<td align="center" valign="middle" height="{height}" bgcolor="{bg}" style="height:{height}px;background-color:{bg};border:2px dashed {GOLD};{r}padding:16px;">{body}</td>'
    return T(TR(td), width="100%", bg=bg, style=f"background-color:{bg};{r}")

def photo(label, height, radius=12):
    r = f"border-radius:{radius}px;"
    td = f'<td align="center" valign="middle" height="{height}" bgcolor="{LGRAY}" style="height:{height}px;background-color:{LGRAY};border:2px dashed {GOLD};{r}font-family:{B};font-size:15px;color:{TGRAY};text-align:center;">[CMS MEDIA: {label}]</td>'
    return T(TR(td), width="100%", style=r)

def chips(items, active=0, ident=None, wrap=False, scroll=False, target="#albums"):
    """Filter chips. Items are 'Label' (plain link to #) or ('Label', 'key') for script-driven filtering:
    the anchor gets data-filter="key" and href="#albums" (so it still jumps to the grid if scripts are blocked)."""
    cells = []
    for i, t in enumerate(items):
        key = None
        if isinstance(t, tuple):
            t, key = t
        on = i == active
        bg, col, bd = (MAROON, WHITE, MAROON) if on else (CREAM, MAROON, GOLD)
        attrs = f' data-filter="{key}"' if key else ""
        href = target if key else "#"
        if scroll:   # compact, fluid sizing; the first value in each pair is the fallback if clamp() is not supported
            a = (f'<a href="{href}"{attrs} style="text-decoration:none;display:block;white-space:nowrap;padding:10px 16px;padding:10px clamp(12px,2.8vw,22px);'
                 f'font-family:{B};font-size:15px;font-size:clamp(14px,3.6vw,16px);font-weight:bold;color:{col};">{t}</a>')
        else:
            a = (f'<a href="{href}"{attrs} style="text-decoration:none;display:block;white-space:nowrap;padding:10px 22px;'
                 f'font-family:{B};font-size:16px;font-weight:bold;color:{col};">{t}</a>')
        cell = f'<td bgcolor="{bg}" style="background-color:{bg};border:1px solid {bd};border-radius:999px;">{a}</td>'
        if wrap:   # each chip floats, so the row wraps onto more lines on narrow screens
            cells.append(float_item(T(TR(cell), width="auto"), "0 12px 12px 0"))
        else:
            cells.append(cell)
            cells.append(gap_col(8 if scroll else 12))
    if scroll:   # one unbroken row; swipes sideways on phones instead of wrapping
        idattr = f' id="{ident}"' if ident else ""
        return (f'<div{idattr} style="overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%;padding-bottom:12px;">'
                + T(TR(*cells[:-1]), width="auto", style="white-space:nowrap;") + "</div>")
    if wrap:
        return f'<div{(" id=" + chr(34) + ident + chr(34)) if ident else ""}>' + "".join(cells) + CLEAR + "</div>"
    return T(TR(*cells[:-1]), width="auto", extra=f' id="{ident}"' if ident else "")

def grid3(cards, gap=24):
    rows = []
    for i in range(0, len(cards), 3):
        rows.append(TR(cards[i], gap_col(gap), cards[i+1], gap_col(gap), cards[i+2]))
    return T(gap_row(gap, 5).join(rows))

def title_block(inner_html):
    """Reserve room for a two-line card title (22px x 1.2 line-height x 2 = 53px) so every card in a row is the same height.
    A table cell with a height attribute is used because it survives CMS sanitizers."""
    return T(TR(TD(inner_html, valign="top", height="54", style="height:54px;")), width="100%")

def flow_card(inner, pad=20, height=400, gap=24, cats=None, eq=False, item="", min_w=300):
    """Self-wrapping card using the legacy HTML attribute align="left" (survives CMS sanitizers that strip
    display / float / margin CSS). Three per row: width 33%; fixed height keeps the rows from snagging.
    gap = vertical space under each card row."""
    dc = (f' data-cats="{cats}"' if cats else "") + (' data-eq="1"' if eq else "") + item
    return (f'<table role="presentation" align="left" width="33%" cellpadding="0" cellspacing="0" border="0"{dc} style="width:33.333%;min-width:{min_w}px;max-width:100%;border-collapse:separate;">'
            f'<tr><td valign="top" height="{height + gap}" style="height:{height + gap}px;padding:0 12px {gap}px 12px;">'
            + rounded(inner, CREAM, 16, pad, f"border:1px solid {GOLD};") + "</td></tr></table>")
def flow(cards, what):
    """Cards wrap into rows on their own: newest goes first, so adding one never means moving the others."""
    body = "".join(f"<!-- {what.upper()} CARD START: copy from here -->\n{cd}\n<!-- {what.upper()} CARD END -->\n" for cd in cards)
    return (f"<!-- NEWEST {what.upper()} FIRST: paste the new card on the line below this one -->\n"
            f"{body}"
            f"<!-- To keep the list short, delete the last card above (the oldest) -->\n"
            '<div style="font-size:0;line-height:0;"><br clear="all" style="clear:both;"></div>\n')

def fl_col(inner, width, min_w, pad="0", td_id=None, tbl_id=None, align="left"):
    """Left-floating table (HTML align attribute). Two of them sit side by side when there is room; the second drops
    underneath when the container is narrower than their min-widths. No media queries (this CMS strips style blocks)."""
    ti = f' id="{td_id}"' if td_id else ""
    bi = f' id="{tbl_id}"' if tbl_id else ""
    return (f'<table role="presentation" align="{align}" width="{width}" cellpadding="0" cellspacing="0" border="0"{bi} '
            f'style="width:{width};min-width:{min_w}px;max-width:100%;border-collapse:separate;"><tr><td valign="top"{ti} style="padding:{pad};">{inner}</td></tr></table>')
def fluid_btn(label, href, bg, color, new_tab=False, fbl=None, fbh=None):
    """Pill button whose text and padding shrink on narrow screens (first value of each pair = fallback if clamp() is unsupported)."""
    tgt = (' target="_blank" rel="noopener noreferrer"' if new_tab else "") + (F(fbl) if fbl else "") + (FH(fbh) if fbh else "")
    a = (f'<a href="{href}"{tgt} style="text-decoration:none;display:block;white-space:nowrap;padding:10px 16px;padding:10px clamp(16px,1vw + 8px,32px);'
         f'font-family:{B};font-size:15px;font-size:clamp(15px,0.9vw + 6px,18px);font-weight:bold;color:{color};text-align:center;">{label}</a>')
    return T(TR(f'<td align="center" bgcolor="{bg}" style="background-color:{bg};border-radius:999px;">{a}</td>'), width="auto", style="border-radius:999px;")
def button_row(left_btn, right_btn):
    """Two buttons that always stay on one line (a single table row, not floats)."""
    return T(TR(TD(left_btn, valign="top"), gap_col(12), TD(right_btn, valign="top")), width="auto", style="max-width:100%;")
def float_item(inner, pad="0 16px 12px 0"):
    """Shrink-to-fit floating wrapper so buttons wrap onto a new line instead of overflowing."""
    return f'<table role="presentation" align="left" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr><td style="padding:{pad};">{inner}</td></tr></table>'
CLEAR = '<div style="font-size:0;line-height:0;"><br clear="all" style="clear:both;"></div>'
HERO_JS = """<script>
(function () {
  // Header layout: text on the left, logo on the right, with the text centered beside the logo (floats cannot do this alone).
  // When the screen is too narrow for them to sit side by side (phones), the logo is moved ABOVE the text and stretched
  // to the full width. Both are plain left floats; no right float and no media queries.
  var l = document.getElementById('fbcHeroLogo');
  var t = document.getElementById('fbcHeroText');
  if (!l) { return; }
  if (!t) { return; }
  var tt = t;
  while (tt) {
    if (tt.tagName === 'TABLE') { break; }
    tt = tt.parentNode;
  }
  if (!tt) { return; }
  var c = l.getElementsByTagName('td')[0];
  var w0 = l.style.width;
  var p0 = c.style.padding;
  function center() {
    var par = tt.parentNode;
    par.insertBefore(tt, l);
    l.style.width = w0;
    c.style.padding = p0;
    t.style.paddingTop = '0px';
    var tr = tt.getBoundingClientRect();
    var lr = l.getBoundingClientRect();
    var gap = lr.top - (tr.top + tr.height - 5);
    if (Math.max(gap, 0) === gap) {
      par.insertBefore(l, tt);
      l.style.width = '100%';
      c.style.padding = '0px';
      return;
    }
    t.style.paddingTop = Math.max(0, Math.round((lr.height - tr.height) / 2)) + 'px';
  }
  center();
  window.addEventListener('load', center);
  window.addEventListener('resize', center);
})();
</script>"""

EQ_JS = """<script>
(function () {
  // fbcEqualize: makes every card exactly as tall as the tallest one, so the float grid never snags (a taller card would
  // otherwise push the next row out of line). It runs again after the web fonts and pictures have loaded, because the text
  // wraps differently once the fonts arrive. The fixed heights in the HTML are the fallback when a script cannot run.
  // Written without angle brackets, ampersands or backslashes so CMS editors cannot damage it.
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function equalize() {
    var cards = document.querySelectorAll('table[data-eq]');
    var best = 0;
    each(cards, function (card) {
      var td = card.getElementsByTagName('td')[0];
      td.style.height = 'auto';
    });
    each(cards, function (card) {
      var td = card.getElementsByTagName('td')[0];
      var inner = td.getElementsByTagName('table')[0];
      best = Math.max(best, Math.ceil(inner.getBoundingClientRect().height));
    });
    each(cards, function (card) {
      var td = card.getElementsByTagName('td')[0];
      var gap = parseFloat(window.getComputedStyle(td).paddingBottom) || 0;
      td.style.height = (best + gap) + 'px';
    });
  }
  equalize();
  document.addEventListener('DOMContentLoaded', equalize);
  window.addEventListener('load', equalize);
  window.addEventListener('resize', equalize);
  if (document.fonts) {
    if (document.fonts.ready) { document.fonts.ready.then(equalize); }
    if (document.fonts.addEventListener) { document.fonts.addEventListener('loadingdone', equalize); }
  }
  setTimeout(equalize, 300);
  setTimeout(equalize, 1000);
  setTimeout(equalize, 2500);
})();
</script>"""

MAIL_JS = """<script>
(function () {
  // Email links: instead of opening a mail app, a click copies the address and shows it in place of the link text.
  // Without this script the links still work as normal mailto links. Written without angle brackets or ampersands.
  function copy(text, done) {
    var ok = false;
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '0px';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      ok = document.execCommand('copy');
      document.body.removeChild(ta);
    } catch (e) { ok = false; }
    if (ok) { done(true); return; }
    try {
      if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
        return;
      }
    } catch (e2) { }
    done(false);
  }
  document.addEventListener('click', function (ev) {
    var a = ev.target;
    while (a) {
      if (a.tagName === 'A') { break; }
      a = a.parentNode;
    }
    if (!a) { return; }
    var href = a.getAttribute('href') || '';
    if (href.toLowerCase().indexOf('mailto:') !== 0) { return; }
    ev.preventDefault();
    ev.stopPropagation();
    var addr = href.slice(7).split('?')[0];
    if (a.getAttribute('data-orig') === null) { a.setAttribute('data-orig', a.innerHTML); }
    var orig = a.getAttribute('data-orig');
    copy(addr, function (ok) {
      a.style.whiteSpace = 'normal';
      if (Math.min(window.innerWidth, 559) === window.innerWidth) { a.style.maxWidth = '150px'; a.style.wordBreak = 'break-all'; a.style.fontSize = '13px'; }
      a.textContent = (ok ? 'Copied: ' : 'Email us at ') + addr;
      clearTimeout(a.fbcTimer);
      a.fbcTimer = setTimeout(function () { a.innerHTML = orig; a.style.whiteSpace = ''; a.style.maxWidth = ''; a.style.wordBreak = ''; a.style.fontSize = ''; }, 8000);
    });
  }, true);
})();
</script>"""

_FILTER_TEMPLATE = """<script>
(function () {
  // Written without angle brackets or ampersands so CMS editors cannot HTML-escape them and break the script.
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function paint(a, on) {
    var cell = a.parentNode;
    cell.style.backgroundColor = on ? '#6B1735' : '#F7F3EC';
    cell.style.borderColor = on ? '#6B1735' : '#C9A55C';
    a.style.color = on ? '#ffffff' : '#6B1735';
  }
  function apply(key) {
    var shown = 0;
    each(document.querySelectorAll('table[data-cats]'), function (card) {
      var cats = ' ' + (card.getAttribute('data-cats') || '') + ' ';
      var show = (key === 'all') || (cats.indexOf(' ' + key + ' ') !== -1);
      card.style.display = show ? '' : 'none';
      if (show) { shown += 1; }
    });
    each(document.querySelectorAll('a[data-filter]'), function (a) {
      paint(a, a.getAttribute('data-filter') === key);
    });
    // The message is an empty element in the page and is only filled in (and styled) here when nothing matches.
    var empty = document.getElementById('@EMPTY@');
    if (empty) {
      empty.textContent = shown ? '' : '@MESSAGE@';
      empty.style.cssText = shown ? '' : 'padding:24px 12px 36px 12px;font-family:Arial,Helvetica,sans-serif;font-size:18px;color:#666666;';
    }
  }
  // One click listener on the whole page, so it works wherever the CMS places this script. It runs in the capture
  // phase and stops the event, so a theme script that handles links starting with # cannot jump the page to the top.
  document.addEventListener('click', function (e) {
    var chip = e.target.closest ? e.target.closest('a[data-filter]') : null;
    if (!chip) { return; }
    e.preventDefault();
    e.stopPropagation();
    apply(chip.getAttribute('data-filter'));
    var target = document.getElementById('@TARGET@');
    if (target) { if (target.scrollIntoView) { target.scrollIntoView({ behavior: 'smooth', block: 'start' }); } }
  }, true);
})();
</script>"""
def filter_js(empty_id, target_id, message):
    """Chip filter script. Cards carry data-cats, chips carry data-filter; the empty-state message is created by the script
    (this CMS strips display:none, so it is not hidden in the markup)."""
    return _FILTER_TEMPLATE.replace("@EMPTY@", empty_id).replace("@TARGET@", target_id).replace("@MESSAGE@", message)
FILTER_JS = filter_js("fbcNoAlbums", "albums", "No albums in this category yet.")
SERMON_FILTER_JS = filter_js("fbcNoSermons", "fbcSermonFilters", "No messages in this category yet.")

def head_row(title, right_html="", pad_top=0):
    hd = (h("h2", title, 36, MAROON) if not pad_top else
          f'<h2 style="margin:0;padding:{pad_top}px 0 4px 0;font-family:{H};font-size:36px;font-weight:normal;line-height:1.15;color:{MAROON};">{title}</h2>')
    # right cell: explicit width + three redundant right-alignments (attribute, cell style, inner block) so it holds in any CMS
    right = f'<div style="margin:0;padding:0;text-align:right;">{right_html}</div>' if right_html else ""
    return T(TR(TD(hd, valign="middle", width="55%", style="width:55%;"),
                TD(right, valign="middle", align="right", width="45%", style="width:45%;text-align:right;padding-left:12px;")))

def page(rows, header_comment, font_link=False, key=""):
    doc = header_comment + (FONT if font_link else "") + T(rows, width="100%", bg=WHITE, style=f"background-color:{WHITE};font-family:{B};color:{DARK};table-layout:fixed;", extra=f' data-fbc-page="{key}"')
    return doc
FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600&amp;family=Source+Sans+3:wght@400;600;700&amp;display=swap">\n'

def nopad(doc):
    """A site theme often gives every table cell its own padding (for example 6px top and bottom). A cell with no padding of its own then
    grows by that much, so a card whose title wraps to two lines came out taller than its neighbours and knocked the next row out of line.
    Every cell without padding of its own gets padding:0, so the page no longer depends on the theme."""
    def fix(m):
        tag = m.group(0)
        s = re.search(r'style="([^"]*)"', tag)
        if s:
            if "padding" in s.group(1): return tag
            css = s.group(1)
            if css and not css.rstrip().endswith(";"): css += ";"
            return tag.replace(s.group(0), f'style="{css}padding:0;"', 1)
        return tag[:-1] + ' style="padding:0;">'
    return re.sub(r"<td\b[^>]*>", fix, doc)

def write(name, doc):
    if name in ("sermons", "forms", "mission-vision", "photo-gallery", "historical-highlights", "church-covenant", "times-location", "what-to-expect"): doc = nopad(doc)
    # WordPress puts a paragraph break at every empty line, even inside a script, so no script may contain one
    doc = re.sub(r"<script>\n.*?</script>", lambda m: re.sub(r"\n[ \t]*(?=\n)", "", m.group(0)), doc, flags=re.S)
    open(R + f"fbc-{name}-embed.html", "w").write(doc + "\n")
    clean = re.sub(r'<!--.*?-->\s*', '', doc, flags=re.S).strip() + "\n"
    open(R + f"fbc-{name}-embed-clean.html", "w").write(clean)
    print(name, len(re.findall(r'<!--.*?-->', doc, flags=re.S)), doc.count("<table"), doc.count("</table>"))

PALETTE = """  FBC COLOR CODES USED
    #6B1735 Maroon (headings, primary buttons)   #4B1026 Deep Maroon (CTA band, video boxes)
    #C9A55C Gold (accents, secondary buttons)    #F7F3EC Cream (cards)
    #F2F2F2 Light Gray (featured sections)       #666666 Text Gray   #ffffff White   #171717 Dark Gray (body text)"""

# =====================================================================
# SERMONS
# =====================================================================
import os as _os
SERMONS_LOGO = "https://fbcmanassas.org/wp-content/uploads/SermonsLogo-Background-Removed.png"
YT_STREAMS = "https://www.youtube.com/@fbcmanassas5180/streams"   # live and past streams
PLAN_A_VISIT = "https://fbcmanassas.org/about/times/"
sermons_cover = (f'<img src="{SERMONS_LOGO}"{FI("hero.logo")} alt="First Baptist Church of Manassas Sermons, Media and Archives" width="700" height="700" '
                 f'style="display:block;margin:0 auto;width:100%;max-width:700px;height:auto;aspect-ratio:1/1;object-fit:cover;object-position:center;transform:scale(1.1);transform-origin:center;border:0;">')
hero_s_text = (eyebrow("Watch & Listen", MAROON, 15, "0.16em") + sp(12) + h("h1", "Sermons", 64, MAROON, lh="1.04") + sp(12)
               + txt("Watch live on Sundays at 9:00 AM, or catch up on any message from our pulpit, anytime and on any device.", 21, TGRAY, extra="line-height:1.5;", fb=F("hero.intro", long=True)) + sp(20)
               + fluid_btn("Watch Live", YT_STREAMS, MAROON, WHITE, new_tab=True, fbl="hero.watch", fbh="hero.watch_url"))
hero = section(TR(TD(
    fl_col(hero_s_text, "42%", 320, "0", td_id="fbcHeroText")
    + c("IMAGE: Sermons logo - replace the src with the CMS media URL")
    + fl_col(f'<div style="text-align:center;overflow:hidden;">{sermons_cover}</div>', "58%", 260, "0 0 0 24px", tbl_id="fbcHeroLogo")
    + CLEAR + c("Script: centers the header text beside the logo on wide screens (optional; harmless if blocked)") + HERO_JS)), pad="0")

# Latest sermon. Edit this block each week. Anything still in [brackets] is a placeholder for you to fill in.
LATEST = dict(video_id="sjCGtIPS8AU", video_title="154th Church Anniversary, October 11, 2026",
              title="154th Church Anniversary", pastor="[Pastor name]", date="October 11, 2026",
              scripture="[Book 0:00-00]")
feat_embed = (f'<iframe width="979" height="551" src="https://www.youtube.com/embed/{LATEST["video_id"]}" title="{LATEST["video_title"]}"{FV("latest.video")} frameborder="0" '
              'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
              'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen '
              'style="display:block;width:100%;height:auto;aspect-ratio:16/9;border:0;border-radius:16px;"></iframe>')
def link_row(t, attrs=""): return link(t, "#", f"font-family:{B};font-size:17px;font-weight:600;color:{MAROON};", attrs)
feat_side = (eyebrow("Latest message") + sp(10) + h("h2", LATEST["title"], 32, MAROON, "600", "1.15", fb=F("latest.title")) + sp(8)
    + txt(SPANS([("latest.pastor", LATEST["pastor"]), ("latest.date", LATEST["date"])]), 17, TGRAY) + sp(12)
    + T(TR(TD(txt("SCRIPTURE", 12, MAROON, "bold", extra="letter-spacing:0.14em;"), width="110", valign="top"), TD(txt(LATEST["scripture"], 17, DARK, "600", fb=F("latest.scripture")), valign="top")))
    + sp(8)
    + link_row("Sermon Recap &rarr;", F("latest.notes") + FH("latest.notes_url")))
featured = section(TR(TD(
    c("YouTube embed: latest sermon. To change it, replace the video id in the iframe src and the title") + fl_col(feat_embed, "62%", 340, "0 12px 4px 0")
    + fl_col(rounded(feat_side, CREAM, 16, 24, f"border:1px solid {GOLD};"), "38%", 300, "0 0 4px 12px")
    + CLEAR)), pad="0")

def yt_placeholder(radius=12):
    """Stand-in for a YouTube player: always 16:9 like the real iframe, so placeholder and real cards are the same size at any width."""
    play = (f'<div style="width:56px;height:56px;margin:0 auto 10px auto;border-radius:50%;background-color:{GOLD};color:{DARK};'
            f'font-size:22px;line-height:56px;text-align:center;">&#9654;</div>')
    label = (f'<div style="font-family:{B};font-size:14px;font-weight:600;color:{WHITE};line-height:1.3;">[YOUTUBE EMBED]</div>'
             f'<div style="font-family:{B};font-size:12px;color:{CREAM};line-height:1.4;padding-top:2px;">paste the iframe here</div>')
    return (f'<div style="position:relative;width:100%;aspect-ratio:16/9;box-sizing:border-box;background-color:{DEEP};border:2px dashed {GOLD};border-radius:{radius}px;">'
            f'<div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:90%;text-align:center;">{play}{label}</div></div>')
def yt_card_embed(video_id, title_attr, w=971, h_=546, start=None):
    """Real YouTube player for a video card: fluid, always 16:9 (attributes are the fallback if the style is stripped)."""
    qs = f"?start={start}" if start else ""
    return (f'<iframe width="{w}" height="{h_}" src="https://www.youtube.com/embed/{video_id}{qs}" title="{title_attr}"{FV("video")} frameborder="0" '
            'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
            'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen '
            'style="display:block;width:100%;height:auto;aspect-ratio:16/9;border:0;border-radius:12px;"></iframe>')
def vid(series, title, pastor, date, player=None, cats=None):
    inner = ((player or yt_placeholder()) + sp(12) + eyebrow(series, MAROON, 13, fb=F("tag", upper=True)) + sp(6)
             + title_block(link(txt(title, 22, MAROON, "600", H, "line-height:1.2;height:54px;overflow:hidden;", fb=F("title")), "#", "")) + sp(4)
             + txt(SPANS([("pastor", pastor), ("date", date)]), 15, TGRAY, extra="line-height:1.4;height:42px;overflow:hidden;"))
    # The title box (two lines) and the preacher/date box (two lines) have a fixed height, so every card has exactly the same content height
    # whatever the text, the theme or the fonts do. The cards then line up in rows without relying on a script.
    # min_w 260: three cards stay side by side down to a 780px-wide column (300 needed 900px, so a page column a little under that, or a
    # scrollbar appearing as the page grows, dropped the grid to two across)
    return flow_card(inner, pad=16, height=346, gap=8, cats=cats, eq=True, item=FITEM("sermons"), min_w=260)
# Recent messages, newest first. Each tuple: (category tag, card title, pastor, date, YouTube id, iframe title).
# Titles and dates come from each video's own YouTube title; pastor is a placeholder until you fill it in.
SERMONS = [
    ("Special Service", "Women's Day",       "October 4, 2026",   "kWJuPjSuThk", "Women&#39;s Day, October 4, 2026"),
    ("Sunday Worship",  "4th Sunday",        "September 27, 2026", "tU35vDOLQPg", "4th Sunday, September 27, 2026"),
    ("Sunday Worship",  "3rd Sunday",        "September 20, 2026", "o8ufjlde2J0", "3rd Sunday, September 20, 2026"),
    ("Sunday Worship",  "2nd Sunday",        "September 13, 2026", "FyupYxk9vFs", "2nd Sunday, September 13, 2026"),
    ("Sunday Worship",  "1st Sunday",        "September 6, 2026",  "J1bDxhWXn7w", "1st Sunday, September 6, 2026"),
    ("Sunday Worship",  "5th Sunday",        "August 30, 2026",    "FeZDPJYwOHw", "5th Sunday, August 30, 2026"),
    ("Sunday Worship",  "4th Sunday",        "August 23, 2026",    "ciLDidOW6IY", "4th Sunday, August 23, 2026"),
    ("Special Service", "57th Annual Ushers Day Celebration", "August 16, 2026", "bzloOxNOQmU", "57th Annual Ushers Day Celebration - Sunday, August 16, 2026"),
    ("Sunday Worship",  "3rd Sunday",        "August 16, 2026",    "vA_zMAKdSHQ", "3rd Sunday, August 16, 2026"),
]
# Category keys match the chips: sunday = Sunday Worship, special = Special Services. A card can list several, e.g. "sunday special".
def sermon_cats(tag): return "special" if "special" in tag.lower() else "sunday"
vids = [vid(tag, title, "[Pastor name]", date, player=yt_card_embed(vid_id, title_attr), cats=sermon_cats(tag)) for tag, title, date, vid_id, title_attr in SERMONS]

recent = sec(
    c("Filter chips: each has data-filter=KEY; a card shows when its data-cats contains KEY (script at the end of this section); one row, swipes sideways on narrow screens")
    + chips([("All", "all"), ("Sunday Worship", "sunday"), ("Special Services", "special")], ident="fbcSermonFilters", scroll=True, target="#fbcSermonFilters")
    + head_row("Recent messages", link("View all on YouTube &rarr;", YT_STREAMS, f"font-family:{B};font-size:17px;font-weight:bold;color:{MAROON};", ' target="_blank" rel="noopener noreferrer"' + FH("recent.view_all_url")), pad_top=2) + sp(8)
    + c("Video grid: one YouTube embed per card, newest first; cards re-flow automatically") + flow(vids, "sermon")
    + '<div id="fbcNoSermons"></div>'
    + c("Script: equalizes the video card heights (optional; the fixed heights are the fallback)") + EQ_JS
    + c("Filter script: needs a CMS that keeps <script> tags (no style block or inline handlers needed)") + SERMON_FILTER_JS, pad="0")

cta_s_text = (h("h2", "Join us this Sunday", 40, WHITE, fb=F("cta.heading")) + sp(8)
              + txt("Worship starts at 9:00 AM at 9258 Center Street, Manassas. We would love to worship with you in person.", 19, CREAM, extra="line-height:1.5;", fb=F("cta.text", long=True)))
cta_s_inner = (fl_col(cta_s_text, "66%", 240, "0 24px 0 0") + fl_col(btn("Plan a Visit", PLAN_A_VISIT, GOLD, DARK, 18, "14px 32px", fbl="cta.button", fbh="cta.button_url"), "34%", 220, "14px 0 0 0") + CLEAR)
cta = section(TR(TD(c("Call to action: text and button sit side by side on wide screens and stack on phones")
                    + rounded(cta_s_inner, DEEP, 20, "22px 24px"))), pad="0")

hdr = f"""<!-- =====================================================================
  FBC SERMONS PAGE - CMS EMBED MOCKUP
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags). Fonts are Fraunces + Source Sans 3 (falls back to
  Georgia/Arial). If your theme does not already load them, add this to the site <head>:
  https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600&family=Source+Sans+3:wght@400;600;700&display=swap
  Site header, breadcrumb and footer come from your CMS template (not included).

  LOGO: loaded from the CMS (SERMONS_LOGO in tools/gen_pages.py). The src is the full-size PNG; it scales down to fit.
  LINKS: "Watch Live" and "View all on YouTube" open the YouTube streams page in a new tab (YT_STREAMS in
  tools/gen_pages.py). "Plan a Visit" goes to PLAN_A_VISIT.

  YOUTUBE EMBEDS: on the video choose Share > Embed and copy the iframe. Replace each
  "[YOUTUBE EMBED]" box (the whole <table> inside its cell) with:
    <iframe width="100%" height="420" src="https://www.youtube.com/embed/VIDEO_ID"
      title="Sermon title" frameborder="0" allow="accelerometer; autoplay; clipboard-write;
      encrypted-media; gyroscope; picture-in-picture" allowfullscreen
      style="display:block;width:100%;height:auto;aspect-ratio:16/9;border:0;border-radius:16px;"></iframe>
  The aspect-ratio style keeps the player 16:9 at any width (phone or desktop). If your CMS strips it,
  the height attribute (420 for the featured player, 200 for the small cards) is used instead.
  ADDING A NEW SERMON: copy one whole card (from "SERMON CARD START" to "SERMON CARD END"),
  paste it right under the "NEWEST SERMON FIRST" comment, then change its title, date and video.
  The other cards re-flow on their own. Delete the last card now and then to keep the list short.
  To embed a whole playlist use https://www.youtube.com/embed/videoseries?list=PLAYLIST_ID

{PALETTE}
====================================================================== -->
"""
# A video can have a cover photo (data-poster on its iframe, set in the Page Editor): the photo is shown with a play button and the video
# loads and starts when it is clicked. Without the script, or without a cover photo, the normal YouTube player shows.
# Written without angle brackets, ampersands or backslashes so a CMS cannot damage it.
VC_JS = r"""<script>
(function () {
  // fbcVideoCover: shows the cover photo of any video that has one (data-poster) and plays the video when the photo is clicked.
  var AMP = String.fromCharCode(38);
  var idRe = new RegExp('embed/([A-Za-z0-9_-]+)');
  var stRe = new RegExp('[?]start=([0-9]+)');
  function cover(ifr) {
    var poster = ifr.getAttribute('data-poster') || '';
    var src = ifr.getAttribute('src') || '';
    if (poster === '') { return; }
    if (src === '') { return; }
    if (ifr.getAttribute('data-cover-done') === '1') { return; }
    var m = idRe.exec(src);
    if (!m) { return; }
    var s = stRe.exec(src);
    var start = s ? s[1] : '0';
    var play = 'https://www.youtube.com/embed/' + m[1] + '?' + (start === '0' ? '' : 'start=' + start + AMP) + 'autoplay=1';
    var watch = 'https://www.youtube.com/watch?v=' + m[1] + (start === '0' ? '' : AMP + 't=' + start + 's');
    if (!ifr.parentNode) { return; }
    ifr.setAttribute('data-cover-done', '1');
    var box = document.createElement('a');
    box.setAttribute('href', watch);
    box.setAttribute('aria-label', 'Play video');
    box.style.cssText = 'display:block;position:relative;width:100%;aspect-ratio:16/9;box-sizing:border-box;overflow:hidden;background-color:#171717;background-size:cover;background-position:center;cursor:pointer;text-decoration:none;';
    box.style.borderRadius = ifr.style.borderRadius || '16px';
    box.style.backgroundImage = 'url(' + String.fromCharCode(34) + poster.split(String.fromCharCode(34)).join('%22') + String.fromCharCode(34) + ')';
    var btn = document.createElement('span');
    btn.style.cssText = 'display:block;position:absolute;top:50%;left:50%;width:84px;height:84px;margin:-42px 0 0 -42px;padding-left:6px;box-sizing:border-box;border-radius:50%;background-color:#C9A55C;color:#171717;font-size:34px;line-height:84px;text-align:center;box-shadow:0 4px 18px rgba(0,0,0,0.35);';
    btn.textContent = String.fromCharCode(9654);
    box.appendChild(btn);
    box.addEventListener('click', function (ev) {
      ev.preventDefault();
      ifr.setAttribute('src', play);
      if (box.parentNode) { box.parentNode.replaceChild(ifr, box); }
    });
    ifr.removeAttribute('src');
    ifr.parentNode.replaceChild(box, ifr);
  }
  function run() {
    var list = document.querySelectorAll('iframe[data-poster]');
    for (var i = 0; i !== list.length; i++) { cover(list[i]); }
  }
  run();
  document.addEventListener('DOMContentLoaded', run);
  window.addEventListener('load', run);
  setTimeout(run, 500);
})();
</script>"""
sermons = page(c("SECTION 1: Header - title, intro, watch/subscribe buttons") + hero
               + c("SECTION 2: Latest sermon - big YouTube player (left) + message details card (right)") + featured
               + c("SECTION 3: Filter chips + recent messages grid (9 YouTube embeds)") + recent
               + c("SECTION 4: Call to action - Join us this Sunday") + cta
               + c("Script: cover photo with a play button for any video that has one (optional; without it the normal YouTube player shows)") + sec(VC_JS, pad="0"), hdr, key="sermons")
write("sermons", sermons)

# =====================================================================
# PHOTO GALLERY  (matches v3, the version verified in the CMS)
# Edit the data below, then run:  python3 tools/gen_pages.py
# =====================================================================
GALLERY_COVER = "https://fbcmanassas.org/files/PhotographyLogo2-1.jpg"
PORTFOLIO_URL = "https://fbcphotography.myportfolio.com/home"
PHOTO_EMAIL = "fbcphotodirectory@gmail.com"
# Featured album (big Lightroom slideshow). share = the id in the Lightroom embed URL.
# Add firstlook=True to any album (or to FEATURED) that so far shows only a few highlight photos.
FEATURED = dict(title="FBC Day Cruise", cats="events", date="September 5, 2026", photos=173,
                share="0c3cfd1047b241a8ac602f75972b7bf9", link="https://adobe.ly/4cX63Rn")
# Newest first. Each album becomes one card with its own Lightroom slideshow.
ALBUMS = [
    dict(title="Usher's Anniversary", cats="worship events", date="August 16, 2026", photos=107, share="f3d318fb178f467db2b670183518d86b", link="https://adobe.ly/4hVJePE"),
    dict(title="Youth Splash Down", cats="youth events", date="August 8, 2026", photos=22, share="ebc3219e0c854a44bd3e4fbbfef3c834", link="https://adobe.ly/4hUws3M"),
    dict(title="Youth Spring Fest", cats="youth events", date="May 9, 2026", photos=378, share="4d88c8d2efb04b05867a42c430050b3f", link="https://adobe.ly/4wq3oXI"),
    dict(title="Graduation Service", cats="worship events", date="June 15, 2026", photos=43, share="774e53a174c34868bb45082283f59d01", link="https://adobe.ly/4vC7bBd"),
    dict(title="Youth Christmas Play", cats="youth worship", date="December 2025", photos=120, share="1cbef6d2190e4975aa6f5e3315529b37", link="https://adobe.ly/4psSmwH"),
    dict(title="Missions Feed the Children", cats="missions events", date="September 13, 2025", photos=94, share="ea82b57a566f45d49dad4999c053e932", link="https://adobe.ly/4grGpEO"),
]



def lr(share, fb=""):
    return f'<iframe src="https://lightroom.adobe.com/embed/shares/{share}/slideshow?background_color=%232D2D2D&amp;color=%23999999"{fb} style="max-width:100%;"></iframe>'

# "First Look": an album that so far shows only a few highlight photos while the rest are still being reviewed.
FIRSTLOOK_WORDS = "First Look &middot; more to come"
FIRSTLOOK_NOTE = "A First Look: these are the highlights. The rest of the photos are still being reviewed and will be added soon."
# The label is a plain span, not a table: the site theme puts a 40px margin under every table. On a card it sits in a slot of
# fixed height that is there whether or not the label is, so every card is the same size.
FL_SLOT_STYLE = "margin:0;height:28px;line-height:28px;overflow:hidden;font-size:11px;"
def firstlook_html(featured=False):
    pill = (f'<span style="background-color:{GOLD};border-radius:999px;padding:3px 10px;font-family:{B};font-size:11px;font-weight:bold;'
            f'letter-spacing:0.08em;text-transform:uppercase;color:{DARK};">{FIRSTLOOK_WORDS}</span>')
    if not featured: return pill
    note = txt(FIRSTLOOK_NOTE, 15, TGRAY, extra="line-height:1.4;padding-top:4px;")
    return f'<div style="margin:0;padding:6px 0 10px 0;line-height:24px;">{pill}{note}</div>'
def fl_slot(on, featured=False):
    """A marker the Page Editor fills with the First Look label (and empties again)."""
    if featured: return f'<div data-fbc-slot="firstlook">{firstlook_html(True) if on else ""}</div>'
    return f'<div data-fbc-slot="firstlook" style="{FL_SLOT_STYLE}">{firstlook_html() if on else "&nbsp;"}</div>'
# The CMS stylesheet forces every table in page content to width:100% !important on windows 1165px and narrower. Only an inline
# !important width beats it: three cards across, two in a column under 900px, one under 600px.
CARD_WIDTH = "clamp(33.333%,calc((900px - 100%) * 1000),clamp(50%,calc((600px - 100%) * 1000),100%))"
def card_width(html):
    return html.replace("width:33.333%;", f"width:33.333%;width:{CARD_WIDTH} !important;", 1)
def nomargin(html):
    """The site theme gives every table a 40px bottom margin; inside the album blocks that must not happen."""
    return html.replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
FL_ATTR = ' data-firstlook="1"'
def lr_box(share, href, fb=""):
    """The slideshow with a transparent link laid over it: clicking the pictures opens the full album. (A click inside an
    embedded slideshow never reaches the page, so the link has to sit on top of it.)"""
    return (f'<div data-fbc-embed="1" style="position:relative;max-width:100%;">{lr(share, fb)}'
            f'<a data-fbc-embed-link="1" href="{href}" title="Open the full album" aria-label="Open the full album" style="position:absolute;top:0;left:0;width:100%;height:100%;"></a></div>')
EMB_JS = """<script>
(function () {
  // fbcEmbedLinks: the transparent link over each album slideshow. The page already positions it; this script only makes sure
  // it sits on top of the slideshow and is exactly its size (a CMS may remove saved styles, but keeps styles set by a script).
  // Written without angle brackets, ampersands or backslashes so CMS editors cannot damage it.
  function fit() {
    var list = document.querySelectorAll('a[data-fbc-embed-link]');
    for (var i = 0; i !== list.length; i++) {
      var a = list[i];
      var box = a.parentNode;
      var frame = box.getElementsByTagName('iframe')[0];
      if (window.getComputedStyle(box).position === 'static') { box.style.position = 'relative'; }
      if (window.getComputedStyle(a).position !== 'absolute') { a.style.position = 'absolute'; a.style.top = '0px'; a.style.left = '0px'; }
      if (frame) {
        a.style.width = frame.offsetWidth + 'px';
        a.style.height = frame.offsetHeight + 'px';
      }
    }
  }
  fit();
  window.addEventListener('load', fit);
  window.addEventListener('resize', fit);
  setTimeout(fit, 600);
})();
</script>"""



cover = (f'<img src="{GALLERY_COVER}"{FI("hero.cover")} alt="Photography ministry logo" width="1500" height="1500" '
         f'style="display:block;margin:0 auto;width:auto;height:auto;max-width:100%;max-height:510px;border:0;">')
hero_text = (eyebrow("Our Church Family", MAROON, 15, "0.16em") + sp(20) + h("h1", "Photo Gallery", 64, MAROON, lh="1.04") + sp(20)
             + txt("Moments from worship, ministry, and community life at First Baptist Church of Manassas.", 21, TGRAY, extra="line-height:1.5;", fb=F("hero.intro", long=True)) + sp(28)
             + button_row(fluid_btn("View Full Portfolio", PORTFOLIO_URL, MAROON, WHITE, new_tab=True, fbl="hero.portfolio", fbh="hero.portfolio_url"),
                          fluid_btn("Contact Us", "mailto:" + PHOTO_EMAIL, GOLD, DARK, fbl="hero.contact", fbh="hero.contact_url")))
g_hero = section(TR(TD(
    fl_col(hero_text, "48%", 320, "0", td_id="fbcHeroText")
    + c("IMAGE: cover photo - replace the src with the CMS media URL")
    + fl_col(f'<div style="text-align:center;">{cover}</div>', "52%", 260, "0 0 0 24px", tbl_id="fbcHeroLogo")
    + CLEAR + c("Script: centers the header text beside the logo on wide screens (optional; harmless if blocked)") + HERO_JS)), pad="16px 0 0")

feat_head = T(TR(TD(f'<h2 style="margin:0;padding:8px 0 4px 0;font-family:{H};font-size:36px;font-weight:normal;line-height:1.15;color:{MAROON};">Featured Album</h2>', valign="middle"),
                 TD(link("Open full album &rarr;", FEATURED["link"], f"margin:0;padding:0;font-family:{B};font-size:17px;font-weight:bold;color:{MAROON};", FH("link")),
                    valign="middle", align="right", style="text-align:right;")))
feat_attrs = FITEM("albums") + ' data-featured="1" data-feat-cats="' + FEATURED["cats"] + '"' + (FL_ATTR if FEATURED.get("firstlook") else "")
feat_block = nomargin(f"<div{feat_attrs}>" + feat_head
              + txt(SPANS([("title", FEATURED["title"]), ("date", FEATURED["date"]), f'<span{F("photos")}>{FEATURED["photos"]}</span> Photos']), 17, TGRAY)
              + fl_slot(FEATURED.get("firstlook"), True)
              + c("Lightroom embed: featured album (Lightroom > Share > Embed > copy the share id into the src). The Page Editor can make any album the featured one.")
              + lr_box(FEATURED["share"], FEATURED["link"], FL("embed")) + "</div>")
g_feat = sec(c("Filter chips: each has data-filter=KEY; a card shows when its data-cats contains KEY (script at the end of the albums section)") + chips([("All", "all"), ("Worship", "worship"), ("Youth", "youth"), ("Events", "events"), ("Missions", "missions"), ("Baptisms", "baptisms")], ident="fbcFilters", scroll=True)
             + feat_block, pad="0")

def album(a):
    inner = (lr_box(a["share"], a["link"], FL("embed")) + sp(16)
             + title_block(txt(a["title"], 22, MAROON, "600", H, "line-height:1.2;min-height:53px;", fb=F("title"))) + sp(8)
             + txt(SPANS([("date", a["date"]), f'<span{F("photos")}>{a["photos"]}</span> photos']), 15, TGRAY, extra="line-height:24px;") + fl_slot(a.get("firstlook"))
             + '<div style="margin:0;line-height:24px;">' + link("View album &rarr;", a["link"], f"font-family:{B};font-size:16px;font-weight:bold;color:{MAROON};", FH("link")) + "</div>")
    return card_width(nomargin(flow_card(inner, height=336, gap=24, cats=a["cats"], eq=True, item=FITEM("albums") + (FL_ATTR if a.get("firstlook") else ""))))
g_albums = sec(T(TR(TD(h("h2", '<a id="albums" name="albums"></a>Browse Recent Albums', 36, MAROON), valign="middle"), TD("&nbsp;", valign="middle", align="right"))) + sp(12)
               + c("Album grid: newest first; cards re-flow automatically") + flow([album(a) for a in ALBUMS], "album")
               + '<div id="fbcNoAlbums"></div>'
               + c("Email script: clicking an email link copies the address and shows it (optional; without it the links open the mail app)") + MAIL_JS
    + c("Filter script: needs a CMS that keeps <script> tags (no style block or inline handlers needed)") + FILTER_JS
    + c("Link script: keeps the transparent link over each slideshow in place (optional; harmless if blocked)") + EMB_JS
    + c("Script: makes every album card as tall as the tallest one (optional; the fixed heights are the fallback)") + EQ_JS, bg=LGRAY, pad="12px 0 0")

cta_col = fl_col
cta_text = (h("h2", "Were you at an event?", 40, WHITE, fb=F("cta.heading")) + sp(12)
            + txt("Share your photos with the church family. Email them to the media team and we&rsquo;ll add them to the albums.", 19, CREAM, extra="line-height:1.5;", fb=F("cta.text", long=True)))
cta_removal = (f'<div style="margin:0;font-family:{B};font-size:14px;color:{CREAM};line-height:1.5;">Want a photo of you or your child removed? Please '
               + link("reach out to the media team", "mailto:" + PHOTO_EMAIL + "?subject=Photo%20removal%20request", f"color:{GOLD};font-weight:bold;text-decoration:underline;", FH("cta.removal_url"))
               + " and we will take it down right away.</div>")
g_cta_inner = (cta_col(cta_text, "66%", 240, "0 24px 0 0")
               + cta_col(btn("Send us your photos", "mailto:" + PHOTO_EMAIL + "?subject=Photos%20for%20the%20FBC%20gallery", GOLD, DARK, 18, "14px 32px", fbl="cta.button", fbh="cta.button_url"), "34%", 220, "20px 0 0 0")
               + '<div style="font-size:0;line-height:0;"><br clear="all" style="clear:both;"></div>'
               + sp(16) + cta_removal)
g_cta = section(TR(TD(c("Call to action: text and button sit side by side on wide screens and stack on phones (floating tables with a minimum width)")
                      + rounded(g_cta_inner, DEEP, 20, "28px 24px"))), pad="0")

ghdr = f"""<!-- =====================================================================
  FBC PHOTO GALLERY PAGE - CMS EMBED (matches the CMS-verified v3)
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags). Fonts are Fraunces + Source Sans 3 (falls back to
  Georgia/Arial). If your theme does not already load them, add this to the site <head>:
  https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600&family=Source+Sans+3:wght@400;600;700&display=swap
  Site header, breadcrumb and footer come from your CMS template (not included).

  ADDING A NEW ALBUM: copy one whole card (from "ALBUM CARD START" to "ALBUM CARD END"),
  paste it right under the "NEWEST ALBUM FIRST" comment, then change the Lightroom share id in the
  iframe src, the title, the date/photo count and the "View album" link. The other cards re-flow on
  their own. Delete the last card now and then to keep the list short.
  FEATURED ALBUM: any album can be the big one at the top. In the Page Editor, open the album and choose "Make this the featured
  album"; the old featured album moves back into Browse Recent Albums (in date order) and the new one leaves it.
  FIRST LOOK: an album that so far shows only a few highlight photos can carry a gold "First Look - more to come" label
  (Page Editor: tick "First Look" on the album). Untick it when the whole album is ready.
  CLICKABLE SLIDESHOWS: a transparent link lies over every slideshow, so clicking the pictures opens the full album.
  FILTERS: each card carries data-cats="worship events" (space-separated keys). Each chip carries
  data-filter="key"; clicking it shows only cards whose data-cats contains that key ("all" shows everything)
  and scrolls to the albums. To tag a new album, set its data-cats. To add a chip, copy one in the chip row,
  change its label and data-filter, and use that key in the cards. Needs the <script> at the bottom of the
  albums section (it does not use style blocks or onclick attributes, which this CMS strips).
  LIGHTROOM: open the album in Lightroom web, Share > publish, copy the embed code; the long id
  between /embed/shares/ and /slideshow is the share id. Albums must be shared publicly.

{PALETTE}
====================================================================== -->
"""
gallery = page(c("SECTION 1: Header - title, intro, buttons, cover photo (2 columns)") + g_hero
               + c("SECTION 2: Filter chips + featured album (Lightroom slideshow)") + g_feat
               + c("SECTION 3: Browse recent albums - one Lightroom slideshow per card") + g_albums
               + c("SECTION 4: Call to action - send us your photos") + g_cta, ghdr, key="gallery")
write("photo-gallery", gallery)

# =====================================================================
# FORMS
# Edit FORM_SECTIONS below, then run:  python3 tools/gen_pages.py
# Every link is a "#" PLACEHOLDER until you set the real PDF / online form address.
# =====================================================================
OFFICE_EMAIL = "[office@fbcmanassas.org]"
# (section heading, [ (icon entity, title, description, keywords for search, button text, link) ... ])
FORM_SECTIONS = [
    ("Facility &amp; Event Planning", [
        ("&#127963;&#65039;", "Facility Use Application", "Required for reserving any room or space at FBC Manassas for ministry or private events.", "facility building room application event", "Download PDF", "#"),
        ("&#128141;", "Wedding Guidelines &amp; Request", "Policies, scheduling details, and request paperwork for holding weddings at the church.", "wedding marriage ceremony guidelines", "Download PDF", "#"),
        ("&#128197;", "Ministry Planning Form", "Submission form for scheduling ministry events and activities for the upcoming calendar year.", "ministry planning calendar year events", "Download Form", "#"),
    ]),
    ("Administrative &amp; Operations", [
        ("&#128179;", "Procurement Request Form", "Submit this form for ministry purchases, expense approvals, and financial reimbursements.", "procurement finance purchase request money", "Download Form", "#"),
        ("&#128226;", "Ministry Marketing Request", "Request graphics, social media posts, bulletin announcements, or slide displays for your ministry.", "marketing communications graphics flyer social media", "Submit Request", "#"),
        ("&#129309;", "Ministry Support Request", "General administrative or logistical support paperwork for ministry leaders and volunteers.", "support assistance help ministry", "Download Form", "#"),
    ]),
]
FORMS_FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"   # same system font stack as the supplied layout
def form_card(icon, title, desc, kw, btext, href):
    """Icon tile on the left, text on the right (a two-cell table, since flex is not safe in this CMS). White card, gold border."""
    tile = (f'<td valign="top" width="60" style="width:60px;padding:0 16px 0 0;"><table role="presentation" width="52" cellpadding="0" cellspacing="0" border="0" style="width:52px;border-collapse:separate;border-radius:8px;"><tr>'
            f'<td align="center" valign="middle" width="52" height="52" bgcolor="{CREAM}" style="width:52px;height:52px;background-color:{CREAM};border-radius:8px;font-size:28px;line-height:52px;text-align:center;"{F("icon")}>{icon}</td></tr></table></td>')
    a = (f'<a href="{href}" target="_blank" rel="noopener noreferrer"{F("button")}{FH("button_url")} style="text-decoration:none;display:block;white-space:nowrap;padding:7px 14px;'
         f'font-family:{FORMS_FONT};font-size:14px;font-weight:600;color:{WHITE};text-align:center;">{btext}</a>')
    button = T(TR(f'<td align="center" bgcolor="{MAROON}" style="background-color:{MAROON};border-radius:6px;">{a}</td>'), width="auto", style="border-radius:6px;")
    text = (f'<div style="margin:0 0 6px 0;font-family:{FORMS_FONT};font-size:18px;font-weight:600;line-height:1.25;color:{MAROON};"{F("title")}>{title}</div>'
            f'<div style="margin:0 0 14px 0;font-family:{FORMS_FONT};font-size:15px;line-height:1.45;color:{TGRAY};"{F("desc", long=True)}>{desc}</div>' + button)
    box = (f'<table role="presentation" width="100%" height="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{WHITE}" style="width:100%;height:100%;border-collapse:separate;background-color:{WHITE};border:1px solid {GOLD};border-radius:10px;">'
           f'<tr><td valign="top" height="100%" style="height:100%;padding:20px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:separate;"><tr>{tile}<td valign="top">{text}</td></tr></table></td></tr></table>')
    return (f'<table role="presentation" align="left" width="33%" cellpadding="0" cellspacing="0" border="0" data-eq="1"{FITEM("forms")} data-keywords="{kw}" '
            f'style="width:33.333%;min-width:320px;max-width:100%;border-collapse:separate;"><tr><td valign="top" height="270" style="height:270px;padding:0 10px 20px 10px;">{box}</td></tr></table>')

def form_section(n, heading, items):
    head = T(TR(f'<td style="border-bottom:2px solid {GOLD};padding:0 0 8px 0;"><h2{F(f"forms.s{n}")} style="margin:0;font-family:{FORMS_FONT};font-size:22px;font-weight:700;line-height:1.25;color:{MAROON};">{heading}</h2></td>'), width="100%")
    return (f'<div data-fbc-section="{n}">' + head + sp(20) + c("Forms in this section: copy one whole card to add another; the other cards re-flow on their own")
            + flow([form_card(*it) for it in items], "form") + sp(20) + "</div>")

forms_head = (f'<div style="text-align:center;padding:0 0 8px 0;">'
              f'<h1{F("hero.title")} style="margin:0 0 10px 0;font-family:{FORMS_FONT};font-size:35px;font-weight:700;line-height:1.2;color:{MAROON};">Church Forms &amp; Resources</h1>'
              f'<p{F("hero.intro", long=True)} style="margin:0 auto;max-width:700px;font-family:{FORMS_FONT};font-size:17px;line-height:1.5;color:{TGRAY};">Find facility requests, ministry planning tools, administrative documents, and spiritual growth guides below. Click any card to download or view the document.</p></div>')
search_box = T(TR(TD(f'<input type="text" id="fbcFormSearch" placeholder="Search forms (e.g., wedding, facility, marketing)..." '
                     f'style="width:100%;box-sizing:border-box;padding:12px 16px;border:1px solid {GOLD};border-radius:8px;background-color:{WHITE};font-family:{FORMS_FONT};font-size:16px;color:{DARK};outline:none;">')),
               width="500", style="max-width:100%;", extra=' align="center"')
FORM_SEARCH_JS = r"""<script>
(function () {
  // Search box: a card shows when every word typed appears in its keywords or text. A section with no visible
  // cards is hidden. Written without angle brackets or ampersands so CMS editors cannot break it.
  var box = document.getElementById('fbcFormSearch');
  if (!box) { return; }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function run() {
    var q = (box.value || '').toLowerCase().replace(/^\s+|\s+$/g, '');
    var words = q ? q.split(/\s+/) : [];
    var shown = 0;
    each(document.querySelectorAll('table[data-keywords]'), function (card) {
      var hay = ((card.getAttribute('data-keywords') || '') + ' ' + (card.textContent || '')).toLowerCase();
      var ok = true;
      each(words, function (w) { if (hay.indexOf(w) === -1) { ok = false; } });
      card.style.display = ok ? '' : 'none';
      if (ok) { shown += 1; }
    });
    each(document.querySelectorAll('div[data-fbc-section]'), function (sec) {
      var any = false;
      each(sec.querySelectorAll('table[data-keywords]'), function (card) { if (card.style.display !== 'none') { any = true; } });
      sec.style.display = any ? '' : 'none';
    });
    var empty = document.getElementById('fbcNoForms');
    if (empty) {
      empty.textContent = shown ? '' : 'No forms match your search.';
      empty.style.cssText = shown ? '' : 'text-align:center;padding:24px 12px 36px 12px;font-family:Arial,Helvetica,sans-serif;font-size:18px;color:#666666;';
    }
  }
  box.addEventListener('input', run);
  box.addEventListener('keyup', run);
})();
</script>"""

forms_body = sec(
    c("Page header: centered title and intro")
    + forms_head + sp(22)
    + c("Search box: filters the cards below as you type (script at the end of this section)")
    + search_box + sp(34)
    + "".join(form_section(i + 1, hd, its) for i, (hd, its) in enumerate(FORM_SECTIONS))
    + '<div id="fbcNoForms"></div>'
    + c("Script: equalizes the card heights (optional; the fixed heights are the fallback)") + EQ_JS
    + c("Search script: needs a CMS that keeps <script> tags (no inline handlers needed)") + FORM_SEARCH_JS, pad="20px 0")

fhdr = f"""<!-- =====================================================================
  FBC FORMS PAGE - CMS EMBED
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags). Same layout as the supplied forms page (centered header, search box,
  sections with an underlined heading, icon cards with a small button) in the FBC colors.
  Site header, breadcrumb and footer come from your CMS template (not included).

  PLACEHOLDERS: every card's button link is "#" until you set the real PDF or online-form address (use the FBC Page
  Editor, or edit the href). PDF forms: upload the PDF to the CMS media library and paste its address as the link.
  ADDING A FORM: copy one whole card (from "FORM CARD START" to "FORM CARD END"), paste it into the section it belongs to,
  then change its icon, title, description, button and link. Put extra words people might search for in its data-keywords.
  The other cards re-flow on their own. To add a section, copy one whole <div data-fbc-section="..."> block.

{PALETTE}
====================================================================== -->
"""
forms = page(c("SECTION 1: Header, search box and forms grouped by section") + forms_body, fhdr, key="forms")
write("forms", forms)

# =====================================================================
# PASTOR'S PEN  (library page, built from the roadmap's live sample site)
# Edit PENS below, then run:  python3 tools/gen_pages.py
# Newest first. Picture names are date stamped (Pen_YYYY-MM-DD_img) so no week overwrites another;
# upload each picture to the CMS media library and the page finds it at PEN_IMG_BASE + name + ".jpg".
# =====================================================================
PEN_IMG_BASE = "https://fbcmanassas.org/wp-content/uploads/"
PEN_IMG_EXT = ".jpg"
PENS = [
    # Each entry is one week's actual Pastor's Pen HTML (saved in pens_html/). For now the library is five copies of the
    # November 1 Pen, so the library can be tried out. Real weeks are added with the FBC Page Editor (Pastor's Pen files),
    # which names each library card from the Pen's own header.
    dict(embed="pens_html/Pastors_Pen_2026-11-01_READY.html") for _ in range(5)
]
PEN_NOTE = "The full Pen continues here: Sunday Recap, Life Applicable Gems, and Sit With This This Week."

def pen_embed_html(path):
    """The body of a saved Pen file: its top-level table. (Fixes a stray width="100%%" some exports contain.)"""
    raw = open(R + path, encoding="utf-8").read()
    m = re.search(r"<body[^>]*>(.*)</body>", raw, re.S | re.I)
    return (m.group(1) if m else raw).strip().replace('width="100%%"', 'width="100%"')

def pen_embed_card(p):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" data-pen="1"{FITEM("pens")} style="width:100%;border-collapse:separate;">'
            f'<tr><td valign="top" style="padding:0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:separate;">'
            f'<tr><td style="background-color:{WHITE};padding:0;">{pen_embed_html(p["embed"])}</td></tr></table></td></tr></table>')

def pen_card(p):
    if p.get("embed"):
        return pen_embed_card(p)
    def pic(name, field, alt):
        return (f'<img src="{PEN_IMG_BASE}{name}{PEN_IMG_EXT}"{FI(field)} alt="{alt}" width="1280" height="720" '
                'style="display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border:0;border-radius:12px;">')
    if p["img"]:
        top = pic(p["img"], "img1", p["title"].replace('"', "&quot;"))
    else:   # no picture that week: a maroon title banner stands in
        top = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:separate;border-radius:12px;"><tr>'
               f'<td align="center" valign="middle" height="150" bgcolor="{MAROON}" style="height:150px;background-color:{MAROON};border-radius:12px;padding:16px 20px;font-family:{H};font-size:28px;line-height:1.2;color:{WHITE};text-align:center;"{F("banner")}>{p["title"]}</td></tr></table>')
    inner = (top + sp(16)
             + txt(SPANS([("date", p["date"]), ("occ", p["occ"])]), 13, MAROON, "bold", extra="letter-spacing:0.1em;text-transform:uppercase;line-height:1.35;") + sp(8)
             + h("h3", p["title"], 30, MAROON, "600", "1.15", fb=F("title")) + sp(8)
             + txt(SPANS([("preacher", p["preacher"])], sep="") , 16, TGRAY, "600", extra="line-height:1.4;") 
             + txt(f'<span{F("scripture")}>{p["scripture"]}</span>', 16, TGRAY, extra="line-height:1.4;") + sp(12)
             + txt(p["summary"], 18, DARK, extra="line-height:1.55;", fb=F("summary", long=True)))
    if p["img2"]:
        inner += sp(16) + pic(p["img2"], "img2", "")
    inner += sp(14) + txt(PEN_NOTE, 14, TGRAY, extra="line-height:1.5;", fb=F("note", long=True))
    card_html = rounded(inner, CREAM, 16, 20, f"border:1px solid {GOLD};")
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" data-pen="1"{FITEM("pens")} style="width:100%;border-collapse:separate;">'
            f'<tr><td valign="top" style="padding:0 0 20px 0;">{card_html}</td></tr></table>')

pen_cards = "".join(f"<!-- PEN CARD START: copy from here -->\n{pen_card(p)}\n<!-- PEN CARD END -->\n" for p in PENS)
pens_block = ("<!-- NEWEST SUNDAY FIRST: paste the new Pen card on the line below this one. The library list on the right builds itself from these cards. -->\n"
              + pen_cards + "<!-- To keep a rolling 12 months, delete the last card above (the oldest) -->\n")

# Header: page name and purpose on the left, logo on the right (same layout and script as Photo Gallery and Forms)
PEN_LOGO = "https://fbcmanassas.org/wp-content/uploads/PastorsPenLogo.png"
pen_logo_img = (f'<img src="{PEN_LOGO}"{FI("hero.logo")} alt="The Pastor&rsquo;s Pen" width="1000" height="1000" '
                'style="display:block;margin:0 auto;width:auto;height:auto;max-width:100%;max-height:340px;border:0;">')
pen_head_text = (eyebrow("Weekly Word", MAROON, 15, "0.16em", fb=F("hero.eyebrow", upper=True)) + sp(20)
                 + h("h1", "The Pastor&rsquo;s Pen", 64, MAROON, lh="1.04", fb=F("hero.title")) + sp(20)
                 + txt("A weekly word from your pastor. Every Sunday, written down, so the Word goes home with you.", 21, TGRAY, extra="line-height:1.5;", fb=F("hero.intro", long=True)))
pen_hero = section(TR(TD(
    fl_col(pen_head_text, "48%", 320, "0", td_id="fbcHeroText")
    + c("IMAGE: Pastor's Pen logo - replace the src with the CMS media URL")
    + fl_col(f'<div style="text-align:center;font-size:0;line-height:0;">{pen_logo_img}</div>', "52%", 260, "0 0 0 24px", tbl_id="fbcHeroLogo")
    + CLEAR + c("Script: centers the text beside the logo on wide screens and puts the logo above the text on phones") + HERO_JS)), pad="0 0 24px")

CTA_JS = r"""<script>
(function () {
  // fbcCtaCenter: the call-to-action text and buttons are two cells of ONE table row, and valign=middle centers the buttons
  // beside the text with no script at all. This script only does the phone layout: on a narrow screen it stacks the two cells
  // (buttons under the text, with less room inside the band), because a CMS strips media queries. Styles set from a script are kept by a CMS, unlike saved styles.
  // This script sits above the band in the page, so it waits until the page has loaded before looking for it.
  // Written without angle brackets, ampersands or backslashes so CMS editors cannot damage it.
  var started = false;
  function setup() {
    if (started) { return; }
    var h = document.querySelector('[data-fbc="cta.heading"]');
    var b = document.querySelector('[data-fbc="cta.button"]');
    if (!h) { return; }
    if (!b) { return; }
    var up = [];
    var n = h;
    while (n) { up.push(n); n = n.parentNode; }
    var common = b;
    while (common) { if (up.indexOf(common) !== -1) { break; } common = common.parentNode; }
    if (!common) { return; }
    function column(node) {
      var c = node;
      while (c.parentNode) { if (c.parentNode === common) { return c; } c = c.parentNode; }
      return null;
    }
    var textCell = column(h);
    var btnCell = column(b);
    if (!textCell) { return; }
    if (!btnCell) { return; }
    if (textCell === btnCell) { return; }
    var tbl = common;
    while (tbl) { if (tbl.tagName === 'TABLE') { break; } tbl = tbl.parentNode; }
    if (!tbl) { return; }
    var band = tbl.parentNode;
    if (band) { if (band.tagName !== 'TD') { band = null; } }
    started = true;
    var tw = textCell.style.width;
    var tp = textCell.style.paddingRight;
    var bw = btnCell.style.width;
    var bp = btnCell.style.paddingTop;
    var bl = btnCell.style.paddingLeft;
    var sl = band ? band.style.paddingLeft : '';
    var sr = band ? band.style.paddingRight : '';
    var st = band ? band.style.paddingTop : '';
    var sb = band ? band.style.paddingBottom : '';
    function layout() {
      var w = tbl.getBoundingClientRect().width;
      if (Math.max(w, 600) === 600) {
        textCell.style.display = 'block';
        textCell.style.width = '100%';
        textCell.style.paddingRight = '0px';
        btnCell.style.display = 'block';
        btnCell.style.width = '100%';
        btnCell.style.paddingTop = '20px';
        btnCell.style.paddingLeft = '0px';
        if (band) { band.style.paddingLeft = '24px'; band.style.paddingRight = '24px'; band.style.paddingTop = '56px'; band.style.paddingBottom = '56px'; }
        return;
      }
      textCell.style.display = '';
      textCell.style.width = tw;
      textCell.style.paddingRight = tp;
      btnCell.style.display = '';
      btnCell.style.width = bw;
      btnCell.style.paddingTop = bp;
      btnCell.style.paddingLeft = bl;
      if (band) { band.style.paddingLeft = sl; band.style.paddingRight = sr; band.style.paddingTop = st; band.style.paddingBottom = sb; }
    }
    layout();
    window.addEventListener('load', layout);
    window.addEventListener('resize', layout);
    setTimeout(layout, 400);
  }
  setup();
  document.addEventListener('DOMContentLoaded', setup);
  window.addEventListener('load', setup);
  setTimeout(setup, 300);
  setTimeout(setup, 1200);
})();
</script>"""
# Footer: call to action (text left, buttons right; stacks on phones like the other pages' bands)
pen_foot_text = (txt("Worship With Us", 14, GOLD, "bold", extra="letter-spacing:0.18em;text-transform:uppercase;line-height:1.3;", fb=F("cta.eyebrow")) + sp(10)
                 + h("h2", "Hear the Word in person this Sunday", 40, WHITE, lh="1.12", fb=F("cta.heading")) + sp(10)
                 + txt("Join us for worship at 9:00 AM at 9258 Center Street, Manassas, with Sunday School at 11:00 AM. Bring a friend, and let someone know they are seen. Can&rsquo;t be here? Worship with us live online.", 19, CREAM, extra="line-height:1.5;", fb=F("cta.text", long=True)))
pen_foot_btns = (btn("Plan a Visit", PLAN_A_VISIT, GOLD, DARK, 18, "14px 32px", fbl="cta.button", fbh="cta.button_url") + sp(12)
                 + btn("Watch Live", YT_STREAMS, CREAM, DARK, 18, "14px 32px", fbl="cta.button2", fbh="cta.button2_url"))
pen_foot_inner = fl_col(pen_foot_text, "66%", 240, "0 24px 0 0") + fl_col(pen_foot_btns, "34%", 220, "14px 0 0 0") + CLEAR
pen_foot = sec(sp(8) + c("Call to action: text and buttons sit side by side on wide screens and stack on phones") + rounded(pen_foot_inner, MAROON, 20, "28px 24px"), pad="24px 0 0")

PEN_LIB_FALLBACK = "Scroll down to read earlier Sundays."
pen_lib_col = (txt("The Library &nbsp;&middot;&nbsp; Rolling 12 Months", 13, GOLD, "bold", extra="letter-spacing:0.14em;text-transform:uppercase;", fb=F("lib.label")) + sp(10)
               + f'<div id="fbcPenLib" style="max-height:640px;overflow-y:auto;font-family:{B};font-size:15px;color:{TGRAY};">{PEN_LIB_FALLBACK}</div>' + sp(10)
               + txt("Archive: 2026 &nbsp;&middot;&nbsp; Older years move here each year.", 14, TGRAY, extra="line-height:1.5;", fb=F("lib.archive")))
PEN_JS = r"""<script>
(function () {
  // Pastor's Pen library. Each Sunday is one card in the left column; the list on the right is built from those cards,
  // and clicking a Sunday shows only that card. With scripts blocked every card simply stays stacked, newest first.
  // Written without angle brackets or ampersands so CMS editors cannot HTML-escape it and break the script.
  var pens = document.querySelectorAll('table[data-pen]');
  var lib = document.getElementById('fbcPenLib');
  if (!lib) { return; }
  if (!pens.length) { return; }
  var entries = [];
  var box = document.getElementById('fbcPenBox');
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  // The Pen's header is the row with three lines: "1st Sunday . Sunday, November 1, 2026", the title, and the verses.
  function words(n) { return (n.textContent || '').replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, ''); }
  function header(card) {
    var cells = card.getElementsByTagName('td');
    for (var k = 0; k !== cells.length; k++) {
      var kids = cells[k].children;
      if (kids.length !== 0) {
        if (Math.max(kids.length, 3) === kids.length) {
          var first = words(kids[0]);
          if (/Sunday/.test(first)) {
            if (/[0-9][0-9][0-9][0-9]/.test(first)) { return [first, words(kids[1]), words(kids[2])]; }
          }
        }
      }
    }
    return ['', '', ''];
  }
  function paint(e, on) {
    e.a.style.backgroundColor = on ? '#6B1735' : '#ffffff';
    e.a.style.borderColor = on ? '#6B1735' : '#C9A55C';
    e.d.style.color = on ? '#E3C78F' : '#666666';
    e.t.style.color = on ? '#ffffff' : '#6B1735';
    e.p.style.color = on ? '#F7F3EC' : '#666666';
  }
  function show(i) {
    each(pens, function (p, j) { p.style.display = (j === i) ? '' : 'none'; });
    each(entries, function (e, j) { paint(e, j === i); });
  }
  function line(text, css) {
    var d = document.createElement('div');
    d.style.cssText = css;
    d.textContent = text;
    return d;
  }
  lib.textContent = '';
  each(pens, function (card, j) {
    var a = document.createElement('a');
    a.setAttribute('href', '#');
    a.setAttribute('data-pen-idx', String(j));
    a.style.cssText = 'display:block;text-decoration:none;margin:0 0 10px 0;padding:12px 14px;border:1px solid #C9A55C;border-radius:12px;background-color:#ffffff;';
    var h3 = header(card);
    var keep = ['data-pen-line1', 'data-pen-title', 'data-pen-verses'];
    for (var q = 0; q !== 3; q++) { if (card.hasAttribute(keep[q])) { h3[q] = card.getAttribute(keep[q]); } }
    var d = line(h3[0], 'font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.4;');
    var t = line(h3[1], 'font-family:Arial,Helvetica,sans-serif;font-size:17px;font-weight:bold;line-height:1.3;');
    var p = line(h3[2], 'font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.4;');
    a.appendChild(d); a.appendChild(t); a.appendChild(p);
    lib.appendChild(a);
    entries.push({ a: a, d: d, t: t, p: p });
  });
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest ? ev.target.closest('a[data-pen-idx]') : null;
    if (!a) { return; }
    ev.preventDefault();
    ev.stopPropagation();
    var i = parseInt(a.getAttribute('data-pen-idx'), 10);
    show(i);
    var holder = box ? box : pens[i];
    if (box) { box.scrollTop = 0; }
    var r = holder.getBoundingClientRect();
    if (Math.max(r.top, 0) !== r.top) { holder.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  }, true);
  function fit() {
    // The library list scrolls on its own. This is set here (not only in the markup) because some CMS editors drop
    // overflow from inline styles but keep what a script sets.
    lib.style.maxHeight = '640px';
    lib.style.overflowY = 'auto';
    lib.style.overflow = 'auto';
    lib.style.webkitOverflowScrolling = 'touch';
    if (!box) { return; }
    box.style.maxHeight = '';
    box.style.overflowY = '';
    var pr = box.getBoundingClientRect();
    var lr = lib.getBoundingClientRect();
    if (Math.max(pr.right - lr.left - 2, 0) === 0) {
      box.style.maxHeight = '700px';
      box.style.overflowY = 'auto';
    }
  }
  show(0);
  fit();
  window.addEventListener('load', fit);
  window.addEventListener('resize', fit);
})();
</script>"""
pen_body = sec(
    c("Two columns: the Pen on the left (the selected Sunday shows), the library list on the right (built by the script below). Side by side, each column scrolls on its own; on phones they stack and the page scrolls normally.")
    + fl_col(f'<div id="fbcPenBox" style="border:1px solid {GOLD};background-color:{WHITE};">{pens_block}</div>', "62%", 340, "0 12px 0 0")
    + fl_col(pen_lib_col, "38%", 280, "0 0 0 12px")
    + CLEAR + c("Library script: builds the list from the cards and shows the Sunday you click (optional; without it every card stays stacked)") + PEN_JS, pad="0")

phdr = f"""<!-- =====================================================================
  FBC PASTOR'S PEN PAGE - CMS EMBED
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags). Pictures are loaded from the CMS media library.
  LOGO: the header logo is PEN_LOGO in tools/gen_pages.py; upload it to the CMS and set that address.

  EACH SUNDAY: the left column shows that Sunday's actual Pastor's Pen. Easiest: open tools/dashboard.html (FBC Page Editor),
  load this page, and use "Add Pen files" to pick one or many Pen HTML files. By hand: copy everything inside <body> ... </body>
  of the Pen file (the one big table) and paste it inside a new "PEN CARD START" ... "PEN CARD END" wrapper (copy a wrapper from below).
  The library list on the right names each card from the Pen's own maroon header: line 1 "1st Sunday . Sunday, November 1, 2026",
  line 2 the sermon title, line 3 the verses. Nothing else to fill in. If a Pen has no such header, give its wrapper the
  attributes data-pen-line1, data-pen-title and data-pen-verses (the FBC Page Editor fills them in for you); they win over the header.
  Put the newest Sunday first, and delete the oldest at the bottom to keep a rolling 12 months.
  The Pen's own pictures keep loading from their addresses in the Pen file (the CMS media library).

{PALETTE}
====================================================================== -->
"""
pen_page = page(c("SECTION 1: Header - page name and purpose on the left, logo on the right") + pen_hero + c("SECTION 2: This Sunday's Pen + the library") + pen_body + c("SECTION 3: Call to action") + pen_foot, phdr, key="pen")
# No theme padding or margin at the top of the page or under the footer: every bare cell and table gets explicit zeros
pen_page = pen_page.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
write("pastors-pen", pen_page)


# =====================================================================================================
# PASTOR'S HIGHLIGHTS: same two-sided header and call-to-action footer as the Pastor's Pen, with five tabs
# (this week on the left, oldest on the right) instead of a library. Each tab shows one week's highlights HTML.
# =====================================================================================================
HL_LOGO = "https://fbcmanassas.org/wp-content/uploads/PastorsHighlightsLogo.png"
hl_logo_img = (f'<img src="{HL_LOGO}"{FI("hero.logo")} alt="Pastor&rsquo;s Highlights" width="1000" height="1000" '
               'style="display:block;margin:0 auto;width:auto;height:auto;max-width:100%;max-height:340px;border:0;">')
hl_head_text = (eyebrow("Week by Week", MAROON, 15, "0.16em", fb=F("hero.eyebrow", upper=True)) + sp(20)
                + h("h1", "Pastor&rsquo;s Highlights", 64, MAROON, lh="1.04", fb=F("hero.title")) + sp(20)
                + txt("The moments, people and ministries your pastor wants you to see. The last five weeks, one tab each, newest first.", 21, TGRAY, extra="line-height:1.5;", fb=F("hero.intro", long=True)))
hl_hero = section(TR(TD(
    fl_col(hl_head_text, "48%", 320, "0", td_id="fbcHeroText")
    + c("IMAGE: Pastor's Highlights logo - replace the src with the CMS media URL")
    + fl_col(f'<div style="text-align:center;font-size:0;line-height:0;">{hl_logo_img}</div>', "52%", 260, "0 0 0 24px", tbl_id="fbcHeroLogo")
    + CLEAR + c("Script: centers the text beside the logo on wide screens and puts the logo above the text on phones") + HERO_JS)), pad="0 0 24px")

# Footer: the same call to action layout as the Pen page
hl_foot_text = (txt("Be Part of It", 14, GOLD, "bold", extra="letter-spacing:0.18em;text-transform:uppercase;line-height:1.3;", fb=F("cta.eyebrow")) + sp(10)
                + h("h2", "See what God is doing, in person", 40, WHITE, lh="1.12", fb=F("cta.heading")) + sp(10)
                + txt("These highlights are only a glimpse. Join us for worship at 9:00 AM at 9258 Center Street, Manassas, with Sunday School at 11:00 AM. Can&rsquo;t be here? Worship with us live online.", 19, CREAM, extra="line-height:1.5;", fb=F("cta.text", long=True)))
hl_foot_btns = (btn("Plan a Visit", PLAN_A_VISIT, GOLD, DARK, 18, "14px 32px", fbl="cta.button", fbh="cta.button_url") + sp(12)
                + btn("Watch Live", YT_STREAMS, CREAM, DARK, 18, "14px 32px", fbl="cta.button2", fbh="cta.button2_url"))
hl_foot_inner = fl_col(hl_foot_text, "66%", 240, "0 24px 0 0") + fl_col(hl_foot_btns, "34%", 220, "14px 0 0 0") + CLEAR
hl_foot = sec(sp(8) + c("Call to action: text and buttons sit side by side on wide screens and stack on phones") + rounded(hl_foot_inner, MAROON, 20, "28px 24px"), pad="24px 0 0")

# One tab = one week. The tab name is the week's "label" field; the week's own HTML goes in the cell marked data-hl-body.
HL_EMPTY = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:separate;"><tr><td style="padding:20px;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:separate;"><tr>'
            f'<td align="center" valign="middle" bgcolor="{LGRAY}" style="background-color:{LGRAY};border:2px dashed {GOLD};border-radius:12px;padding:48px 24px;font-family:{B};font-size:17px;line-height:1.5;color:{TGRAY};text-align:center;">'
            f'[PASTOR&rsquo;S HIGHLIGHTS: add this week&rsquo;s highlights here. In the Page Editor, open this week and paste or pick the highlights HTML.]</td></tr></table></td></tr></table>')
HL_WEEKS = ["Week 1", "Week 2", "Week 3", "Week 4", "Week 5"]   # newest first; edit each tab name in the Page Editor
def hl_week(label):
    return ('<!-- WEEK START: copy from here -->\n'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" data-hl="1" data-hl-label="{label}"{FITEM("hl")} style="width:100%;border-collapse:separate;">'
            f'<tr data-hl-title="1"><td style="padding:16px 20px 0 20px;">{txt(label, 22, MAROON, "bold", fb=F("label"))}</td></tr>'
            f'<tr><td data-hl-body="1" data-hl-empty="1" style="padding:0;">{HL_EMPTY}</td></tr></table>\n'
            '<!-- WEEK END -->\n')
hl_weeks_block = ("<!-- NEWEST WEEK FIRST (leftmost tab): paste a new week's wrapper on the line below this one -->\n"
                  + "".join(hl_week(w) for w in HL_WEEKS)
                  + "<!-- Keep five weeks: delete the last wrapper above (the oldest, rightmost tab) when you add a new one -->\n")
HL_JS = r"""<script>
(function () {
  // Pastor's Highlights tabs. Each week is one block in the box below; the tab row is built from those blocks
  // (newest on the left). With scripts blocked every week simply stays stacked, newest first.
  // Written without angle brackets or ampersands so CMS editors cannot HTML-escape it and break the script.
  var bar = document.getElementById('fbcHlTabs');
  var box = document.getElementById('fbcHlBox');
  if (!bar) { return; }
  var tabs = [];
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function words(n) { return (n.textContent || '').replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, ''); }
  // The weeks are the blocks marked data-hl. If a CMS dropped that mark, the weeks are the tables directly inside the box.
  var panels = [];
  each(document.querySelectorAll('table[data-hl]'), function (n) { panels.push(n); });
  if (panels.length === 0) {
    if (box) { each(box.children, function (n) { if (n.tagName === 'TABLE') { panels.push(n); } }); }
  }
  if (panels.length === 0) { return; }
  // A week's tab name is its title line. Looked up three ways, so it survives a CMS that drops some of the invisible marks:
  // the marked line, the first short cell of the block, then the block's data-hl-label.
  function titleCell(p) {
    var td = p.querySelector('td');
    if (!td) { return null; }
    if (td.hasAttribute('data-hl-body')) { return null; }
    if (Math.max(words(td).length, 40) !== 40) { return null; }
    return td;
  }
  function labelOf(p, i) {
    var el = p.querySelector('[data-fbc="label"]');
    var t = el ? words(el) : '';
    if (t === '') { var td = titleCell(p); if (td) { t = words(td); } }
    if (t === '') { t = p.getAttribute('data-hl-label') || ''; }
    if (t === '') { return 'Week ' + (i + 1); }
    return t;
  }
  function paint(a, on) {
    a.style.backgroundColor = on ? '#6B1735' : '#ffffff';
    a.style.borderColor = on ? '#6B1735' : '#C9A55C';
    a.style.color = on ? '#ffffff' : '#6B1735';
  }
  function show(i) {
    each(panels, function (p, j) { p.style.display = (j === i) ? '' : 'none'; });
    each(tabs, function (a, j) { paint(a, j === i); });
  }
  bar.textContent = '';
  each(panels, function (p, i) {
    var row = p.querySelector('[data-hl-title]');
    if (!row) { var tc = titleCell(p); if (tc) { row = tc.parentNode; } }
    if (row) { row.style.display = 'none'; }
    var a = document.createElement('a');
    a.setAttribute('href', '#');
    a.setAttribute('data-hl-idx', String(i));
    a.style.cssText = 'display:block;float:left;box-sizing:border-box;width:19%;min-width:110px;margin:0 1% 10px 0;padding:14px 8px;text-align:center;text-decoration:none;font-family:Arial,Helvetica,sans-serif;font-size:17px;font-weight:bold;line-height:1.25;border:1px solid #C9A55C;border-radius:12px;background-color:#ffffff;color:#6B1735;';
    a.textContent = labelOf(p, i);
    bar.appendChild(a);
    tabs.push(a);
  });
  var clr = document.createElement('div');
  clr.style.cssText = 'clear:both;height:0;font-size:0;line-height:0;';
  bar.appendChild(clr);
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest ? ev.target.closest('a[data-hl-idx]') : null;
    if (!a) { return; }
    ev.preventDefault();
    ev.stopPropagation();
    show(parseInt(a.getAttribute('data-hl-idx'), 10));
  }, true);
  show(0);
})();
</script>"""
hl_body = sec(
    c("Five tabs, one per week: this week on the left, the oldest on the right (the tabs are built by the script below from the weekly blocks)")
    + f'<div id="fbcHlTabs" style="font-family:{B};font-size:15px;color:{TGRAY};">Scroll down to read the earlier weeks.</div>'
    + c("Weekly highlights: one block per week, newest first")
    + f'<div id="fbcHlBox" style="border:1px solid {GOLD};background-color:{WHITE};">{hl_weeks_block}</div>'
    + c("Tabs script (optional; without it every week stays stacked)") + HL_JS, pad="0")

hl_hdr = f"""<!-- =====================================================================
  FBC PASTOR'S HIGHLIGHTS PAGE - CMS EMBED
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags). Pictures are loaded from the CMS media library.
  LOGO: the header logo is HL_LOGO in tools/gen_pages.py; upload it to the CMS and set that address.

  EACH WEEK: five tabs, newest on the left. Easiest: open tools/dashboard.html (FBC Page Editor), load this page, open a week
  and paste (or pick) that week's highlights HTML, or use "Add highlight files" to add several at once. Each week's tab name
  is its "Tab name" field. By hand: put the week's HTML inside the cell marked data-hl-body (delete data-hl-empty and the grey
  placeholder), and set the week's name in the field marked data-fbc="label".
  When a new week comes: add it at the top and delete the oldest (rightmost) so there are five.

{PALETTE}
====================================================================== -->
"""
hl_page = page(c("SECTION 1: Header - page name and purpose on the left, logo on the right") + hl_hero + c("SECTION 2: Five weekly tabs") + hl_body + c("SECTION 3: Call to action") + hl_foot, hl_hdr, key="hl")
hl_page = hl_page.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
write("pastors-highlights", hl_page)

# =====================================================================================================
# CHURCH CALENDAR: same two-sided header and call-to-action footer; twelve small folder-style tabs (January to December,
# left-justified) instead of the Highlights tabs. Each tab shows one month's calendar HTML.
# =====================================================================================================
CAL_LOGO = "https://fbcmanassas.org/wp-content/uploads/CalendarLogo.png"
cal_logo_img = (f'<img src="{CAL_LOGO}"{FI("hero.logo")} alt="Church Calendar" width="1000" height="1000" '
                'style="display:block;margin:0 auto;width:auto;height:auto;max-width:100%;max-height:340px;border:0;">')
cal_head_text = (txt("What&rsquo;s Happening", 15, MAROON, "bold", extra="letter-spacing:0.16em;text-transform:uppercase;line-height:1.3;", fb=F("hero.eyebrow", upper=True)) + sp(20)
                 + h("h1", "Church Calendar", 64, MAROON, lh="1.04", fb=F("hero.title")) + sp(20)
                 + txt("Every service, study, ministry meeting and special event at First Baptist, month by month. Pick a month to see what is ahead.", 21, TGRAY, extra="line-height:1.5;", fb=F("hero.intro", long=True)))
cal_hero = section(TR(TD(
    fl_col(cal_head_text, "48%", 320, "0", td_id="fbcHeroText")
    + c("IMAGE: Church Calendar logo - replace the src with the CMS media URL")
    + fl_col(f'<div style="text-align:center;font-size:0;line-height:0;">{cal_logo_img}</div>', "52%", 260, "0 0 0 24px", tbl_id="fbcHeroLogo")
    + CLEAR + c("Script: centers the text beside the logo on wide screens and puts the logo above the text on phones") + HERO_JS)), pad="0 0 24px")

cal_foot_text = (txt("Join Us", 14, GOLD, "bold", extra="letter-spacing:0.18em;text-transform:uppercase;line-height:1.3;", fb=F("cta.eyebrow")) + sp(10)
                 + h("h2", "Mark your calendar and come as you are", 40, WHITE, lh="1.12", fb=F("cta.heading")) + sp(10)
                 + txt("Worship is Sundays at 9:00 AM at 9258 Center Street, Manassas, with Sunday School at 11:00 AM, Bible Study on Wednesdays at 7:00 PM and IGNITE on Thursdays at 7:30 PM. Can&rsquo;t be here? Worship with us live online.", 19, CREAM, extra="line-height:1.5;", fb=F("cta.text", long=True)))
# This CMS removes every display: and white-space: style, and it removes backslashes from scripts. So the buttons keep their padding on the
# table cell (not on the link), and the text and the buttons are two cells of one row: valign="middle" centres them, no script needed.
def cal_btn(label, href, bg, color, fbl, fbh):
    a = link(label, href, f"font-family:{B};font-size:18px;font-weight:bold;color:{color};text-align:center;", F(fbl) + FH(fbh))
    return T(TR(f'<td align="center" bgcolor="{bg}" nowrap="nowrap" style="background-color:{bg};border-radius:999px;padding:16px 36px;">{a}</td>'),
             width="auto", style="border-radius:999px;")
cal_foot_btns = (cal_btn("Plan a Visit", PLAN_A_VISIT, GOLD, DARK, "cta.button", "cta.button_url") + sp(14)
                 + cal_btn("Watch Live", YT_STREAMS, CREAM, DARK, "cta.button2", "cta.button2_url"))
cal_foot_inner = T(TR(TD(cal_foot_text, "width:66%;padding:0;", valign="middle", width="66%")
                      + TD(cal_foot_btns, "width:34%;padding:0 0 0 76px;", valign="middle", width="34%")), width="100%")
cal_foot = sec(sp(8) + c("Call to action: text and buttons are two cells of one row (centered); on phones a script stacks them") + rounded(cal_foot_inner, MAROON, 20, "116px 76px"), pad="96px 0 72px")

CAL_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
CAL_EMPTY = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:separate;"><tr><td style="padding:20px;">'
             f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:separate;"><tr>'
             f'<td align="center" valign="middle" bgcolor="{LGRAY}" style="background-color:{LGRAY};border:2px dashed {GOLD};border-radius:12px;padding:48px 24px;font-family:{B};font-size:17px;line-height:1.5;color:{TGRAY};text-align:center;">'
             f'[CHURCH CALENDAR: add this month&rsquo;s calendar here. In the Page Editor, open this month and paste or pick the calendar HTML.]</td></tr></table></td></tr></table>')
def cal_month(label):
    return ('<!-- MONTH START: copy from here -->\n'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" data-cal="1" data-cal-label="{label}"{FITEM("cal")} style="width:100%;border-collapse:separate;">'
            f'<tr data-cal-title="1"><td style="padding:16px 20px 0 20px;">{txt(label, 22, MAROON, "bold", fb=F("label"))}</td></tr>'
            f'<tr><td data-cal-body="1" data-cal-empty="1" style="padding:0;">{CAL_EMPTY}</td></tr></table>\n'
            '<!-- MONTH END -->\n')
cal_months_block = ("<!-- No months yet. Each calendar you add (Page Editor: Add calendar files) becomes one block below with its own tab, most recent first. -->\n" + "\n")
CAL_JS = r"""<script>
(function () {
  // Church Calendar tabs: one small folder-style tab per calendar you have added, most recent first (on the left). Each calendar
  // is one block in the box below; the tab row is built from those blocks, and the current month opens first.
  // With scripts blocked every calendar simply stays stacked. Written without angle brackets or ampersands so CMS editors
  // cannot HTML-escape it and break the script.
  var bar = document.getElementById('fbcCalTabs');
  var box = document.getElementById('fbcCalBox');
  if (!bar) { return; }
  var FULL = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'];
  var tabs = [];
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  var WS = new RegExp('[' + String.fromCharCode(32, 9, 10, 13, 160) + ']+', 'g');
  function words(n) { return (n.textContent || '').replace(WS, ' ').replace(/^ +| +$/g, ''); }
  // The months are the blocks marked data-cal. If a CMS dropped that mark, they are the tables directly inside the box.
  var panels = [];
  each(document.querySelectorAll('table[data-cal]'), function (n) { panels.push(n); });
  if (panels.length === 0) {
    if (box) { each(box.children, function (n) { if (n.tagName === 'TABLE') { panels.push(n); } }); }
  }
  if (panels.length === 0) {
    bar.textContent = '';
    if (box) { box.style.display = 'none'; }
    return;
  }
  // A tab's name is its title line. Looked up three ways, so it survives a CMS that drops some of the invisible marks:
  // the marked line, the first short cell of the block, then the block's data-cal-label.
  function titleCell(p) {
    var td = p.querySelector('td');
    if (!td) { return null; }
    if (td.hasAttribute('data-cal-body')) { return null; }
    if (Math.max(words(td).length, 40) !== 40) { return null; }
    return td;
  }
  function labelOf(p, i) {
    var el = p.querySelector('[data-fbc="label"]');
    var t = el ? words(el) : '';
    if (t === '') { var td = titleCell(p); if (td) { t = words(td); } }
    if (t === '') { t = p.getAttribute('data-cal-label') || ''; }
    if (t === '') { return 'Calendar ' + (i + 1); }
    return t;
  }
  // "November 2026" gives month 10 and year 2026 (month -1 if the name is not a month)
  function parse(t) {
    var r = /^([A-Za-z]+)[.]?[ ]*([0-9][0-9][0-9][0-9])?$/.exec(t);
    if (!r) { return { m: -1, y: 0 }; }
    var w = r[1].toLowerCase();
    for (var k = 0; k !== 12; k++) {
      if (FULL[k] === w) { return { m: k, y: r[2] ? parseInt(r[2], 10) : 0 }; }
      if (FULL[k].slice(0, 3) === w) { return { m: k, y: r[2] ? parseInt(r[2], 10) : 0 }; }
    }
    return { m: -1, y: 0 };
  }
  // Each tab shows its name exactly as it was typed. Which month a calendar is for comes from its data-cal-key ("2026-11"),
  // or, if that is missing, from the name itself.
  var labels = [];
  each(panels, function (p, i) { labels.push(labelOf(p, i)); });
  function monthOf(p, i) {
    var k = p.getAttribute('data-cal-key') || '';
    var r = /^([0-9][0-9][0-9][0-9])-([0-9][0-9])$/.exec(k);
    if (r) { return { m: parseInt(r[2], 10) - 1, y: parseInt(r[1], 10) }; }
    return parse(labels[i]);
  }
  function paint(a, on) {
    a.style.backgroundColor = on ? '#6B1735' : '#F2F2F2';
    a.style.color = on ? '#ffffff' : '#6B1735';
    a.style.zIndex = on ? '3' : '1';
  }
  function show(i) {
    each(panels, function (p, j) { p.style.display = (j === i) ? '' : 'none'; });
    each(tabs, function (a, j) { paint(a, j === i); });
  }
  var nowD = new Date();
  var start = 0;
  var found = false;
  bar.textContent = '';
  each(panels, function (p, i) {
    var row = p.querySelector('[data-cal-title]');
    if (!row) { var tc = titleCell(p); if (tc) { row = tc.parentNode; } }
    if (row) { row.style.display = 'none'; }
    var pr = monthOf(p, i);
    if (!found) {
      if (pr.m === nowD.getMonth()) {
        if (pr.y === 0 || pr.y === nowD.getFullYear()) { start = i; found = true; }
      }
    }
    var a = document.createElement('a');
    var slant = 'polygon(0 100%, 14px 0, calc(100% - 14px) 0, 100% 100%)';
    a.setAttribute('href', '#');
    a.setAttribute('data-cal-idx', String(i));
    a.style.cssText = 'display:block;float:left;position:relative;z-index:1;box-sizing:border-box;min-width:66px;margin:0 -9px 0 0;padding:9px 24px 8px 24px;text-align:center;text-decoration:none;font-family:Arial,Helvetica,sans-serif;font-size:14px;font-weight:bold;line-height:1.2;background-color:#F2F2F2;color:#6B1735;';
    a.style.clipPath = slant;
    a.style.webkitClipPath = slant;
    a.textContent = labels[i];
    a.setAttribute('title', labels[i]);
    bar.appendChild(a);
    tabs.push(a);
  });
  var clr = document.createElement('div');
  clr.style.cssText = 'clear:both;height:0;font-size:0;line-height:0;';
  bar.appendChild(clr);
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest ? ev.target.closest('a[data-cal-idx]') : null;
    if (!a) { return; }
    ev.preventDefault();
    ev.stopPropagation();
    show(parseInt(a.getAttribute('data-cal-idx'), 10));
  }, true);
  show(start);
})();
</script>"""
# The calendar page keeps everything in this one script, including the call-to-action button centering.
# No empty line at the join: WordPress starts a new paragraph at an empty line, even inside a script, which breaks the script.
CAL_JS = CAL_JS[:-len("</script>")] + CTA_JS[len("<script>"):].lstrip("\n")

cal_body = sec(
    c("Small folder tabs, one per calendar you add, most recent on the left (built by the script below from the blocks in the box)")
    + f'<div id="fbcCalTabs" style="font-family:{B};font-size:15px;color:{TGRAY};"></div>'
    + c("The calendars: one block per month, most recent first")
    + f'<div id="fbcCalBox" style="border:1px solid {GOLD};border-top:3px solid {MAROON};background-color:{WHITE};">{cal_months_block}</div>'
    + c("Tabs script (optional; without it every month stays stacked)") + CAL_JS, pad="0")

cal_hdr = f"""<!-- =====================================================================
  FBC CHURCH CALENDAR PAGE - CMS EMBED  (build: centered-buttons-6)
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags). Pictures are loaded from the CMS media library.
  LOGO: the header logo is CAL_LOGO in tools/gen_pages.py; upload it to the CMS and set that address.

  EACH MONTH: the page starts with no tabs. Easiest: open tools/dashboard.html (FBC Page Editor), load this page, and use
  "Add calendar files" to pick one HTML file per month. Each file becomes a tab named from its month ("November 2026"), placed
  most recent first (leftmost); or paste one month's HTML under "Or paste one month". By hand: add a block like the ones the editor
  makes (a table marked data-cal with data-cal-label, a title row, and a cell marked data-cal-body holding the month's HTML).
  The current month opens first.

{PALETTE}
====================================================================== -->
"""
cal_page = page(c("SECTION 1: Header - page name and purpose on the left, logo on the right") + cal_hero + c("SECTION 2: Month tabs") + cal_body + c("SECTION 3: Call to action") + cal_foot, cal_hdr, key="cal")
cal_page = cal_page.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
write("calendar", cal_page)

# =====================================================================================================
# VISION & MANDATE: a strong header, the Church Vision and Church Mandate,
# the essential beliefs, and the four statements of belief as open-and-close sections (plain
# <details>, no script). Same call-to-action footer as the Calendar. Everything is cells and floating tables.
# =====================================================================================================
def ctr(html): return f'<div style="text-align:center;">{html}</div>'
def mv_rule(w=64):
    return T(TR(f'<td height="3" bgcolor="{GOLD}" style="height:3px;font-size:0;line-height:0;background-color:{GOLD};">&nbsp;</td>'), width=str(w), style="margin:0 auto;", extra=' align="center"')
def mv_eyebrow(s, color=MAROON, fb=""):
    return ctr(txt(s, 14, color, "bold", extra="letter-spacing:0.16em;text-transform:uppercase;line-height:1.3;text-align:center;", fb=fb))
def mv_w(wide, narrow, min_w, thresh=760):
    """Width of a floating table: `wide` when the column is wider than `thresh` px, `narrow` when it is not (a phone). The first width and
    the minimum are the fallback for a browser or CMS that does not understand clamp()/calc()."""
    return f"width:{wide};min-width:{min_w}px;max-width:100%;width:clamp({wide},calc(({thresh}px - 100%) * 1000),{narrow});border-collapse:separate;"
def mv_fl(inner, wide, narrow, min_w, pad):
    return (f'<table role="presentation" align="left" width="{wide}" cellpadding="0" cellspacing="0" border="0" style="{mv_w(wide, narrow, min_w)}">'
            f'<tr><td valign="top" style="padding:{pad};">{inner}</td></tr></table>')
def mv_flow(inner, bg, border, height, width="33.333%", min_w=240, pad="32px 28px", gap=24, side=12):
    """Self-wrapping card (left-floating table). Three across on a wide column, stacked on a phone; the height is a minimum, so the cards of a row line up."""
    return (f'<table role="presentation" align="left" width="{width}" cellpadding="0" cellspacing="0" border="0" style="{mv_w(width, "100%", min_w)}">'
            f'<tr><td valign="top" height="{height + gap}" style="height:{height + gap}px;padding:0 {side}px {gap}px {side}px;">'
            + rounded(inner, bg, 16, pad, border) + "</td></tr></table>")

# 1. Introduction. The CMS adds the page title by itself, so there is no title here: just "Who We Are" and one line under it.
mv_head_inner = (mv_eyebrow("Who We Are", MAROON, fb=F("hero.eyebrow", upper=True)) + sp(16)
                 + ctr(txt("Why First Baptist exists, where God is leading us, and what we believe.", 27, MAROON, "normal", font=H,
                           extra="line-height:1.3;text-align:center;max-width:780px;margin:0 auto;", fb=F("hero.intro", long=True)))
                 + sp(26) + mv_rule())
mv_hero = sec(mv_head_inner, pad="8px 0 48px")

# 2. Church Vision (one vision in four parts, inside ONE card, led by "A Church that is...") and Church Mandate (the filled card)
def mv_part(words, key):
    inner = ctr(mv_rule(48) + sp(16) + h("h3", words, 22, MAROON, lh="1.3", fb=F(f"vision.part_{key}")))
    return mv_fl(inner, "25%", "100%", 150, "0 14px 28px 14px")
mv_vision_inner = (mv_eyebrow("Church Vision", MAROON, fb=F("church.vision_label", upper=True)) + sp(14)
                   + ctr(h("h2", "A Church that&nbsp;is&hellip;", 30, MAROON, lh="1.2", fb=F("church.vision_lead"))) + sp(32)
                   + '<div style="margin:0 -14px;">'
                   + mv_part("A recognized leader in prayer", "prayer") + mv_part("Embodying God&rsquo;s word", "word")
                   + mv_part("Driving social change", "change") + mv_part("Providing indispensable ministry to communities and families", "ministry")
                   + CLEAR + "</div>")
mv_mandate_inner = (mv_eyebrow("Church Mandate", GOLD, fb=F("church.mandate_label", upper=True)) + sp(14) + ctr(mv_rule(48)) + sp(18)
                    + ctr('<div style="max-width:760px;margin:0 auto;">' + h("h2", "Discipled people, serving people, into love relationship with Jesus&nbsp;Christ", 32, WHITE, lh="1.25", fb=F("church.mandate")) + "</div>"))
mv_glance_sec = sec(c("Church Vision: one card, one sentence in four parts (four across, stacked on phones)")
                    + rounded(mv_vision_inner, CREAM, 16, "44px 32px 16px 32px", f"border:1px solid {GOLD};")
                    + sp(24) + c("Church Mandate")
                    + rounded(mv_mandate_inner, MAROON, 16, "44px 40px"), pad="0 0 64px")

# 3. Essential beliefs: three statements as label + text rows, then the four statements of belief
def mv_belief(label, text, key):
    return (f'<div style="border-top:1px solid {GOLD};">'
            + mv_fl(h("h3", label, 26, MAROON, fb=F(f"belief.{key}_label")), "26%", "100%", 200, "28px 24px 12px 0")
            + mv_fl(txt(text, 18, DARK, extra="line-height:1.65;", fb=F(f"belief.{key}", long=True)), "74%", "100%", 280, "28px 0 28px 0") + CLEAR + "</div>")
def mv_detail(title, body, refs, key, opened=False, last=False):
    refs_html = f' <em style="color:{TGRAY};">({refs})</em>' if refs else ""
    summ = f'<summary{F(f"faith.{key}_title")} style="cursor:pointer;padding:20px 8px;font-family:{H};font-size:24px;line-height:1.25;color:{MAROON};">{title}</summary>'
    bd = f'<div style="padding:0 8px 28px 8px;font-family:{B};font-size:18px;line-height:1.7;color:{DARK};"><span{F(f"faith.{key}", long=True)}>{body}</span>{refs_html}</div>'
    return f'<details{" open" if opened else ""} style="border-top:1px solid {GOLD};{"border-bottom:1px solid " + GOLD + ";" if last else ""}">{summ}{bd}</details>'
mv_beliefs = sec(
    mv_eyebrow("What We Believe", MAROON, fb=F("beliefs.eyebrow", upper=True)) + sp(12)
    + ctr(h("h2", "Essential Beliefs", 44, MAROON, lh="1.1", fb=F("beliefs.title"))) + sp(20) + mv_rule() + sp(32)
    + '<div style="max-width:940px;margin:0 auto;">' + mv_belief("Scripture", "First Baptist Church accepts the scriptures of the Old and New Testaments (the Christian Bible) as the inspired truth of God&rsquo;s revelatory actions in human history and as the authoritative basis for its doctrine and practices.", "scripture")
    + mv_belief("Ordinances", "The ordinances of this church are Baptism and the Lord&rsquo;s Supper (Communion/Eucharist). Baptism shall be by immersion. The Lord&rsquo;s Supper is observed monthly or more often if the church so desires.", "ordinances")
    + mv_belief("Covenant", "First Baptist Church has adopted the following Covenant as a means by which its members may express their intent to accept the Lordship of Jesus the Christ in the life of the church and in the affairs and ministries of daily life and service.", "covenant")
    + sp(36) + ctr(h("h3", "The full statements", 28, MAROON, fb=F("faith.heading"))) + sp(8)
    + ctr(txt("Select a heading to read the statement.", 16, TGRAY, extra="text-align:center;", fb=F("faith.hint"))) + sp(20)
    + c("Four statements of belief: plain details/summary blocks, no script. Replace a statement by editing its text; keep the summary line as the heading.")
    + mv_detail("Scriptures", "We believe that the Holy Bible was written by divinely inspired individuals and is a perfect treasure of heavenly instruction; that it has God as its author, salvation for its end, and truth without any mixture of error for its matter; that it reveals the principles by which God will judge, and therefore is and shall remain to the end of the world, the true center of Christian union, and the supreme standard by which all human conduct, creeds, and opinions shall be tried.",
                "Proverbs 2:6; Matthew 4:1-4; John 1:1-5, 14; John 6:35; 2 Timothy 3:16; James 1:18, 2 Peter 1:20-21; 1 John 1:1", "scriptures", opened=True)
    + mv_detail("The Godhead", "We believe the Scriptures teach there is only one, living and true God, an infinite intelligent Spirit, whose name is &ldquo;<strong>YHWH</strong>&rdquo; (<em>Yahweh</em>), the Maker and Supreme ruler of heaven and earth; inexpressibly glorious in holiness and worthy of all possible honor, confidence, and love; that in the unity of the Godhead there are three, the Father, the Son, and the Holy Spirit; equal in every divine perfection, and executing distinct but harmonious offices in the great work of redemption.",
                "Matthew 3:16-17; Mark 12:29-30; John 10:25-31, 15:26-27; Galatians 5:22-26", "godhead")
    + mv_detail("The Fall of Man", "We believe the Scriptures teach that mankind was created in holiness, under the law of God; but by voluntary transgressions, fell from that holy and joyous state; in consequence of which all humans are sinners, and positively inclined to evil. We further believe that the salvation of sinners is wholly by grace, who through the Son of God (Jesus the Christ), by appointment of the Father, freely took on the sins of the world; and that Jesus honored the divine law by His personal obedience, and by His death made a full atonement for our sins, that having risen from the dead, he is enthroned in heaven and is in every way well qualified to be a suitable, compassionate, and all sufficient Savior of the world.",
                "Genesis 1:26-27; 3:1-7; Psalm 8:3-8; Matthew 10:21-23; Romans 8:28-30; 1 Corinthians 1:18-19; Ephesians 2:8-10; Titus 3:5-7; 1 Peter 1:2", "fall")
    + mv_detail("The World to Come", "We believe the Scriptures teach that the end of the present world is inevitable; that at the last day, Christ himself will descend from Heaven, and raise the dead from the grave for final judgment; that a solemn separation will then take place; that the wicked will be adjudged to endless separation from God, and the righteous to endless joy with the presence of God; and that this judgment will fix forever the final state of humanity, on principles of righteousness.",
                "Acts 1:11b; Titus 2:13; Revelation 22:20; Matthew 24:43-44; 1 Thessalonians 4:16-17; 2 Thessalonians 1:7b-9; 2 Corinthians 15:55-57; John 14:1-3; John 11:25-26; Matthew 25:31-33", "world", last=True) + "</div>",
    pad="0")

# 4. Call to action: same two-cell row as the Calendar (text and buttons centered; a script stacks them on phones)
mv_foot_text = (txt("Worship With Us", 14, GOLD, "bold", extra="letter-spacing:0.18em;text-transform:uppercase;line-height:1.3;", fb=F("cta.eyebrow")) + sp(10)
                + h("h2", "Come and see this faith lived out", 40, WHITE, lh="1.12", fb=F("cta.heading")) + sp(10)
                + txt("Join us for worship at 9:00 AM at 9258 Center Street, Manassas, with Sunday School at 11:00 AM. Can&rsquo;t be here? Worship with us live online.", 19, CREAM, extra="line-height:1.5;", fb=F("cta.text", long=True)))
mv_foot_btns = (cal_btn("Plan a Visit", PLAN_A_VISIT, GOLD, DARK, "cta.button", "cta.button_url") + sp(14)
                + cal_btn("Watch Live", YT_STREAMS, CREAM, DARK, "cta.button2", "cta.button2_url"))
mv_foot_inner = T(TR(TD(mv_foot_text, "width:66%;padding:0;", valign="middle", width="66%")
                     + TD(mv_foot_btns, "width:34%;padding:0 0 0 76px;", valign="middle", width="34%")), width="100%")
mv_foot = sec(sp(8) + c("Call to action: text and buttons are two cells of one row (centered); on phones a script stacks them") + rounded(mv_foot_inner, MAROON, 20, "56px 76px"), pad="96px 0 72px")

mv_hdr = f"""<!-- =====================================================================
  FBC VISION & MANDATE PAGE - CMS EMBED  (mockup 2)
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags). No pictures. The four statements of belief are plain details/summary blocks
  (they open and close with no script; if a CMS removes those tags the statements simply show as text).
  The wording is the church's current page word for word. Items to check are listed in the message that came with this mockup.

{PALETTE}
====================================================================== -->
"""
mv_page = page(c("SECTION 1: Introduction (the CMS adds the page title)") + mv_hero + c("SECTION 2: Church Vision and Church Mandate") + mv_glance_sec + c("SECTION 3: Essential beliefs and statements of belief") + mv_beliefs
               + c("SECTION 4: Call to action") + mv_foot + c("Script: stacks the call-to-action text and buttons on phones (optional; harmless if blocked)") + CTA_JS, mv_hdr, key="mission")
mv_page = mv_page.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
write("mission-vision", mv_page)

# =====================================================================================================
# HISTORICAL HIGHLIGHTS: the church's history, word for word, as an opening statement, the beginnings (with the church
# photo), the two building dates, a row for each pastor, Dr. Savage's era, and a closing band. No title (the CMS adds it),
# no script. Two-cell rows stack on phones because the site theme turns cells into blocks there.
# =====================================================================================================
HX_CHURCH_IMG = "https://fbcmanassas.org/files/fbcchurch.jpg"
HX_MURAL_IMG = "https://fbcmanassas.org/files/image-asset.jpg"

def hx_rule(w=64):
    """A short gold line. A div, not a table: the site stylesheet stretches every table to full width on smaller screens."""
    return f'<div style="width:{w}px;max-width:100%;height:3px;margin:0 auto;font-size:0;line-height:0;background-color:{GOLD};">&nbsp;</div>'
def hx_p(s, key, color=DARK, size=18, extra="", last=False):
    gap = "" if last else "padding-bottom:18px;"
    return f'<div style="margin:0;{gap}font-family:{B};font-size:{size}px;line-height:1.7;color:{color};{extra}"><span{F(key, long=True)}>{s}</span></div>'
def hx_heading(eyebrow_text, title, key):
    return (mv_eyebrow(eyebrow_text, MAROON, fb=F(f"{key}.eyebrow", upper=True)) + sp(10)
            + ctr(h("h2", title, 38, MAROON, lh="1.15", fb=F(f"{key}.heading"))) + sp(16) + hx_rule() + sp(36))
def hx_img(src, alt, key, max_w):
    return f'<img src="{src}" alt="{alt}" width="100%"{FI(key)} style="width:100%;max-width:{max_w}px;height:auto;margin:0;border-radius:16px;">'
def hx_gap(w, h_):
    """Space between two cells: a column beside them on a wide screen, a blank line when the cells stack."""
    return f'<td width="{w}" style="width:{w}px;padding:0;">{sp(h_)}</td>'
def hx_year(year, body, key):
    inner = (ctr(h("h3", year, 52, MAROON, lh="1.1", fb=F(f"{key}_year"))) + sp(12) + hx_rule(40) + sp(16)
             + hx_p(body, f"{key}_text", extra="text-align:center;", last=True))
    return (f'<td valign="top" width="48%" bgcolor="{CREAM}" style="width:48%;background-color:{CREAM};border:1px solid {GOLD};border-radius:16px;padding:32px 28px;">{inner}</td>')
def hx_pastor(name, years, body, extra_html="", last=False):
    who = h("h3", f'<span{F("name")}>{name}</span>', 23, MAROON, lh="1.3")
    if years:
        who += txt(f'<span{F("date")}>{years}</span>', 17, TGRAY, "bold", extra="padding-top:4px;letter-spacing:0.04em;")
    line = f"border-top:1px solid {GOLD};" + (f"border-bottom:1px solid {GOLD};" if last else "")
    return T(TR(TD(who, "width:28%;padding:24px 24px 0 0;", valign="top", width="28%")
                + TD(hx_p(body, "text", last=True) + extra_html, "width:72%;padding:22px 0 24px 0;", valign="top", width="72%")),
             style=line, extra=FITEM("pastors", fixed=True))

hx_open = sec(
    mv_eyebrow("Our Story", MAROON, fb=F("hero.eyebrow", upper=True)) + sp(18)
    + ctr(f'<div style="max-width:880px;margin:0 auto;font-family:{H};font-size:25px;font-size:clamp(19px,1.2vw + 14px,25px);line-height:1.55;color:{MAROON};text-align:center;"><span{F("hero.intro", long=True)}>'
          "It was a spiritual awakening in the needs of the African-American community that caused a few dedicated men and women to seek the Lord and establish a place of worship. Having just come out of slavery and realizing that it was divine providence that had led them to a new life, there was a burning desire to organize, so they sought the help of God."
          "</span></div>")
    + sp(30) + hx_rule(), pad="8px 0 64px")

hx_begin = sec(
    hx_heading("1872", "The Beginning", "begin")
    + T(TR(TD(hx_img(HX_CHURCH_IMG, "Black-and-white photograph of the white wooden First Baptist church building and its steeple", "begin.photo", 500),
              "width:40%;padding:0;text-align:center;", valign="top", width="40%", align="center")
           + hx_gap(40, 28)
           + TD(hx_p("The American Baptist Home Missionary Society became aware of the need in Manassas, Virginia for spiritual leadership. They sent a young missionary, Rev. Marshall Downing Williams, to organize and establish a place of worship and service in the area.", "begin.text_1")
                + hx_p("In July 1872, Rev. Marshall Downing Williams, assisted by the late Rev. S.W. Madden, met with local people Sister Dorinda Miles and her foster daughter, Lydia; Brother William Jackson, Brother Willis W. Alexander, Brother Jared Naylor, and Brother Frank Gaskins, on the Old School House yard. The First Baptist Church of Manassas grew from this meeting. The first service of this organized body was held on the second Sunday in October, 1872 (October 13, 1872). Rev. Marshall Downing Williams served faithfully until illness overcame him. He passed on May 17, 1924.", "begin.text_2", last=True),
                "width:56%;padding:0;", valign="top"))),
    pad="0 0 72px")

hx_home = sec(
    hx_heading("Building", "A Church Home", "home")
    + T(TR(hx_year("1879", "The first church site was built on the south side of Center Street between West and Grant Avenue with land donated by Isaac Baldwin. The building was dedicated on July 27, 1879.", "home.first")
           + hx_gap(24, 20)
           + hx_year("1905", "The present church site was secured in 1905 through a donation of $800 from Isaac Baldwin. The Church site was dedicated on July 29, 1905.", "home.present"))),
    pad="0 0 72px")

hx_pastors = sec(
    hx_heading("Shepherds of the Flock", "Our Pastors", "pastors")
    + hx_pastor("Rev. Marshall D. Williams", "Founding Pastor", "The American Baptist Home Missionary Society sent Rev. Marshall Downing Williams to Manassas as a young missionary, and in July 1872 he organized First Baptist Church, assisted by the late Rev. S.W. Madden. Rev. Williams served faithfully until illness overcame him. He passed on May 17, 1924.")
    + hx_pastor("Rev. Daniel Lomax", "Supply Pastor", "During the illness of Rev. Marshall D. Williams, Rev. Daniel Lomax acted as Supply Pastor and served the church until Rev. Erasmer Lewis was called as Pastor.")
    + hx_pastor("Rev. Erasmer Lewis", "", "Rev. Erasmer Lewis was called as Pastor after Rev. Daniel Lomax&rsquo;s service as Supply Pastor.")
    + hx_pastor("Rev. Arthur Harry Stewart Johnson", "", "Rev. Arthur Harry Stewart Johnson followed Rev. Lewis as Pastor.")
    + hx_pastor("Rev. Frank L. White", "1938", "Rev. Frank L. White came to First Baptist in 1938 as Pastor. The church&rsquo;s debt was paid in full and the mortgage burned.")
    + hx_pastor("Rev. Robert Benjamin Kirkland", "", "Succeeding Rev. White was Rev. Robert Benjamin Kirkland. Rev. Kirkland remained with First Baptist for several years as Pastor.")
    + hx_pastor("Rev. Albert E. Davis", "1949&ndash;1976", "Succeeding Rev. Kirkland was Rev. Albert E. Davis. Rev. Davis was installed as Pastor in 1949. Under Rev. Davis&rsquo; leadership, the church body grew in spirit and membership. Many improvements and additions were made, including the refurbishing of the church building. Rev. Davis retired as Pastor on August 8, 1976.",
                extra_html=sp(20) + hx_img(HX_MURAL_IMG, "Collage of two portraits above First Baptist church buildings", "pastors.photo", 560))
    + hx_pastor("Rev. Leroy Gilbert", "1978&ndash;1979", "On January 21, 1978, Rev. Leroy Gilbert was called to become First Baptist&rsquo;s next Pastor. Rev. Gilbert served until August 5, 1979.")
    + hx_pastor("Rev. Dr. Clark A. Houston", "1981&ndash;1989", "On January 5, 1981, Rev. Dr. Clark A. Houston was called as First Baptist&rsquo;s Pastor. Dr. Houston initiated the ground-breaking for the new sanctuary on May 18, 1989. Rev. Houston remained as pastor until October, 1989. The Church&rsquo;s present sanctuary was dedicated to the Glory of God and service to humanity on October 27, 1990. First Baptist is a part of the Walking Tour of Old Towne Manassas Historical Tourist Sites.")
    + hx_pastor("Rev. Gilbert H. Bradley, Jr.", "1990&ndash;2001", "Rev. Gilbert H. Bradley, Jr. was elected as First Baptist&rsquo;s next Pastor in November 1990. He became the church&rsquo;s first full-time pastor in January 1995. Rev. Bradley served as Pastor until February 4, 2001.")
    + hx_pastor("Rev. Dr. Keith A. Savage", "2002&ndash;Today", "On June 2, 2002, First Baptist Church Manassas called the Reverend Dr. Keith A. Savage as its 12th and current Pastor. He began to serve on August 1, 2002. Embracing a posture of Christ-centered humility, he affectionately and formally serves the congregation as <strong>Dr. Keith Savage, Senior Servant</strong>.", last=True),
    pad="0 0 72px")

hx_today_inner = (
    hx_heading("Under Dr. Savage&rsquo;s Leadership", "Moving the Kingdom Forward", "today")
    + '<div style="max-width:860px;margin:0 auto;">'
    + hx_p("Under Dr. Savage&rsquo;s visionary leadership, First Baptist Church has entered a transformative era of spiritual vitality and community impact. He cast the overarching theme, <em>&ldquo;Moving the Kingdom Forward through Faith,&rdquo;</em> anchored by the church&rsquo;s enduring Kingdom Mandate: <em>&ldquo;Discipled People, Serving People, Into a Love Relationship with Jesus Christ.&rdquo;</em> To guide the congregation&#39;s future, he established a bold Church Vision&mdash;to be <em>&ldquo;a recognized leader in prayer, embodying God&rsquo;s Word, driving social change, and providing indispensable ministry to communities and families&rdquo;</em>&mdash;and introduced an updated church logo reflecting this dynamic mission.", "today.text_1")
    + hx_p("Supported by a dedicated pastoral staff, Dr. Savage has cultivated a thriving culture of active discipleship. Today, First Baptist Church offers more than thirty-five distinct ministries, encouraging every member to partner in meaningful service&mdash;including theological enrichment through the newly established <strong>Center for Biblical Studies</strong>. Through these avenues, the church&rsquo;s missional and outreach footprint continues to expand locally, nationally, and internationally.", "today.text_2")
    + hx_p("Throughout Dr. Savage&rsquo;s tenure, God has richly blessed First Baptist Church with sustained growth across every dimension of church life&mdash;deepening its foundation in spiritual truth, biblical teaching, evangelism, financial stewardship, membership, and social justice advocacy.", "today.text_3", last=True)
    + "</div>")
hx_today = sec(rounded(hx_today_inner, CREAM, 16, "44px 32px", f"border:1px solid {GOLD};"), pad="0 0 24px")

hx_legacy_inner = (
    mv_eyebrow("The Legacy Continues", GOLD, fb=F("legacy.eyebrow", upper=True)) + sp(16) + hx_rule(48) + sp(22)
    + ctr(f'<div style="max-width:860px;margin:0 auto;font-family:{H};font-size:23px;font-size:clamp(18px,1vw + 14px,23px);line-height:1.6;color:{WHITE};text-align:center;"><span{F("legacy.text", long=True)}>'
          "More than 150 years have passed since that historic summer day in July 1872, when Rev. Marshall D. Williams and a small band of faithful believers gathered to organize First Baptist Church of Manassas. Standing on their legacy, the First Baptist family remains steadfastly committed to growing in the grace, knowledge, and mission of our Lord and Savior Jesus Christ&mdash;living out our call as <em>&ldquo;Discipled People, Serving People, Into a Love Relationship with Jesus Christ.&rdquo;</em>"
          "</span></div>"))
hx_legacy = sec(rounded(hx_legacy_inner, MAROON, 20, "52px 40px"), pad="0 0 72px")

hx_hdr = f"""<!-- =====================================================================
  FBC HISTORICAL HIGHLIGHTS PAGE - CMS EMBED
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags, no script). The CMS adds the page title by itself.
  The history is the church's current page word for word.

{PALETTE}
====================================================================== -->
"""
hx_page = page(c("SECTION 1: Opening statement") + hx_open + c("SECTION 2: The beginning (church photo)") + hx_begin
               + c("SECTION 3: The two church sites") + hx_home + c("SECTION 4: Pastors, one row each") + hx_pastors
               + c("SECTION 5: Under Dr. Savage's leadership") + hx_today + c("SECTION 6: Closing band") + hx_legacy, hx_hdr, key="history")
hx_page = hx_page.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
write("historical-highlights", hx_page)

# =====================================================================================================
# CHURCH COVENANT: the church's covenant, word for word: what it is, the four commitments as cards, the pledge in a
# burgundy band, then one row for each "we engage" paragraph. Same building blocks as Historical Highlights (hx_*).
# =====================================================================================================
def cv_card(title, body, key):
    inner = (ctr(h("h3", title, 27, MAROON, lh="1.2", fb=F(f"commit.{key}_title"))) + sp(12) + hx_rule(40) + sp(14)
             + hx_p(body, f"commit.{key}_text", extra="text-align:center;", last=True))
    return (f'<td valign="top" width="48%" bgcolor="{CREAM}" style="width:48%;background-color:{CREAM};border:1px solid {GOLD};border-radius:16px;padding:30px 28px;">{inner}</td>')
def cv_pair(a, b):
    return T(TR(cv_card(*a) + hx_gap(24, 20) + cv_card(*b)))
def cv_row(label, body, key, last=False):
    line = f"border-top:1px solid {GOLD};" + (f"border-bottom:1px solid {GOLD};" if last else "")
    return T(TR(TD(h("h3", label, 25, MAROON, lh="1.3", fb=F(f"engage.{key}_title")), "width:26%;padding:28px 28px 0 0;", valign="top", width="26%")
                + TD(hx_p(body, f"engage.{key}_text", last=True), "width:74%;padding:26px 0 28px 0;", valign="top", width="74%")), style=line)

cv_open = sec(
    mv_eyebrow("Our Covenant", MAROON, fb=F("hero.eyebrow", upper=True)) + sp(18)
    + ctr(f'<div style="max-width:880px;margin:0 auto;font-family:{H};font-size:25px;font-size:clamp(19px,1.2vw + 14px,25px);line-height:1.55;color:{MAROON};text-align:center;"><span{F("hero.intro", long=True)}>'
          "The church covenant is a voluntary agreement by the members of our congregation whereby we commit to conduct our lives in such a way as to glorify the Lord God and promote the ongoing ministry of the church of Jesus Christ. The covenant outlines the obligations and Christian character of church unity and family."
          "</span></div>")
    + sp(30) + hx_rule(), pad="8px 0 64px")

cv_commit = sec(
    hx_heading("Church Unity and Family", "Our Commitments", "commit")
    + cv_pair(("Personal Purity", "To bring to the church a submitted spirit filled self.", "purity"),
              ("Relational Integrity", "We are to pursue faithful and loving relationships among family, friends, co-workers, neighbors and particularly among the body of Christ.", "relations"))
    + sp(20)
    + cv_pair(("Organizational Loyalty", "To contribute to the local church body with your time, talents, and treasures, as well as be receptive to follow the pastor and other leadership God has established.", "loyalty"),
              ("Interpersonal Maturity", "We are to seek to serve much more than we are to be served.", "maturity")),
    pad="0 0 72px")

cv_pledge_inner = (
    mv_eyebrow("We Enter Into Covenant", GOLD, fb=F("pledge.eyebrow", upper=True)) + sp(16) + hx_rule(48) + sp(22)
    + ctr(f'<div style="max-width:860px;margin:0 auto;font-family:{H};font-size:24px;font-size:clamp(18px,1.1vw + 14px,24px);line-height:1.6;color:{WHITE};text-align:center;"><span{F("pledge.text", long=True)}>'
          "HAVING been led, as we believe, by the Spirit of God to receive the Lord Jesus Christ as our Savior; and on the profession of our faith, having been baptized in the name of the Father, and of the Son, and of the Holy Spirit, we do now in the presence of God, angels and this assembly, most solemnly and joyfully enter into covenant with one another, as one body in Christ."
          "</span></div>"))
cv_pledge = sec(rounded(cv_pledge_inner, MAROON, 20, "52px 40px"), pad="0 0 56px")

cv_engage = sec(
    cv_row("In Our Church", "We engage, therefore, by the aid of the Holy Spirit, to walk together in Christian love; to strive for the advancement of this church in knowledge and holiness; to give it a place in our affections, prayers and services above every organization of human origin; to sustain its worship, ordinances, discipline and doctrine; to contribute cheerfully and regularly, as God has prospered us, towards its expenses, for the support of a faithful and evangelical ministry among us, the relief of the poor and the spread of the Gospel throughout the world. In case of difference of opinion in the church, we will strive to avoid a contentious spirit, and if we cannot unanimously agree, we will cheerfully recognize the right of the majority to govern.", "church")
    + cv_row("In Our Daily Lives", "We further engage to maintain family and secret devotion; to study diligently the word of God; to religiously educate our children; to seek the salvation of our kindred and acquaintance; to walk circumspectly in the world; to be kind and just to those in our employ, and faithful in the service we promise others; endeavoring in the purity of heart and goodwill towards all men to exemplify and commend our holy faith.", "daily")
    + cv_row("With One Another", "We further engage to watch over, to pray for, to exhort and stir up each other unto every good word and work; to guard each other&rsquo;s reputation, not needlessly exposing the infirmities of others; to participate in each other&rsquo;s joys, and with tender sympathy bear one another&rsquo;s burdens and sorrows; to cultivate Christian courtesy; to be slow to give or take offense, but always ready for reconciliation, being mindful of the rules of the Savior in the eighteenth chapter of Matthew, to secure it without delay; and through life, amid evil report, and good report, to seek to live to the glory of God, who hath called us out of darkness, and into his marvelous light.", "another")
    + cv_row("When We Move", "When we remove from this place, we engage as soon as possible to unite with some other church where we can carry out the spirit of this covenant and the principles of God&rsquo;s word.", "move", last=True),
    pad="0 0 72px")

cv_hdr = f"""<!-- =====================================================================
  FBC CHURCH COVENANT PAGE - CMS EMBED
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags, no script, no pictures). The CMS adds the page title by itself.
  The covenant is the church's current page word for word.

{PALETTE}
====================================================================== -->
"""
cv_page = page(c("SECTION 1: What the covenant is") + cv_open + c("SECTION 2: The four commitments (two rows of two cards)") + cv_commit
               + c("SECTION 3: The pledge") + cv_pledge + c("SECTION 4: What we engage to do, one row each") + cv_engage, cv_hdr, key="covenant")
cv_page = cv_page.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
write("church-covenant", cv_page)

# =====================================================================================================
# TIMES & LOCATION: the weekly schedule (Sunday service in a burgundy band, the three classes as cards), the address and
# office hours, then the site's own [map] shortcode. The shortcode sits AFTER the page table on purpose: its map and
# "Get directions" form are drawn by the site and run the full width, exactly as on the old page.
# =====================================================================================================
def tl_sub(title, key):
    return ctr(h("h3", title, 30, MAROON, lh="1.2", fb=F(f"{key}.heading"))) + sp(12) + hx_rule(48) + sp(28)
def tl_card(inner, width):
    return (f'<td valign="top" width="{width}" bgcolor="{CREAM}" style="width:{width};background-color:{CREAM};border:1px solid {GOLD};border-radius:16px;padding:28px 22px;">{inner}</td>')
def tl_class(time, name, note, key):
    inner = (ctr(h("h4", f'<span{F(f"classes.{key}_time")}>{time}</span>', 34, MAROON, lh="1.15")) + sp(12) + hx_rule(40) + sp(14)
             + txt(f'<span{F(f"classes.{key}_name")}>{name}</span>', 19, MAROON, "bold", extra="line-height:1.4;text-align:center;"))
    if note:
        inner += txt(f'<span{F(f"classes.{key}_note")}>{note}</span>', 16, TGRAY, extra="line-height:1.5;text-align:center;padding-top:8px;")
    return tl_card(inner, "31%")
def tl_place(label, icon, value, key):
    inner = (txt(f'<span class="{icon}"{F(f"location.{key}_label")}>{label}</span>', 15, MAROON, "bold", extra="letter-spacing:0.14em;text-transform:uppercase;line-height:1.4;text-align:center;")
             + sp(10) + txt(f'<span{F(f"location.{key}")}>{value}</span>', 20, DARK, extra="line-height:1.5;text-align:center;"))
    return tl_card(inner, "48%")

tl_open = sec(
    mv_eyebrow("Join Us", MAROON, fb=F("hero.eyebrow", upper=True)) + sp(10)
    + ctr(h("h2", "Weekly Schedule", 40, MAROON, lh="1.15", fb=F("hero.title"))) + sp(16) + hx_rule() + sp(24)
    + ctr(f'<div style="max-width:780px;margin:0 auto;font-family:{B};font-size:20px;line-height:1.7;color:{DARK};text-align:center;"><span{F("hero.intro", long=True)}>'
          "Coming together as a local, Gospel-centered community is instrumental in seeing the love of Jesus proclaimed through our city and to our neighbors. You will meet joy-filled, loving people and have the opportunity to learn more about who we are."
          "</span></div>"), pad="8px 0 56px")

tl_sunday_inner = (
    ctr(h("h3", "Sunday Services", 26, GOLD, lh="1.2", fb=F("sunday.heading"))) + sp(14) + hx_rule(48) + sp(20)
    + txt(f'<span{F("sunday.name")}>Sunday Service</span>', 20, CREAM, "bold", extra="letter-spacing:0.04em;line-height:1.4;text-align:center;")
    + sp(6) + ctr(h("h4", f'<span{F("sunday.time")}>9:00 AM</span>', 56, WHITE, lh="1.1")))
tl_sunday = sec(rounded(tl_sunday_inner, MAROON, 20, "40px 32px"), pad="0 0 56px")

tl_classes = sec(
    tl_sub("Classes", "classes")
    + T(TR(tl_class("11:00 AM", "Sunday School", "Every Sunday", "school") + hx_gap(24, 20)
           + tl_class("7:00 PM", "Wednesday Virtual Bible Study", "Every Wednesday", "wednesday") + hx_gap(24, 20)
           + tl_class("7:30 PM", "Thursday IGNITE Virtual Bible Study", "Every Thursday (Young Adult Bible Study)", "thursday"))),
    pad="0 0 72px")

tl_location = sec(
    f'<div style="border-top:1px solid {GOLD};">' + sp(56) + "</div>"
    + ctr(f'<h2 id="location"{F("location.heading")} style="margin:0;padding:0;font-family:{H};font-size:40px;font-weight:normal;line-height:1.15;color:{MAROON};">Our Location</h2>')
    + sp(16) + hx_rule() + sp(32)
    + T(TR(tl_place("Address", "icon-home", "9258 Center Street, Manassas, VA 20110", "address") + hx_gap(24, 20)
           + tl_place("Office Hours", "icon-clock", "Monday - Friday, 8:30am to 5:30pm", "hours"))),
    pad="0 0 24px")

tl_hdr = f"""<!-- =====================================================================
  FBC TIMES & LOCATION PAGE - CMS EMBED
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags, no script). The CMS adds the page title by itself.
  Keep the [map] line at the very end: the site turns it into the map and the "Get directions" form.

{PALETTE}
====================================================================== -->
"""
tl_page = page(c("SECTION 1: Weekly schedule") + tl_open + c("SECTION 2: Sunday service") + tl_sunday + c("SECTION 3: Classes") + tl_classes
               + c("SECTION 4: Location (address and office hours)") + tl_location, tl_hdr, key="times")
tl_page = tl_page.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
write("times-location", tl_page + "\n[map]")

# =====================================================================================================
# WHAT TO EXPECT: welcome, Sunday mornings beside a sanctuary photo, common questions as rows, two photo collages,
# who we are, how to get connected, and a burgundy "Questions?" band. The old page's parallax [background] shortcode is
# replaced by the same photo shown as a picture; its [form] shortcode is kept after the table.
# =====================================================================================================
WE_SERVICE_IMG = "https://fbcmanassas.org/wp-content/uploads/welcome1-1.jpg"
WE_LIFE_IMG_1 = "https://fbcmanassas.org/files/welcome-1.jpg"
WE_LIFE_IMG_2 = "https://fbcmanassas.org/files/welcome2.jpg"
WE_FORM = '[form id="1" name="Contact Form" ]'

def we_button(label, href, key):
    """A pill link. It is a plain inline link with padding: the site stylesheet stretches button tables to full width."""
    return (f'<div style="margin:0;text-align:center;line-height:52px;"><a href="{href}"{F(key)}{FH(key + "_url")} style="padding:14px 34px;background-color:{GOLD};'
            f'border:0;border-radius:999px;font-family:{B};font-size:17px;font-weight:bold;color:{DARK};text-decoration:none;">{label}</a></div>')
def we_title(title, key, color=MAROON, size=38):
    return ctr(h("h2", title, size, color, lh="1.15", fb=F(f"{key}.heading"))) + sp(16) + hx_rule()
def we_text(s, key, color=DARK, size=19, width=840, last=True):
    gap = "" if last else "padding-bottom:18px;"
    return (f'<div style="max-width:{width}px;margin:0 auto;{gap}font-family:{B};font-size:{size}px;line-height:1.7;color:{color};text-align:center;">'
            f'<span{F(key, long=True)}>{s}</span></div>')
def we_question(q, a, key, last=False):
    line = f"border-top:1px solid {GOLD};" + (f"border-bottom:1px solid {GOLD};" if last else "")
    return T(TR(TD(h("h3", q, 24, MAROON, lh="1.3", fb=F(f"faq.{key}_question")), "width:30%;padding:28px 28px 0 0;", valign="top", width="30%")
                + TD(hx_p(a, f"faq.{key}_answer", last=True), "width:70%;padding:26px 0 28px 0;", valign="top", width="70%")), style=line)

we_open = sec(
    ctr(f'<h2{F("hero.title")} style="max-width:860px;margin:0 auto;padding:0;font-family:{H};font-size:36px;font-size:clamp(26px,2vw + 16px,36px);font-weight:normal;line-height:1.3;color:{MAROON};">'
        "Discipled People, Serving People, Into a Love Relationship With Jesus Christ!</h2>")
    + sp(20) + hx_rule() + sp(24)
    + we_text("Walking into a new church for the first time can feel intimidating. Wherever you are in life, whether you are just starting to explore Christianity or have followed Jesus for years, we are glad you are here. Our hope for everyone who visits FBC Manassas is that you find a welcoming space to worship God and build real friendships.", "hero.intro"),
    pad="8px 0 56px")

we_sunday_inner = (
    ctr(h("h2", "Sunday Mornings", 36, WHITE, lh="1.15", fb=F("mornings.heading"))) + sp(16) + hx_rule() + sp(22)
    + we_text("Join us for worship on Sundays at <strong>9:00 a.m.</strong> Services begin on time and usually wrap up around <strong>11:00 a.m.</strong>", "mornings.text_1", color=WHITE, last=False)
    + we_text("Come just as you are. Whether you wear a suit or jeans, you will fit right in. We care far more about who you are than what you wear.", "mornings.text_2", color=CREAM)
    + sp(26) + we_button("Get Directions", "/times#location", "mornings.button"))
we_sunday = sec(
    hx_img(WE_SERVICE_IMG, "Sunday worship in the First Baptist sanctuary, seen from the pews", "mornings.photo", 1040)
    + sp(20) + rounded(we_sunday_inner, MAROON, 20, "44px 32px"), pad="0 0 72px")

we_faq = sec(
    we_title("Common Questions", "faq") + sp(24)
    + we_text("From the moment you pull in, you will be greeted by people genuinely glad to see you. Our services open with live musical worship, followed by practical, Bible-centered teaching designed to help you understand Scripture and apply it to everyday life in a relaxed, welcoming setting.", "faq.intro") + sp(36)
    + we_question("What is our worship like?", "We see worship as more than a Sunday song; it is a way of life honoring God. Our gatherings combine music, warm fellowship, and clear, Bible-based messages that help you grow in faith and love for God and your neighbors.", "worship")
    + we_question("Will I be asked to give an offering?", "We include an offering during the service, though guests are never obligated to give. Regular giving helps fund our ministries, local outreach, emergency assistance, and global missions. If you sense God leading you to partner with what He is doing through FBC Manassas, we welcome your support.", "offering")
    + we_question("As a guest, will I have to say anything or be singled out?", "Never. We will not put you on the spot or require you to speak. If you want to be recognized, we offer a brief moment to stand and receive a welcome card.", "guest", last=True),
    pad="0 0 64px")

we_who = sec(
    hx_img(WE_LIFE_IMG_1, "Collage of church family moments at First Baptist", "who.photo", 1040) + sp(56)
    + we_title("Who We Are", "who") + sp(24)
    + we_text("First Baptist Church is a vibrant, multi-generational church family drawing people from across Northern Virginia. Rooted in the Holy Spirit and God&#39;s Word, we strive to be an active, caring neighbor, serving our local community and the wider world through compassion, truth, justice, and genuine fellowship.", "who.text"),
    pad="0 0 64px")

we_connect_inner = (
    we_title("How to Get Connected", "connect") + sp(24)
    + we_text("Curious about FBC Manassas or ready to become a member? Our <strong>New Members</strong> classes walk you through what we believe and how you can get involved. Every new member is also paired with a <strong>First Friend</strong>, a personal guide to help you meet people, find ministries that fit your gifts, and feel at home. You can also set up a conversation with our Senior Servant or pastoral team to learn more about how we are moving forward in faith.", "connect.text"))
we_connect = sec(
    rounded(we_connect_inner, CREAM, 16, "44px 32px", f"border:1px solid {GOLD};")
    + sp(20) + hx_img(WE_LIFE_IMG_2, "Collage of church members and children at First Baptist gatherings", "connect.photo", 1040),
    pad="0 0 56px")

we_contact_inner = (
    we_title("Questions?", "contact", color=WHITE, size=36) + sp(22)
    + we_text("Have any questions? Feel free to contact us here:", "contact.text", color=CREAM)
    + sp(24) + we_button("Contact Us", "https://fbcmanassas.org/other/contact/", "contact.button"))
we_contact = sec(rounded(we_contact_inner, MAROON, 20, "44px 32px"), pad="0 0 40px")

we_hdr = f"""<!-- =====================================================================
  FBC WHAT TO EXPECT PAGE - CMS EMBED
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  Inline CSS + tables only (no <style> tags, no script). The CMS adds the page title by itself.
  The last line is the old page's contact-form shortcode.

{PALETTE}
====================================================================== -->
"""
we_page = page(c("SECTION 1: Welcome") + we_open + c("SECTION 2: Sunday mornings (photo and details)") + we_sunday
               + c("SECTION 3: Common questions") + we_faq + c("SECTION 4: Photo collage and Who We Are") + we_who
               + c("SECTION 5: How to get connected, and second collage") + we_connect + c("SECTION 6: Questions?") + we_contact, we_hdr, key="expect")
we_page = we_page.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
write("what-to-expect", we_page + "\n" + WE_FORM)

# =====================================================================================================
# SERMONS + PASTOR'S PEN, combined. Two versions of one page, sharing the same weeks:
#   fbc-sermons-pen-embed*      "The Library": pen-logo header and a scrolling reading box, styled after the Pastor's Pen page
#   fbc-sermons-pen-v1-embed*   "Pick a Sunday": centred title, then the video and the Pen at full length
# Each week is one table marked data-week holding that Sunday's video (data-week-video) and Pen (data-week-pen). The list of
# Sundays is built by SP_JS from the data-date, data-title and data-who of those tables. Without the script every week
# simply stacks, newest first. Weeks come from pens_html/library/ (weeks.json + one Pen file per date); after the page is
# in the CMS, new Sundays are added with the FBC Page Editor.
# =====================================================================================================
import html as _html
import json as _json
SP_LOGO = "https://fbcmanassas.org/wp-content/uploads/PastorsPenLogo.jpg"
SP_WEEKS = _json.load(open(R + "pens_html/library/weeks.json", encoding="utf-8"))   # newest first
SP_MORE = [("Special Service", "Christmas Celebration", "December 20, 2026", "5dkX2G5ouQE"), ("Sunday Worship", "2nd Sunday", "August 9, 2026", "aBZsYrddV60"),
           ("Sunday Worship", "1st Sunday", "August 2, 2026", "AsYTyVtmiL8")]

# Where the message begins in each service, in seconds (the call to the scripture reading). Weekly ones are in weeks.json;
# these are the "More messages" services. The Christmas Celebration is a music programme, so it starts at the beginning.
SP_STARTS = dict({w["video"]: w["start"] for w in SP_WEEKS if w.get("start")}, aBZsYrddV60=2796, AsYTyVtmiL8=4455)

def sp_timed_links(pen):
    """The Watch link inside a Pen starts at the message too."""
    return re.sub(r'(href="https://www\.youtube\.com/watch\?v=)([\w-]{11})(")',
                  lambda m: m[1] + m[2] + (f"&amp;t={SP_STARTS[m[2]]}s" if m[2] in SP_STARTS else "") + m[3], pen)

def sp_video(vid_id, title, radius=16, start=None):
    qs = f"?start={start}" if start else ""
    return (f'<iframe width="979" height="551" loading="lazy" src="https://www.youtube.com/embed/{vid_id}{qs}" title="{title}"{FV("video")} frameborder="0" '
            'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
            f'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen style="display:block;width:100%;height:auto;aspect-ratio:16/9;border:0;border-radius:{radius}px;"></iframe>')
def sp_watch(vid_id, start=None):
    """For a service YouTube will not play inside another page: a button that opens it on YouTube."""
    at = f"&amp;t={start}s" if start else ""
    return (f'<div style="margin:0;padding:14px 0;text-align:center;"><a href="https://www.youtube.com/watch?v={vid_id}{at}" style="display:inline-block;padding:12px 28px;background-color:{GOLD};'
            f'border-radius:999px;font-family:{B};font-size:17px;font-weight:bold;color:{DARK};text-decoration:none;">Watch this service on YouTube</a></div>')
def sp_week(w, library, pen=None):
    key, date, title, who = w["date"], _html.escape(w["line"]), _html.escape(w["title"]), _html.escape(w["who"])
    pen = pen or open(R + f"pens_html/library/Pen_{key}.html", encoding="utf-8").read().strip()
    pen, st = sp_timed_links(pen), w.get("start")
    video = "" if not w["video"] else (sp_watch(w["video"], st) if w["link"] else sp_video(w["video"], title, 12 if library else 16, st))
    if library:
        inner = (f'<div data-week-video="1" style="margin:0;padding:12px;">{video}</div>'
                 f'<div data-week-pen="1" style="margin:0;">{pen}</div>')
    else:
        label = eyebrow("Watch the message", MAROON, 14) + sp(10) if video else ""
        inner = (f'<div data-week-video="1" style="margin:0;padding:0 0 28px 0;">{label}{video}</div>'
                 + eyebrow("Read the Pastor’s Pen", MAROON, 14) + sp(10)
                 + f'<div data-week-pen="1" style="margin:0;border:1px solid {GOLD};background-color:{WHITE};">{pen}</div>')
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" data-week="{key}" data-date="{date}" data-title="{title}" data-who="{who}"{FITEM("weeks")} '
            f'style="width:100%;border-collapse:separate;margin:0;"><tr><td valign="top" style="padding:0;">{inner}</td></tr></table>')
def sp_weeks_html(library):
    return "".join(f"<!-- WEEK START -->\n{sp_week(w, library)}\n<!-- WEEK END -->\n" for w in SP_WEEKS)
def sp_card(tag, title, date, vid_id):
    inner = (sp_video(vid_id, f"{title}, {date}", 12, SP_STARTS.get(vid_id)) + sp(12) + eyebrow(tag, MAROON, 13, fb=F("tag", upper=True)) + sp(6)
             + txt(title, 22, MAROON, "600", H, "line-height:1.2;", fb=F("title")) + sp(4) + txt(date, 15, TGRAY, extra="line-height:1.4;", fb=F("date")))
    return card_width(nomargin(flow_card(inner, pad=16, height=330, gap=16, eq=True, min_w=260, item=FITEM("message"))))

SP_JS = r"""<script>
(function () {
  // Sermons and Pastor's Pen. No angle brackets, ampersands, backslashes or empty lines, so the CMS cannot damage it.
  var weeks = document.querySelectorAll('table[data-week]');
  var list = document.getElementById('fbcWeekList');
  var box = document.getElementById('fbcWeekBox');
  var side = document.getElementById('fbcWeekSide');
  var sideCell = document.getElementById('fbcWeekSideCell');
  var mainCell = document.getElementById('fbcWeekMainCell');
  var textCell = document.getElementById('fbcHeadText');
  var logoCell = document.getElementById('fbcHeadLogo');
  if (!list) { return; }
  if (!weeks.length) { return; }
  var entries = [];
  var current = -1;
  function each(items, fn) { Array.prototype.forEach.call(items, fn); }
  function line(text, css) {
    var d = document.createElement('div');
    d.style.cssText = css;
    d.textContent = text;
    return d;
  }
  function paint(e, on) {
    e.a.style.backgroundColor = on ? '#6B1735' : '#ffffff';
    e.a.style.borderColor = on ? '#6B1735' : '#C9A55C';
    e.d.style.color = on ? '#E3C78F' : '#666666';
    e.t.style.color = on ? '#ffffff' : '#6B1735';
    e.p.style.color = on ? '#F7F3EC' : '#666666';
  }
  function show(i) {
    if (current !== -1) {
      if (current !== i) {
        each(weeks[current].querySelectorAll('iframe'), function (f) { f.src = f.getAttribute('src'); });
      }
    }
    current = i;
    each(weeks, function (w, j) { w.style.display = (j === i) ? '' : 'none'; });
    each(entries, function (e, j) { paint(e, j === i); });
    if (box) { box.scrollTop = 0; }
  }
  list.textContent = '';
  var start = 0;
  each(weeks, function (w, j) {
    var a = document.createElement('a');
    a.setAttribute('href', '#week-' + w.getAttribute('data-week'));
    a.setAttribute('data-week-idx', String(j));
    a.style.cssText = 'display:block;text-decoration:none;margin:0 0 10px 0;padding:12px 14px;border:1px solid #C9A55C;border-radius:12px;background-color:#ffffff;';
    var d = line(w.getAttribute('data-date'), 'font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.4;');
    var t = line(w.getAttribute('data-title'), 'font-family:Arial,Helvetica,sans-serif;font-size:17px;font-weight:bold;line-height:1.3;');
    var p = line(w.getAttribute('data-who'), 'font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.4;');
    a.appendChild(d); a.appendChild(t); a.appendChild(p);
    list.appendChild(a);
    entries.push({ a: a, d: d, t: t, p: p });
    if (window.location.hash === '#week-' + w.getAttribute('data-week')) { start = j; }
  });
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest ? ev.target.closest('a[data-week-idx]') : null;
    if (!a) { return; }
    ev.preventDefault();
    ev.stopPropagation();
    show(parseInt(a.getAttribute('data-week-idx'), 10));
    if (window.history.replaceState) { window.history.replaceState(null, '', a.getAttribute('href')); }
    var target = box ? box : mainCell;
    var r = target.getBoundingClientRect();
    if (Math.sign(r.top - 120) === -1) { window.scrollTo({ top: window.pageYOffset + r.top - 120, behavior: 'smooth' }); }
  }, true);
  function order(first, second) {
    var row = first.parentNode;
    if (row.firstElementChild !== first) { row.insertBefore(first, second); }
  }
  function place() {
    // Pick a Sunday version only: keeps the list beside you as you read. (CSS sticky does not work under this site theme.)
    if (box) { return; }
    if (!side) { return; }
    var move = 0;
    if (!window.matchMedia('(max-width: 880px)').matches) {
      var room = sideCell.offsetHeight - side.offsetHeight;
      move = Math.max(0, Math.min(room, 120 - sideCell.getBoundingClientRect().top));
    }
    side.style.position = 'relative';
    side.style.top = move + 'px';
  }
  function fit() {
    // On phones the cells stack. The list is first in the code (left, or on top on phones); the logo goes above the title.
    var phone = window.matchMedia('(max-width: 880px)').matches;
    if (logoCell) {
      if (phone) { order(logoCell, textCell); } else { order(textCell, logoCell); }
    }
    // The reading box scrolls, like the Pastor's Pen page. Set here because some editors drop overflow from inline styles.
    if (box) {
      box.style.maxHeight = phone ? '' : '760px';
      box.style.overflowY = phone ? '' : 'auto';
    }
    list.style.maxHeight = phone ? '270px' : (box ? '640px' : '70vh');
    list.style.overflow = 'auto';
    sideCell.style.padding = phone ? '0 0 24px 0' : '0 24px 0 0';
    place();
  }
  show(start);
  fit();
  if (start) { list.scrollTop = entries[start].a.getBoundingClientRect().top - list.getBoundingClientRect().top; }
  window.addEventListener('resize', fit);
  document.addEventListener('scroll', place, true);
})();
</script>"""

def sp_columns(side, main, side_w, main_w, pad):
    return sec(T(TR(f'<td id="fbcWeekSideCell" valign="top" width="{side_w}%" style="width:{side_w}%;padding:0 24px 0 0;">{side}</td>'
                    f'<td id="fbcWeekMainCell" valign="top" width="{main_w}%" style="width:{main_w}%;padding:0;">{main}</td>'))
               + c("Script: builds the list of Sundays and shows the chosen one") + SP_JS, pad=pad)
sp_more = sec(nopad(
    we_title("More messages", "msgs", size=34) + sp(12) + we_text("Special and earlier services.", "msgs.intro") + sp(28)
    + flow([sp_card(*m) for m in SP_MORE], "message")) + c("Script: equal card heights") + EQ_JS + c("Script: cover photos on videos (only acts on a video that has one)") + VC_JS, pad="0 0 40px")
def sp_finish(name, doc):
    doc = doc.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
    write(name, doc)
def sp_header(title):
    return f"""<!-- =====================================================================
  FBC SERMONS + PASTOR'S PEN, COMBINED ({title})
  HOW TO USE: switch the CMS block to Source/HTML view and paste everything below.
  EACH SUNDAY: open tools/dashboard.html (FBC Page Editor), load this page, add the new Pen file under "Sundays",
  then copy the updated HTML back into the CMS.

{PALETTE}
====================================================================== -->
"""

# ---- Version 1 of 2: "The Library" ----
sp_head_text = (eyebrow("Weekly Word", MAROON, 15, "0.16em", fb=F("hero.eyebrow", upper=True)) + sp(20)
                + f'<h2{F("hero.title")} style="margin:0;padding:0;font-family:{H};font-size:56px;font-size:clamp(38px,3vw + 20px,56px);font-weight:normal;line-height:1.08;color:{MAROON};">Sermons &amp; The Pastor&rsquo;s Pen</h2>' + sp(20)
                + txt("A weekly word from Pastor Savage. Every Sunday, preached and written down, so the Word goes home with you.", 21, TGRAY, extra="line-height:1.5;", fb=F("hero.intro", long=True)))
sp_logo = (f'<img src="{SP_LOGO}"{FI("hero.logo")} alt="The Pastor&rsquo;s Pen" width="100%" style="width:100%;max-width:370px;height:auto;margin:0;border:0;">')
sp_head = sec(T(TR(f'<td id="fbcHeadText" valign="middle" width="55%" style="width:55%;padding:0;">{sp_head_text}</td>'
                   f'<td id="fbcHeadLogo" valign="middle" align="center" width="45%" style="width:45%;padding:0 0 24px 24px;text-align:center;">{sp_logo}</td>')), pad="0 0 24px")
sp_side = (txt("The Library &nbsp;&middot;&nbsp; Rolling 12 Months", 13, GOLD, "bold", extra="letter-spacing:0.14em;text-transform:uppercase;", fb=F("lib.label")) + sp(10)
           + f'<div id="fbcWeekList" style="font-family:{B};font-size:15px;color:{TGRAY};">Scroll down to read earlier Sundays.</div>' + sp(10)
           + txt("Archive: 2026 &nbsp;&middot;&nbsp; Older years move here each year.", 14, TGRAY, extra="line-height:1.5;", fb=F("lib.archive")))
sp_pick = sp_columns(sp_side, f'<div id="fbcWeekBox" style="border:1px solid {GOLD};background-color:{WHITE};">{sp_weeks_html(True)}</div>', 38, 62, "0 0 56px")
sp_foot_text = (txt("Worship With Us", 14, GOLD, "bold", extra="letter-spacing:0.18em;text-transform:uppercase;line-height:1.3;", fb=F("cta.eyebrow")) + sp(10)
                + h("h2", "Hear the Word in person this Sunday", 40, WHITE, lh="1.12", fb=F("cta.heading")) + sp(10)
                + txt("Join us for worship at 9:00 AM at 9258 Center Street, Manassas, with Sunday School at 11:00 AM. Bring a friend, and let someone know they are seen. Can&rsquo;t be here? Worship with us live online.", 19, CREAM, extra="line-height:1.5;", fb=F("cta.text", long=True)))
sp_foot_btns = (we_button("Plan a Visit", PLAN_A_VISIT, "cta.button") + sp(12)
                + we_button("Watch Live", YT_STREAMS, "cta.button2").replace(f"background-color:{GOLD};", f"background-color:{CREAM};"))
sp_foot = sec(rounded(T(TR(TD(sp_foot_text, "width:66%;padding:0;", valign="middle", width="66%")
                           + TD(sp_foot_btns, "width:34%;padding:12px 0 0 24px;", valign="middle", width="34%"))), MAROON, 20, "28px 24px"), pad="0 0 24px")
sp_finish("sermons-pen", page(c("SECTION 1: Header, as on the Pastor's Pen page") + sp_head + c("SECTION 2: The library and this week") + sp_pick
                              + c("SECTION 3: More messages") + sp_more + c("SECTION 4: Call to action") + sp_foot, sp_header("The Library"), key="sundays"))

# ---- Version 2 of 2: "Pick a Sunday" ----
pk_head = sec(
    mv_eyebrow("Watch &amp; Read", MAROON, fb=F("hero.eyebrow", upper=True)) + sp(10)
    + ctr(h("h2", "Sermons &amp; The Pastor&rsquo;s Pen", 40, MAROON, lh="1.15", fb=F("hero.title"))) + sp(16) + hx_rule() + sp(20)
    + we_text("Pick a Sunday to watch the message and read the word that goes with it.", "hero.intro") + sp(20)
    + we_button("Watch Live", YT_STREAMS, "hero.watch"), pad="8px 0 40px")
pk_side = (f'<div id="fbcWeekSide">' + eyebrow("Pick a Sunday", MAROON, 14) + sp(10)
           + f'<div id="fbcWeekList" style="font-family:{B};color:{TGRAY};">Scroll down to read earlier Sundays.</div></div>')
pk_pick = sp_columns(pk_side, sp_weeks_html(False), 30, 70, "0 0 64px")
pk_foot = sec(rounded(we_title("Join us this Sunday", "cta", color=WHITE, size=36) + sp(22)
                      + we_text("Worship starts at 9:00 AM at 9258 Center Street, Manassas. We would love to worship with you in person.", "cta.text", color=CREAM)
                      + sp(24) + we_button("Plan a Visit", PLAN_A_VISIT, "cta.button"), MAROON, 20, "44px 32px"), pad="0 0 40px")
sp_finish("sermons-pen-v1", page(c("SECTION 1: Header") + pk_head + c("SECTION 2: Pick a Sunday") + pk_pick
                                 + c("SECTION 3: More messages") + sp_more + c("SECTION 4: Call to action") + pk_foot, sp_header("Pick a Sunday"), key="sundays"))

# keep the Page Editor's copy of the Highlights tabs script identical to the page's (it replaces older copies on load)
import json
_d = open(R + "tools/dashboard.html").read()
# ... and an empty copy of each of the three layouts that hold the Sundays (one placeholder week each), so the editor can
# move a page's Pens from one layout into another.
def page_shell(name, mark, placeholder):
    doc = open(R + f"fbc-{name}-embed.html", encoding="utf-8").read()
    placeholder = placeholder.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
    doc, n = re.subn(rf"<!-- {mark} START.*<!-- {mark} END -->", lambda m: placeholder, doc, count=1, flags=re.S)
    assert n == 1, name
    return re.sub(r"<!--.*?-->\s*", "", doc, flags=re.S).strip()
_blank = "<table><tr><td>Pen</td></tr></table>"
_card = pen_embed_card(PENS[0]).replace(pen_embed_html(PENS[0]["embed"]), _blank)
_wk = dict(date="2000-01-02", line="Sunday", title="Title", who="Preacher", video="00000000000", link=False)
_tpl = {"pen": page_shell("pastors-pen", "PEN CARD", _card).replace(PEN_LOGO, SP_LOGO),
        "library": page_shell("sermons-pen", "WEEK", sp_week(_wk, True, _blank)),
        "pick": page_shell("sermons-pen-v1", "WEEK", sp_week(_wk, False, _blank))}
_d = re.sub(r"/\*ST_START\*/.*?/\*ST_END\*/", lambda m: "/*ST_START*/var SERMON_STARTS = " + json.dumps(SP_STARTS, sort_keys=True) + ";/*ST_END*/", _d, count=1, flags=re.S)
_d = re.sub(r"/\*TPL_START\*/.*?/\*TPL_END\*/", lambda m: "/*TPL_START*/var PAGE_TPL = " + json.dumps(_tpl).replace("<", "\\u003c") + ";/*TPL_END*/", _d, count=1, flags=re.S)
_body = HL_JS[len("<script>"):-len("</script>")].strip("\n")
_d = re.sub(r"/\*HL_JS_START\*/.*?/\*HL_JS_END\*/", lambda m: "/*HL_JS_START*/var HL_SCRIPT = " + json.dumps(_body) + ";/*HL_JS_END*/", _d, count=1, flags=re.S)
_cb = CAL_JS[len("<script>"):-len("</script>")].strip("\n")
_d = re.sub(r"/\*CAL_JS_START\*/.*?/\*CAL_JS_END\*/", lambda m: "/*CAL_JS_START*/var CAL_SCRIPT = " + json.dumps(_cb) + ";/*CAL_JS_END*/", _d, count=1, flags=re.S)
_eq = EQ_JS[len("<script>"):-len("</script>")].strip("\n")
_d = re.sub(r"/\*EQ_JS_START\*/.*?/\*EQ_JS_END\*/", lambda m: "/*EQ_JS_START*/var EQ_SCRIPT = " + json.dumps(_eq) + ";/*EQ_JS_END*/", _d, count=1, flags=re.S)
_vc = VC_JS[len("<script>"):-len("</script>")].strip("\n")
_d = re.sub(r"/\*VC_JS_START\*/.*?/\*VC_JS_END\*/", lambda m: "/*VC_JS_START*/var VC_SCRIPT = " + json.dumps(_vc) + ";/*VC_JS_END*/", _d, count=1, flags=re.S)
# ... and the current call-to-action row, which the editor swaps in for an older footer (keeping the page's own words and links)
_cf = cal_foot.replace('<td style="">', '<td style="padding:0;margin:0;">').replace("border-collapse:separate;", "border-collapse:separate;margin:0;")
_cf = re.sub(r"<!--.*?-->\s*", "", _cf, flags=re.S).strip()
_d = re.sub(r"/\*CAL_FOOT_START\*/.*?/\*CAL_FOOT_END\*/", lambda m: "/*CAL_FOOT_START*/var CAL_FOOT = " + json.dumps(_cf) + ";/*CAL_FOOT_END*/", _d, count=1, flags=re.S)
_eb = EMB_JS[len("<script>"):-len("</script>")].strip("\n")
_d = re.sub(r"/\*EMB_JS_START\*/.*?/\*EMB_JS_END\*/", lambda m: "/*EMB_JS_START*/var EMB_SCRIPT = " + json.dumps(_eb) + ";/*EMB_JS_END*/", _d, count=1, flags=re.S)
_d = re.sub(r"/\*FL_START\*/.*?/\*FL_END\*/", lambda m: "/*FL_START*/var FL_CARD = " + json.dumps(firstlook_html(False)) + ", FL_FEAT = " + json.dumps(firstlook_html(True)) + ";/*FL_END*/", _d, count=1, flags=re.S)
open(R + "tools/dashboard.html", "w").write(_d)

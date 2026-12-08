// master-qa layout check. Read-only: inspects the rendered page, never clicks or edits.
// Run inside the page via the configured browser driver, e.g.
//   bsk evaluate --session <id> "$(cat layout_check.js)"
// Returns a JSON array of issue strings (max 40). Heuristic: confirm each on a screenshot before filing.
(() => {
  const out = [];
  const vw = document.documentElement.clientWidth;
  const vh = window.innerHeight;
  if (document.documentElement.scrollWidth > vw + 1)
    out.push(`page scrolls horizontally (${document.documentElement.scrollWidth} > ${vw})`);

  const all = [...document.querySelectorAll('body *')];
  for (const el of all) {
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (r.width <= 1 || r.height <= 1 || cs.visibility === 'hidden' || cs.display === 'none') continue; // <=1px = sr-only
    const text = (el.textContent || '').trim();
    // text cut by its own box (ellipsis or hidden overflow on a leaf)
    if (el.childElementCount === 0 && text && el.scrollWidth > el.clientWidth + 1 &&
        ['hidden', 'clip'].includes(cs.overflowX))
      out.push(`clipped text: "${text.slice(0, 40)}"`);
    // element sticking out of the viewport to the right (skip content inside a horizontal
    // scroller/clipper - carousels and tab strips are meant to run past the edge)
    const inScroller = () => { for (let a = el.parentElement; a && a !== document.body; a = a.parentElement)
      if (/(auto|scroll|hidden|clip)/.test(getComputedStyle(a).overflowX)) return true; return false; };
    if (r.right > vw + 1 && cs.position !== 'fixed' && !inScroller())
      out.push(`off-screen right: <${el.tagName.toLowerCase()}> "${text.slice(0, 30)}"`);
    // open listbox/menu cut by an ancestor with overflow (un-portaled dropdown)
    const role = el.getAttribute('role');
    if (role === 'listbox' || role === 'menu') {
      if (r.bottom > vh + 1) out.push(`${role} opens below the screen`);
      for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
        const acs = getComputedStyle(a);
        if (/(hidden|clip|auto|scroll)/.test(acs.overflow + acs.overflowY)) {
          const ar = a.getBoundingClientRect();
          if (r.bottom > ar.bottom + 1 || r.top < ar.top - 1) { out.push(`${role} cut by a scrolling/overflow container`); break; }
        }
      }
    }
  }

  // fixed/sticky elements covering clickable controls (floating widgets, sticky bars)
  const fixed = all.filter(e => ['fixed', 'sticky'].includes(getComputedStyle(e).position));
  const clickables = [...document.querySelectorAll('a,button,input,select,textarea,[role=button]')];
  for (const f of fixed) {
    const a = f.getBoundingClientRect();
    if (!a.width) continue;
    for (const c of clickables) {
      if (f.contains(c) || c.contains(f)) continue;
      const b = c.getBoundingClientRect();
      if (b.width && a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top) {
        out.push(`fixed element covers control: "${(c.textContent || c.getAttribute('aria-label') || '').trim().slice(0, 30)}"`);
        break;
      }
    }
  }

  // "looks odd" checks: nothing is clipped or off-screen, the space is just wrong.
  // Rows spread out: 3+ stacked children whose gaps dwarf the rows themselves
  // (a card stretched to a taller neighbour and its rows spaced to fill it - #1750).
  const visible = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  for (const el of all) {
    if (el.childElementCount < 3 || !visible(el)) continue;
    const kids = [...el.children].filter(visible).map(k => k.getBoundingClientRect());
    if (kids.length < 3) continue;
    const stacked = kids.every((k, i) => !i || (Math.abs(k.left - kids[0].left) < 4 && k.top >= kids[i - 1].bottom - 1));
    if (!stacked) continue;
    const gaps = kids.slice(1).map((k, i) => k.top - kids[i].bottom).sort((a, b) => a - b);
    const hs = kids.map(k => k.height).sort((a, b) => a - b);
    const gap = gaps[gaps.length >> 1], h = hs[hs.length >> 1];
    if (gap > 48 && gap > 2 * h)
      out.push(`rows spread out: ${Math.round(gap)}px gaps between ${Math.round(h)}px rows in "${(el.textContent || '').trim().slice(0, 30)}"`);
  }
  // Card stretched: a bordered/shadowed box much taller than its content, sitting in a grid/flex row.
  for (const el of all) {
    if (!el.parentElement || el.childElementCount === 0 || !visible(el)) continue;
    const cs = getComputedStyle(el), pcs = getComputedStyle(el.parentElement);
    const cardish = parseFloat(cs.borderTopWidth) > 0 || cs.boxShadow !== 'none';
    if (!cardish || !/(flex|grid)/.test(pcs.display)) continue;
    const r = el.getBoundingClientRect();
    if (r.height < 300) continue;
    let top = Infinity, bottom = -Infinity;
    for (const d of el.querySelectorAll('*')) {
      if (d.childElementCount || !visible(d)) continue;
      const b = d.getBoundingClientRect(); top = Math.min(top, b.top); bottom = Math.max(bottom, b.bottom);
    }
    const leafRows = [...el.querySelectorAll('*')].filter(d => !d.childElementCount && visible(d))
      .map(d => Math.round(d.getBoundingClientRect().top));
    const distinctRows = new Set(leafRows).size;
    // content packed into < 45% of the card, or few rows spread over a tall card
    if (bottom - top < 0.45 * r.height || (distinctRows > 2 && r.height / distinctRows > 110))
      out.push(`card looks stretched: ${Math.round(r.height)}px tall, ${distinctRows} text rows in "${(el.textContent || '').trim().slice(0, 30)}"`);
  }

  // inputs without an accessible name (cheap a11y signal)
  for (const i of document.querySelectorAll('input:not([type=hidden]),select,textarea')) {
    const named = i.getAttribute('aria-label') || i.getAttribute('aria-labelledby') ||
      (i.id && document.querySelector(`label[for="${CSS.escape(i.id)}"]`)) || i.closest('label');
    if (!named) out.push(`unlabelled ${i.tagName.toLowerCase()}${i.name ? ` name=${i.name}` : ''}`);
  }
  return [...new Set(out)].slice(0, 40);
})()

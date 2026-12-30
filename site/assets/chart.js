/* GAID Observatory chart component ("grapher").
   Implements design/CHART_SPECIFICATION.md: views (table, map, line, slope, bar,
   scatter), breakdown menus (rule G2), side panel with Select all and Unselect all,
   log scale, relative change, timeline with play, hover boxes (6c), footer with data
   source and licence, Download, Screenshot, Share and full-screen.
   Reads /data/indicators/<slug>.json written by code/build_data.py. Needs D3 v7. */
(function () {
  'use strict';
  var root = document.getElementById('grapher');
  if (!root) return;
  var SLUG = root.dataset.slug;
  var SITE = root.dataset.site || location.origin;
  var D, C, WORLD, PAIRS = [], PARTNER = {};
  // D42: data are fetched with the build version, so the browser may keep them until the next build
  var VQ = (function () { var s = document.querySelector('script[src*="/assets/chart.js"]'), m = s && s.src.match(/[?&]v=([^&]+)/); return m ? '?v=' + m[1] : ''; })();
  var S = { key: 'm0', tab: null, sel: [], slots: {}, y0: null, y1: null, log: false, rel: false,
            region: 'World', pair: 0, all: false, logx: false, logy: false,
            q: '', freg: '', finc: '', sort: 'name', tsort: null, tasc: false, playing: null };
  var html = document.documentElement;
  if (/[?&]embed=1/.test(location.search)) html.classList.add('embed');

  /* ── helpers ───────────────────────────────────────────────── */
  function h(tag, attrs, kids) {
    var e = document.createElement(tag);
    for (var k in (attrs || {})) {
      if (k === 'text') e.textContent = attrs[k];
      else if (k === 'html') e.innerHTML = attrs[k];
      else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), attrs[k]);
      else if (attrs[k] !== null && attrs[k] !== undefined && attrs[k] !== false) e.setAttribute(k, attrs[k]);
    }
    (kids || []).forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function css(v) { return getComputedStyle(html).getPropertyValue(v).trim(); }
  function dark() { return html.classList.contains('nyx'); }
  function pal() { return d3.range(1, 21).map(function (i) { return css('--c' + i); }); }
  var INK_L = ['#E4DDD2', '#CFC6B8', '#B3A896', '#918674', '#6E6556', '#4A443B', '#141414'];
  var INK_D = ['#1E1E1E', '#3A3733', '#5C5750', '#827C73', '#ABA59B', '#D3CDC2', '#F5F0E8'];
  function inkRamp() { return dark() ? INK_D : INK_L; }
  function name(iso) { return (C[iso] && C[iso].n) || (D.names && D.names[iso]) || iso; }
  /* typed text matches whichever apostrophe the reader uses; labels from the dataset are shown with curly marks */
  function plain(t) { return t.toLowerCase().replace(/[‘’]/g, "'"); }
  function curly(t) { return t.replace(/(^|[\s(\[{])"/g, '$1“').replace(/"/g, '”').replace(/(^|[\s(\[{])'/g, '$1‘').replace(/'/g, '’'); }
  function opt() { return D.options.find(function (o) { return o.key === S.key; }) || D.options[0]; }
  function ser(k) { return D.series[k || S.key] || {}; }
  function ordinal(n) { var s = ['th', 'st', 'nd', 'rd'], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); }

  /* ── number formats (CHART_SPECIFICATION.md, 6a) ───────────── */
  var NF3 = new Intl.NumberFormat('en-GB', { maximumSignificantDigits: 3 });
  var NFI = new Intl.NumberFormat('en-GB', { maximumFractionDigits: 0 });
  function kind(o) {
    var u = (o.unit || '').toLowerCase();
    if (o.type === 'Rank' || u === 'rank') return 'rank';
    if (/percent|per cent|%/.test(u)) return 'pct';
    if (/us\$|usd|us dollars|dollar/.test(u)) return 'usd';
    if (/flop/.test(u) && !/tflop/.test(u)) return 'sci';
    return 'num';
  }
  // a value is written in full (US$12.3 billion), so the unit beside the value drops "Millions of" or "Thousands of"
  function unitShown(o) {
    var u = String(o.unit || '').replace(/^(Millions|Thousands) of /, '');
    return u.charAt(0).toUpperCase() + u.slice(1);
  }
  function mult(o) {
    var u = (o.unit || '').toLowerCase();
    if (/^millions/.test(u)) return 1e6;
    if (/^thousand/.test(u)) return 1e3;
    return 1;
  }
  var SUP = { '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', '-': '⁻' };
  function sci(x) {
    if (x === 0) return '0';
    var e = Math.floor(Math.log10(Math.abs(x))), m = x / Math.pow(10, e);
    return NF3.format(m) + ' × 10' + String(e).split('').map(function (c) { return SUP[c]; }).join('');
  }
  function plain(x) {
    var a = Math.abs(x);
    if (a >= 1e15) return sci(x);
    if (a >= 1e12) return NF3.format(x / 1e12) + ' trillion';
    if (a >= 1e9) return NF3.format(x / 1e9) + ' billion';
    if (a >= 1e6) return NF3.format(x / 1e6) + ' million';
    if (Number.isInteger(x)) return NFI.format(x);
    return NF3.format(x);
  }
  function fmt(v, o) {
    if (v == null || isNaN(v)) return 'No data';
    o = o || opt();
    var k = kind(o), x = v * mult(o);
    if (k === 'rank') return ordinal(Math.round(v));
    if (k === 'pct') return NF3.format(v) + '%';
    if (k === 'usd') return 'US$' + plain(x);
    if (k === 'sci') return sci(x);
    return plain(x);
  }
  function tick(o) {
    var k = kind(o), m = mult(o);
    return function (v) {
      if (k === 'pct') return NF3.format(v) + '%';
      var x = v * m, a = Math.abs(x), s;
      if (k === 'sci' || a >= 1e15) return sci(x);
      if (a >= 1e12) s = NF3.format(x / 1e12) + 'T';
      else if (a >= 1e9) s = NF3.format(x / 1e9) + 'B';
      else if (a >= 1e6) s = NF3.format(x / 1e6) + 'M';
      else s = NF3.format(x);
      return (k === 'usd' ? 'US$' : '') + s;
    };
  }

  /* ── categories for status lists ───────────────────────────── */
  function cats(o) {
    if (o.type !== 'Binary' && o.type !== 'Categorical code') return null;
    var out = (o.codes || []).map(function (c) { return { v: c[0], label: c[1] }; });
    if (o.type === 'Binary') {
      // a country that is not on the list of the source is "Not listed", never "No"
      return [{ v: 1, label: 'Listed' }, { v: 0, label: 'Not listed' }];
    }
    if (!out.length) {
      var vals = {}; var s = ser();
      Object.keys(s).forEach(function (i) { s[i].forEach(function (p) { vals[p[1]] = 1; }); });
      out = Object.keys(vals).map(Number).sort(function (a, b) { return b - a; }).map(function (v) { return { v: v, label: String(v) }; });
    }
    return out;
  }
  function catColours(cs) {
    var p = pal(), ink = css('--ink'), stone = css('--stone'), n = cs.length;
    var mid = n === 3 ? [p[4]] : [p[1], p[4], p[3], p[5]];
    return cs.map(function (c, i) { return i === 0 ? ink : (i === n - 1 ? stone : mid[(i - 1) % mid.length]); });
  }
  function isStatus() { return !!cats(opt()); }
  function isBinary() { return opt().type === 'Binary'; }

  /* ── data access ───────────────────────────────────────────── */
  function years(k) {
    var s = ser(k), ys = {};
    Object.keys(s).forEach(function (i) { s[i].forEach(function (p) { ys[p[0]] = (ys[p[0]] || 0) + 1; }); });
    return Object.keys(ys).map(Number).sort(function (a, b) { return a - b; }).map(function (y) { return { y: y, n: ys[y] }; });
  }
  function refYear(k) {
    var ys = years(k); if (!ys.length) return null;
    var mx = d3.max(ys, function (d) { return d.n; });
    var ok = ys.filter(function (d) { return d.n >= 0.5 * mx; });
    return ok[ok.length - 1].y;
  }
  function val(iso, y, k) {
    var a = ser(k)[iso]; if (!a) return null;
    if (isBinary() && !k) { var first = null; a.forEach(function (p) { if (p[1] === 1 && (first === null || p[0] < first)) first = p[0]; });
      return first !== null && first <= y ? 1 : (a.some(function (p) { return p[0] <= y; }) ? 0 : null); }
    for (var i = 0; i < a.length; i++) if (a[i][0] === y) return a[i][1];
    return null;
  }
  function listedYear(iso) { var a = ser()[iso] || [], f = null; a.forEach(function (p) { if (p[1] === 1 && (f === null || p[0] < f)) f = p[0]; }); return f; }
  function noteFor(iso, y, k) {
    var n = (D.notes || {})[k || S.key];
    if (!n) return opt().note || null;
    if (typeof n === 'string') return n;
    var v = n[iso + '|' + y];
    if (v == null) return null;
    return typeof v === 'number' && D.note_text ? D.note_text[v] : v;
  }
  function withData(k) { return Object.keys(ser(k)); }
  function breakdownLabel() {
    if (D.options.length < 2) return '';
    var o = opt(); return curly(D.dims.map(function (d) { return o.dims[d]; }).filter(Boolean).join(', '));
  }

  /* ── colour slots: colour follows the country, never its rank ─ */
  function slotOf(iso) {
    if (S.slots[iso] !== undefined) return S.slots[iso];
    var used = {}; Object.keys(S.slots).forEach(function (k) { used[S.slots[k]] = 1; });
    for (var i = 0; i < 20; i++) if (!used[i]) { S.slots[iso] = i; return i; }   // 20 colours (D36)
    S.slots[iso] = 20; return 20;
  }
  /* D48: with more than 20 countries selected, each line takes the colour of its World Bank region (the scatter colours), so
     "Select all" stays readable; a line under the pointer is picked out and the rest fade. */
  var MANY = 20;
  function many() { return S.sel.length > MANY; }
  function regionList() { var r = []; Object.keys(C).forEach(function (i) { var x = C[i].r; if (x && r.indexOf(x) < 0) r.push(x); }); return r.sort(); }
  function regionColour(iso) { var r = C[iso] && C[iso].r, k = r ? regionList().indexOf(r) : -1; return k >= 0 && k < 7 ? pal()[k] : css('--grey9'); }
  function regionLegend() {
    var r = regionList(), items = r.map(function (x, k) { return { c: k < 7 ? pal()[k] : css('--grey9'), t: x }; });
    if (S.sel.some(function (i) { return !(C[i] && C[i].r); })) items.push({ c: css('--grey9'), t: 'Other territories' });
    return items;
  }
  function colourOf(iso) { if (many()) return regionColour(iso); var s = slotOf(iso); return s < 20 ? pal()[s] : css('--grey9'); }
  function setSel(list) {
    S.sel = list.slice();
    Object.keys(S.slots).forEach(function (k) { if (S.sel.indexOf(k) < 0) delete S.slots[k]; });
    S.sel.forEach(slotOf);
  }
  function toggle(iso) {
    var i = S.sel.indexOf(iso);
    if (i >= 0) S.sel.splice(i, 1); else S.sel.push(iso);
    setSel(S.sel); render();
  }

  /* ── views available for the current option ───────────────── */
  function logAllowed(o, k) {
    if (!D.log_allowed) return false;
    var vs = []; var s = ser(k);
    Object.keys(s).forEach(function (i) { s[i].forEach(function (p) { vs.push(p[1]); }); });
    var mn = d3.min(vs), mx = d3.max(vs);
    return ['Count', 'Currency', 'Quantity'].indexOf(o.type) >= 0 && mn > 0 && mx / mn > 100;
  }
  function views() {
    var v = D.views.slice(), ys = years();
    if (ys.length < 2) v = v.filter(function (x) { return x !== 'line' && x !== 'slope'; });
    if (PAIRS.length && v.indexOf('scatter') < 0) v.push('scatter');
    return v;
  }
  // D33: the line graph is the default view whenever it is available; otherwise the build's choice
  function preferredTab(vs) {
    if (vs.indexOf('line') >= 0) return 'line';
    return vs.indexOf(D.opens_on) >= 0 ? D.opens_on : vs[0];
  }
  var TABNAME = { table: 'Table', map: 'Map', line: 'Line', slope: 'Slope', bar: 'Bar', scatter: 'Scatter' };

  /* ── URL state ─────────────────────────────────────────────── */
  function readURL() {
    var p = new URLSearchParams(location.search);
    if (p.get('tab')) S.tab = p.get('tab');
    if (p.get('m') && D.series[p.get('m')]) S.key = p.get('m');
    if (p.get('country')) setSel(p.get('country').split('~').filter(function (x) { return x; }));
    if (p.get('time')) { var t = p.get('time').split('..'); S.y0 = +t[0]; S.y1 = +(t[1] || t[0]); }
    if (p.get('scale') === 'log') S.log = true;
    if (p.get('rel') === '1') S.rel = true;
    if (p.get('region')) S.region = p.get('region');
    if (p.get('pair')) S.pair = +p.get('pair') || 0;
  }
  function writeURL() {
    var p = new URLSearchParams();
    p.set('tab', S.tab);
    if (S.key !== 'm0') p.set('m', S.key);
    p.set('country', S.sel.join('~'));
    if (S.y0 != null) p.set('time', S.y0 === S.y1 ? String(S.y1) : S.y0 + '..' + S.y1);
    if (S.log) p.set('scale', 'log');
    if (S.rel) p.set('rel', '1');
    if (S.region !== 'World') p.set('region', S.region);
    if (S.tab === 'scatter' && S.pair) p.set('pair', S.pair);
    if (html.classList.contains('embed')) p.set('embed', '1');
    history.replaceState(null, '', location.pathname + '?' + p.toString());
  }

  /* ── hover box ─────────────────────────────────────────────── */
  var tip = h('div', { class: 'profile-card', role: 'status', 'aria-live': 'polite' });
  document.body.appendChild(tip);
  function showTip(ev, inner) {
    tip.innerHTML = inner; tip.classList.add('on');
    var r = tip.getBoundingClientRect(), x = ev.pageX + 18, y = ev.pageY + 18;
    if (x + r.width > scrollX + innerWidth - 8) x = ev.pageX - r.width - 18;
    if (y + r.height > scrollY + innerHeight - 8) y = ev.pageY - r.height - 18;
    tip.style.left = Math.max(scrollX + 4, x) + 'px'; tip.style.top = Math.max(scrollY + 4, y) + 'px';
  }
  function hideTip() { tip.classList.remove('on'); }
  function tipHead(title, sub) {
    var b = breakdownLabel();
    return '<div class="pc-head"><b>' + esc(title) + '</b><span>' + esc(sub) + '</span>' +
      (b ? '<div class="pc-sub">' + esc(b) + '</div>' : '') + '</div>';
  }
  function tipNote(n) { n = n ? String(n).trim() : ''; return n ? '<div class="pc-note">' + esc(n.charAt(0).toUpperCase() + n.slice(1)) + '</div>' : ''; }   // D49: capital first letter
  function spark(iso) {
    var a = (ser()[iso] || []).slice().sort(function (p, q) { return p[0] - q[0]; });
    if (a.length < 2) return '';
    var w = 200, hh = 34, x = d3.scaleLinear().domain(d3.extent(a, function (p) { return p[0]; })).range([2, w - 2]);
    var y = d3.scaleLinear().domain(d3.extent(a, function (p) { return p[1]; })).range([hh - 3, 3]);
    var line = d3.line().x(function (p) { return x(p[0]); }).y(function (p) { return y(p[1]); });
    return '<svg class="spark" width="' + w + '" height="' + (hh + 14) + '"><path d="' + line(a) + '"/>' +
      '<text x="0" y="' + (hh + 12) + '" font-size="10" fill="currentColor" opacity=".6">' + a[0][0] + '</text>' +
      '<text x="' + w + '" y="' + (hh + 12) + '" font-size="10" text-anchor="end" fill="currentColor" opacity=".6">' + a[a.length - 1][0] + '</text></svg>';
  }

  /* ── layout ────────────────────────────────────────────────── */
  var E = {};
  function buildFrame() {
    root.classList.add('gr', 'glass-panel');
    E.controls = h('div', { class: 'gr-controls' });
    E.side = h('aside', { class: 'gr-side', 'aria-label': 'Select countries' });
    E.tabs = h('div', { class: 'tabs', role: 'tablist' });
    E.settings = h('div', { class: 'settings' });
    E.chart = h('div', { class: 'gr-chart' });
    E.legend = h('div', { class: 'legend' });
    E.time = h('div', { class: 'gr-time' });
    E.foot = h('div', { class: 'gr-foot' });
    E.actions = h('div', { class: 'gr-actions' });
    var main = h('div', { class: 'gr-main' }, [h('div', { class: 'gr-tabs' }, [E.tabs, E.settings]), E.chart, E.legend, E.time, E.foot]);
    root.innerHTML = '';
    root.appendChild(E.controls);
    root.appendChild(h('div', { class: 'gr-body' }, [E.side, main]));
    root.appendChild(E.actions);
    buildActions();
  }

  /* breakdown menus (G2) */
  function renderControls() {
    E.controls.innerHTML = '';
    if (D.options.length > 1 && D.dims.length) {
      var cur = opt();
      D.dims.forEach(function (dim) {
        var vals = [];
        D.options.forEach(function (o) { var v = o.dims[dim]; if (v && vals.indexOf(v) < 0) vals.push(v); });
        if (vals.length < 2) return;
        var sel = h('select', { 'aria-label': dim, onchange: function () { pickDim(dim, this.value); } });
        vals.forEach(function (v) { var ok = h('option', { value: v, text: curly(v) }); if (cur.dims[dim] === v) ok.selected = true; sel.appendChild(ok); });
        E.controls.appendChild(h('label', { class: 'ctl' }, [h('span', { text: dim }), sel]));
      });
    }
    E.controls.appendChild(h('button', { class: 'btn side-toggle', text: 'Edit countries', onclick: function () { root.classList.toggle('side-open'); } }));
  }
  function pickDim(dim, v) {
    var cur = opt(), want = Object.assign({}, cur.dims); want[dim] = v;
    var best = null, bestScore = -1;
    D.options.forEach(function (o) {
      if (o.dims[dim] !== v) return;
      var sc = 0; D.dims.forEach(function (d) { if (o.dims[d] === want[d]) sc++; });
      if (sc > bestScore) { best = o; bestScore = sc; }
    });
    if (best) { S.key = best.key; resetTime(); S.log = S.log && logAllowed(best); render(); }
  }

  /* side panel */
  function renderSide() {
    var noSide = S.tab === 'map' || S.tab === 'table' || isStatus();
    root.classList.toggle('no-side', noSide);
    if (noSide) return;
    var keep = E.side.querySelector('input[type=search]');
    var hadFocus = keep && document.activeElement === keep;
    E.side.innerHTML = '';
    var all = withData(S.tab === 'scatter' ? null : null);
    var inp = h('input', { type: 'search', placeholder: 'Search for a country', value: S.q, 'aria-label': 'Search for a country',
      oninput: function () { S.q = this.value; renderSide(); } });
    var visible = all.filter(function (i) {
      var c = C[i] || {};
      if (S.q && plain(name(i)).indexOf(plain(S.q)) < 0) return false;
      if (S.freg && c.r !== S.freg) return false;
      if (S.finc && c.i !== S.finc) return false;
      return true;
    });
    var y = S.y1;
    function v(i) { return S.tab === 'line' || S.tab === 'slope' ? lastVal(i) : val(i, y); }
    visible.sort(function (a, b) {
      if (S.sort === 'value') { var va = v(a), vb = v(b); if (va == null) return 1; if (vb == null) return -1; return opt().type === 'Rank' ? va - vb : vb - va; }
      return name(a).localeCompare(name(b));
    });
    var regs = {}, incs = {};
    all.forEach(function (i) { var c = C[i] || {}; if (c.r) regs[c.r] = 1; if (c.i) incs[c.i] = 1; });
    function selBox(label, cur, list, set) {
      var s = h('select', { 'aria-label': label, onchange: function () { set(this.value); renderSide(); } });
      s.appendChild(h('option', { value: '', text: label + ': all' }));
      Object.keys(list).sort().forEach(function (k) { var o = h('option', { value: k, text: k }); if (k === cur) o.selected = true; s.appendChild(o); });
      return s;
    }
    E.side.appendChild(h('div', { class: 'lbl', text: 'Countries and territories' }));
    E.side.appendChild(inp);
    E.side.appendChild(h('div', { class: 'side-filters' }, [
      selBox('Region', S.freg, regs, function (x) { S.freg = x; }),
      selBox('Income group', S.finc, incs, function (x) { S.finc = x; })
    ]));
    E.side.appendChild(h('div', { class: 'side-btns' }, [
      h('button', { class: 'btn small', text: 'Select all', title: 'Select every country in the list below', onclick: function () {
        var s = S.sel.slice(); visible.forEach(function (i) { if (s.indexOf(i) < 0) s.push(i); }); setSel(s); render(); } }),
      h('button', { class: 'btn small', text: 'Unselect all', onclick: function () { setSel([]); render(); } }),
      h('button', { class: 'btn small', text: S.sort === 'name' ? 'Sort: name' : 'Sort: value', onclick: function () { S.sort = S.sort === 'name' ? 'value' : 'name'; renderSide(); } })
    ]));
    E.side.appendChild(h('div', { class: 'side-count', text: S.sel.length + ' of ' + all.length + ' countries selected' }));
    var list = h('div', { class: 'clist' });
    function row(i) {
      var cb = h('input', { type: 'checkbox', onchange: function () { toggle(i); } }); cb.checked = S.sel.indexOf(i) >= 0;
      var vv = v(i);
      return h('label', { class: vv == null ? 'nodata' : '' }, [cb,
        h('span', { class: 'key', style: S.sel.indexOf(i) >= 0 ? 'background:' + colourOf(i) : 'background:transparent' }),
        h('span', { text: name(i) }), h('span', { class: 'v', text: vv == null ? '' : fmt(vv) })]);
    }
    var selVis = S.sel.filter(function (i) { return visible.indexOf(i) >= 0; });
    if (selVis.length) { list.appendChild(h('div', { class: 'sep', text: 'Selected' })); selVis.forEach(function (i) { list.appendChild(row(i)); }); list.appendChild(h('div', { class: 'sep', text: 'All' })); }
    visible.filter(function (i) { return S.sel.indexOf(i) < 0; }).forEach(function (i) { list.appendChild(row(i)); });
    E.side.appendChild(list);
    if (hadFocus) { var n = E.side.querySelector('input[type=search]'); n.focus(); n.setSelectionRange(n.value.length, n.value.length); }
  }
  function lastVal(i) { var a = (ser()[i] || []).filter(function (p) { return p[0] >= S.y0 && p[0] <= S.y1; }); return a.length ? a[a.length - 1][1] : null; }

  /* tabs and settings */
  function renderTabs() {
    E.tabs.innerHTML = '';
    views().forEach(function (v) {
      E.tabs.appendChild(h('button', { class: 'tab', role: 'tab', 'aria-selected': S.tab === v ? 'true' : 'false', text: TABNAME[v],
        onclick: function () { S.tab = v; if (v !== 'line') S.rel = false; resetTime(true); render(); } }));
    });
    E.settings.innerHTML = '';
    var o = opt();
    if ((S.tab === 'line' || S.tab === 'slope' || S.tab === 'bar') && logAllowed(o) && !S.rel) {
      E.settings.appendChild(h('button', { class: 'btn small' + (S.log ? ' on' : ''), text: S.log ? 'y: logarithmic' : 'y: linear',
        'aria-pressed': S.log ? 'true' : 'false', onclick: function () { S.log = !S.log; render(); } }));
    }
    if (S.tab === 'line' && !isStatus() && o.type !== 'Rank') {
      E.settings.appendChild(h('button', { class: 'btn small' + (S.rel ? ' on' : ''), text: 'Display relative change',
        'aria-pressed': S.rel ? 'true' : 'false', onclick: function () { S.rel = !S.rel; if (S.rel) S.log = false; render(); } }));
    }
    if (S.tab === 'bar') {
      E.settings.appendChild(h('button', { class: 'btn small' + (S.all ? ' on' : ''), text: S.all ? 'Showing all countries' : 'Showing selected countries',
        onclick: function () { S.all = !S.all; render(); } }));
    }
    if (S.tab === 'map') {
      var s = h('select', { 'aria-label': 'Map region', onchange: function () { S.region = this.value; render(); } });
      ['World', 'Africa', 'Asia', 'Europe', 'North America', 'South America', 'Oceania'].forEach(function (r) {
        var x = h('option', { value: r, text: r }); if (r === S.region) x.selected = true; s.appendChild(x); });
      E.settings.appendChild(s);
    }
    if (S.tab === 'scatter') {
      if (PAIRS.length > 1) {
        var ps = h('select', { 'aria-label': 'Scatter pair', onchange: function () { S.pair = +this.value; S.logx = S.logy = false; render(); } });
        PAIRS.forEach(function (p, i) { var x = h('option', { value: i, text: p.question }); if (i === S.pair) x.selected = true; ps.appendChild(x); });
        E.settings.appendChild(ps);
      }
      var P = PAIRS[S.pair], X = PARTNER[P.x_indicator], Y = PARTNER[P.y_indicator];
      if (X && Y) {
        if (logAllowedFor(X)) E.settings.appendChild(h('button', { class: 'btn small' + (S.logx ? ' on' : ''), text: S.logx ? 'x: logarithmic' : 'x: linear', onclick: function () { S.logx = !S.logx; render(); } }));
        if (logAllowedFor(Y)) E.settings.appendChild(h('button', { class: 'btn small' + (S.logy ? ' on' : ''), text: S.logy ? 'y: logarithmic' : 'y: linear', onclick: function () { S.logy = !S.logy; render(); } }));
      }
    }
  }
  function logAllowedFor(Dx) {
    if (!Dx.log_allowed) return false;
    var o = Dx.options[0], vs = [];
    Object.keys(Dx.series.m0).forEach(function (i) { Dx.series.m0[i].forEach(function (p) { vs.push(p[1]); }); });
    return ['Count', 'Currency', 'Quantity'].indexOf(o.type) >= 0 && d3.min(vs) > 0 && d3.max(vs) / d3.min(vs) > 100;
  }

  /* timeline */
  function isRange() { return S.tab === 'line' || S.tab === 'slope' || (S.tab === 'table' && !isStatus()); }
  function resetTime(keep) {
    var ys = years().map(function (d) { return d.y; });
    if (!ys.length) return;
    if (keep && S.y1 != null && ys.indexOf(S.y1) >= 0) {
      if (isRange()) { if (S.y0 == null || ys.indexOf(S.y0) < 0 || S.y0 > S.y1 || S.y0 === S.y1) S.y0 = S.tab === 'slope' || S.tab === 'table' ? ys[0] : ys[0]; }
      else { S.y1 = isBinary() ? ys[ys.length - 1] : refYear(); S.y0 = S.y1; }
      return;
    }
    if (isRange()) { S.y0 = ys[0]; S.y1 = ys[ys.length - 1]; }
    else { S.y1 = isBinary() ? ys[ys.length - 1] : refYear(); S.y0 = S.y1; }
  }
  function renderTime() {
    E.time.innerHTML = '';
    if (S.tab === 'scatter') {
      var P = PAIRS[S.pair];
      E.time.appendChild(h('span', { class: 'muted', text: 'Years compared: x axis ' + P.x_year + ', y axis ' + P.y_year + ' (at most 2 years apart)' }));
      return;
    }
    var ys = years().map(function (d) { return d.y; });
    if (ys.length < 2) { E.time.appendChild(h('span', { class: 'yr', text: String(ys[0] || '') })); return; }
    var range = isRange();
    var play = h('button', { class: 'btn play', 'aria-label': S.playing ? 'Pause' : 'Play', html: S.playing ? '&#10073;&#10073;' : '&#9654;', onclick: togglePlay });
    var i0 = ys.indexOf(S.y0), i1 = ys.indexOf(S.y1);
    var lab0 = h('span', { class: 'yr', text: String(S.y0) }), lab1 = h('span', { class: 'yr', text: String(S.y1) });
    var rng = h('div', { class: 'rng' });
    function mk(idx, which) {
      var r = h('input', { type: 'range', min: 0, max: ys.length - 1, step: 1, value: idx, 'aria-label': which === 0 ? 'Start year' : 'Year',
        oninput: function () {
          var k = +this.value;
          if (which === 0) { if (k >= ys.indexOf(S.y1)) k = Math.max(0, ys.indexOf(S.y1) - (S.tab === 'slope' ? 1 : 0)); S.y0 = ys[k]; lab0.textContent = S.y0; }
          else { if (range && k <= ys.indexOf(S.y0)) k = Math.min(ys.length - 1, ys.indexOf(S.y0) + (S.tab === 'slope' ? 1 : 0)); S.y1 = ys[k]; if (!range) S.y0 = S.y1; lab1.textContent = S.y1; }
          drawOnly();
        } });
      return r;
    }
    if (range) rng.appendChild(mk(i0, 0));
    rng.appendChild(mk(i1, 1));
    E.time.appendChild(play);
    if (range) E.time.appendChild(lab0);
    E.time.appendChild(rng);
    E.time.appendChild(lab1);
    E.time.appendChild(h('button', { class: 'btn small', text: 'First', onclick: function () { if (range) { S.y0 = ys[0]; } else { S.y1 = S.y0 = ys[0]; } render(); } }));
    E.time.appendChild(h('button', { class: 'btn small', text: 'Last', onclick: function () { S.y1 = ys[ys.length - 1]; if (!range) S.y0 = S.y1; render(); } }));
  }
  function togglePlay() {
    if (S.playing) { clearInterval(S.playing); S.playing = null; renderTime(); return; }
    var ys = years().map(function (d) { return d.y; });
    var range = isRange();
    if (range) { if (S.y1 === ys[ys.length - 1]) S.y1 = ys[Math.min(ys.indexOf(S.y0) + 1, ys.length - 1)]; }
    else if (S.y1 === ys[ys.length - 1]) { S.y1 = S.y0 = ys[0]; }
    S.playing = setInterval(function () {
      var i = ys.indexOf(S.y1);
      if (i >= ys.length - 1) { clearInterval(S.playing); S.playing = null; render(); return; }
      S.y1 = ys[i + 1]; if (!range) S.y0 = S.y1;
      renderTime(); drawOnly();
    }, 800);
    renderTime(); drawOnly();
  }

  /* footer (CHART_SPECIFICATION.md, section 4) */
  function srcLine(Dx, label) {
    var s = Dx.source;
    var t = (label ? label + ' ' : '') + 'Data source: ';
    return '<p><b>' + esc(t) + '</b>' + (s.url ? '<a href="' + esc(s.url) + '" rel="noopener">' : '') + esc(s.name) + ' (' + esc(s.year) + '), ' + esc(s.dataset) + (s.url ? '</a>' : '') + '</p>';
  }
  function renderFoot() {
    var o = opt(), parts = [];
    parts.push('<p class="coverage">' + esc(D.coverage) + '.</p>');
    if (S.tab === 'scatter') {
      var P = PAIRS[S.pair], X = PARTNER[P.x_indicator], Y = PARTNER[P.y_indicator];
      if (X && Y) { parts.push(srcLine(X, 'x axis.')); parts.push(srcLine(Y, 'y axis.'));
        parts.push('<p class="muted">' + esc(X.licence.statement) + '</p>');
        if (Y.licence.statement !== X.licence.statement) parts.push('<p class="muted">' + esc(Y.licence.statement) + '</p>'); }
    } else {
      parts.push(srcLine(D));
      if (o.note) parts.push('<p class="muted">Note: ' + esc(o.note) + '</p>');
      if (o.warning) parts.push('<p><b>Warning:</b> ' + esc(o.warning) + '</p>');
      parts.push('<p class="muted">' + esc(D.licence.statement) + '</p>');
    }
    parts.push('<p class="muted">GAID Observatory | Global AI Dataset (GAID), wave 2, version 1, <a href="' + esc(D.doi) + '">doi:10.7910/DVN/CO99MB</a> | Chart by Jason Hung</p>');
    E.foot.innerHTML = parts.join('');
  }

  /* ── chart drawing ─────────────────────────────────────────── */
  var W = 900;
  function svgFor(hgt) {
    E.chart.innerHTML = '';
    if (!hgt) return null;
    var svg = d3.select(E.chart).append('svg').attr('viewBox', '0 0 ' + W + ' ' + hgt).attr('role', 'img')
      .attr('aria-label', D.title).style('color', css('--ink'));
    var defs = svg.append('defs');
    var p = defs.append('pattern').attr('id', 'hatch').attr('patternUnits', 'userSpaceOnUse').attr('width', 5).attr('height', 5).attr('patternTransform', 'rotate(45)');
    p.append('rect').attr('width', 5).attr('height', 5).attr('fill', css('--bg'));
    p.append('line').attr('x1', 0).attr('y1', 0).attr('x2', 0).attr('y2', 5).attr('stroke', css('--ink')).attr('stroke-opacity', 0.28).attr('stroke-width', 1.2);
    return svg;
  }
  function empty(msg) { E.chart.innerHTML = ''; E.chart.appendChild(h('div', { class: 'empty', text: msg })); }
  function axisStyle(g) { g.selectAll('text').attr('fill', css('--ink')).attr('opacity', 0.65).attr('font-size', 11); g.selectAll('line,path').attr('stroke', css('--ink')).attr('stroke-opacity', 0.18); }

  /* legend rows inside the svg, so exported images carry the legend */

  /* ── D34: text fitting so that no two pieces of chart text overlap ─────────── */
  function tw(svg, str, size, family) {     // width of a string in the chart font, measured in the chart itself
    var t = svg.append('text').attr('x', -9999).attr('y', -9999).attr('font-size', size).text(str);
    if (family) t.attr('font-family', family);
    var w = t.node().getComputedTextLength(); t.remove(); return w;
  }
  function fitLabel(svg, str, size, maxW) {   // shorten with an ellipsis to fit maxW; the full text goes in a <title>
    if (maxW <= 0) return '';
    if (tw(svg, str, size) <= maxW) return str;
    var lo = 0, hi = str.length;
    while (lo < hi) { var m = Math.ceil((lo + hi) / 2); if (tw(svg, str.slice(0, m).trim() + '…', size) <= maxW) lo = m; else hi = m - 1; }
    return lo > 0 ? str.slice(0, lo).trim() + '…' : '';
  }
  function labelText(sel, full, shown) { sel.text(shown); if (shown !== full) sel.append('title').text(full); return sel; }
  function wrapFit(svg, str, size, maxW) {   // split into lines no wider than maxW
    var words = String(str).split(/\s+/), lines = [], cur = '';
    words.forEach(function (w) {
      var t = cur ? cur + ' ' + w : w;
      if (cur && tw(svg, t, size) > maxW) { lines.push(cur); cur = w; } else cur = t;
    });
    if (cur) lines.push(cur);
    return lines.map(function (l) { return fitLabel(svg, l, size, maxW); });
  }
  function multiText(svg, x, y, lines, size, lh, attrs) {   // draw wrapped lines; returns the text element
    var t = svg.append('text').attr('x', x).attr('y', y).attr('font-size', size);
    Object.keys(attrs || {}).forEach(function (k) { t.attr(k, attrs[k]); });
    lines.forEach(function (l, k) { t.append('tspan').attr('x', x).attr('dy', k ? lh : 0).text(l); });
    return t;
  }
  // Tick values whose labels cannot touch: candidates from dense to sparse, first one that fits wins.
  function fitTicks(svg, scale, fmtFn, horizontal, size) {
    size = size || 11;
    var r = scale.range(), lo = Math.min(r[0], r[1]), hi = Math.max(r[0], r[1]);
    function fits(vals) {
      if (vals.length < 2) return vals.length === 1;
      var boxes = vals.map(function (v) {
        var c = scale(v), half = horizontal ? tw(svg, fmtFn(v), size, 'sans-serif') / 2 : size * 0.75;
        return [c - half, c + half];
      }).sort(function (a, b) { return a[0] - b[0]; });
      if (horizontal && (boxes[0][0] < lo - 30 || boxes[boxes.length - 1][1] > hi + 30)) return false;
      for (var k = 1; k < boxes.length; k++) if (boxes[k][0] - boxes[k - 1][1] < (horizontal ? 10 : 5)) return false;
      return true;
    }
    var d = scale.domain(), a = Math.min(d[0], d[1]), b = Math.max(d[0], d[1]), cands = [];
    if (scale.base) {                         // logarithmic
      var e0 = Math.floor(Math.log10(a)), e1 = Math.ceil(Math.log10(b));
      function within(v) { return v >= a * 0.9999 && v <= b * 1.0001; }
      [[1, 2, 5], [1, 3], [1]].forEach(function (ms) {
        var v = []; for (var e = e0; e <= e1; e++) ms.forEach(function (m) { var x = m * Math.pow(10, e); if (within(x)) v.push(+x.toPrecision(12)); });
        cands.push(v);
      });
      for (var step = 2; step <= 6; step++) {
        var v = []; for (var e = e0; e <= e1; e++) if ((e - e0) % step === 0 && within(Math.pow(10, e))) v.push(Math.pow(10, e));
        cands.push(v);
      }
      cands = cands.filter(function (v) { return v.length >= 2 && v.length <= 12; });
      if (!cands.length) cands.push(d3.scaleLinear().domain([a, b]).ticks(4).filter(function (x) { return x > 0; }));
    } else {
      for (var n = 10; n >= 2; n--) cands.push(scale.ticks(n));
    }
    for (var c = 0; c < cands.length; c++) if (fits(cands[c])) return cands[c];
    return cands.length ? [cands[cands.length - 1][0], cands[cands.length - 1][cands[cands.length - 1].length - 1]] : [];
  }
  // Vertical label placement: keep order, at least lh apart, inside [top, bottom].
  function placeLabels(list, lh, top, bottom) {
    list.sort(function (p, q) { return p.y - q.y; });
    var n = list.length; if (!n) return list;
    list[0].y = Math.max(top, Math.min(bottom, list[0].y));
    for (var k = 1; k < n; k++) list[k].y = Math.max(list[k].y, list[k - 1].y + lh);       // push down
    list[n - 1].y = Math.min(list[n - 1].y, bottom);
    for (k = n - 2; k >= 0; k--) list[k].y = Math.min(list[k].y, list[k + 1].y - lh);      // push up from the floor
    if (list[0].y < top) { var step = n > 1 ? (bottom - top) / (n - 1) : 0; list.forEach(function (l, j) { l.y = top + j * step; }); }   // too many: spread evenly
    return list;
  }

  function svgLegend(svg, items, x0, y0, maxW, dot) {
    var ink = css('--ink'), x = 0, row = 0, g = svg.append('g').attr('transform', 'translate(' + x0 + ',' + y0 + ')');
    items.forEach(function (it) {
      var gg = g.append('g');
      if (dot) gg.append('circle').attr('cx', 5).attr('cy', 6).attr('r', 5).attr('fill', it.c);
      else gg.append('rect').attr('width', 26).attr('height', 11).attr('rx', 2).attr('y', 1).attr('fill', it.c).attr('stroke', ink).attr('stroke-opacity', 0.25).attr('stroke-width', 0.5);
      var lead = dot ? 14 : 31, t = gg.append('text').attr('x', lead).attr('y', 10.5).attr('font-size', 11).attr('fill', ink);
      labelText(t, it.t, fitLabel(svg, it.t, 11, maxW - lead - 4));
      var w = lead + t.node().getComputedTextLength() + 18;
      if (x > 0 && x + w > maxW) { x = 0; row++; }
      gg.attr('transform', 'translate(' + x + ',' + row * 20 + ')');
      x += w;
    });
    return (row + 1) * 20;
  }

  /* map */
  function drawMap() {
    var o = opt(), y = S.y1, cs = cats(o), feats = WORLD.features.filter(function (f) { return f.properties.continent !== 'Antarctica' && f.properties.continent !== 'Seven seas (open ocean)'; });
    var shown = S.region === 'World' ? feats : feats.filter(function (f) { return f.properties.continent === S.region; });
    var hgt = Math.round(W * 0.5), svg = svgFor(hgt + 60);
    var proj = d3.geoEqualEarth().fitExtent([[4, 4], [W - 4, hgt - 4]], { type: 'FeatureCollection', features: shown });
    var path = d3.geoPath(proj);
    var values = {}, list = withData();
    var anyRows = {};
    list.forEach(function (i) { var v = val(i, y); if (v != null) values[i] = v; anyRows[i] = 1; });
    var colour, legendItems = [];
    if (cs) {
      var cc = catColours(cs);
      colour = function (v) { var k = cs.findIndex(function (c) { return c.v === v; }); return k >= 0 ? cc[k] : css('--grey9'); };
      legendItems = cs.map(function (c, k) { return { c: cc[k], t: c.label }; });
    } else {
      var vs = Object.keys(values).map(function (k) { return values[k]; }).sort(d3.ascending);
      var ramp = inkRamp(), th = [], cols;
      if (/^Ratio/.test(o.unit || '')) {
        th = [0.7, 0.85, 0.95, 1.05, 1.15, 1.3];
        var p = pal(), mixA = d3.interpolateRgb(p[1], css('--stone')), mixB = d3.interpolateRgb(css('--stone'), p[0]);
        cols = [mixA(0), mixA(0.4), mixA(0.75), css('--stone'), mixB(0.25), mixB(0.6), mixB(1)];
      } else {
        var useLog = vs.length && vs[0] > 0 && vs[vs.length - 1] / vs[0] > 100 && ['Count', 'Currency', 'Quantity'].indexOf(o.type) >= 0;
        for (var q = 1; q < 7; q++) {
          var t = d3.quantile(vs, q / 7);
          if (t == null) continue;
          var r = +d3.format('.2~r')(t);
          if (th.indexOf(r) < 0 && (!th.length || r > th[th.length - 1])) th.push(r);
        }
        if (useLog && th.length < 3) th = d3.ticks(Math.log10(vs[0]), Math.log10(vs[vs.length - 1]), 5).map(function (e) { return Math.pow(10, e); });
        var step = (ramp.length - 1) / th.length;
        cols = d3.range(th.length + 1).map(function (k) { return ramp[Math.round(k * step)]; });
        if (o.type === 'Rank') cols = cols.slice().reverse();
      }
      var sc = d3.scaleThreshold().domain(th).range(cols);
      colour = function (v) { return sc(v); };
      legendItems = cols.map(function (c, k) {
        var lo = k === 0 ? null : th[k - 1], hi = k < th.length ? th[k] : null;
        return { c: c, t: lo == null ? '< ' + tick(o)(hi) : hi == null ? '≥ ' + tick(o)(lo) : tick(o)(lo) + ' to ' + tick(o)(hi) };
      });
    }
    var ranks = {};
    if (!cs) { var ord = Object.keys(values).sort(function (a, b) { return o.type === 'Rank' ? values[a] - values[b] : values[b] - values[a]; }); ord.forEach(function (i, k) { ranks[i] = k + 1; }); }
    var nWith = Object.keys(values).length;
    var g = svg.append('g');
    var notListed = isBinary();
    g.selectAll('path').data(shown).join('path').attr('class', 'country').attr('d', path)
      .attr('fill', function (f) {
        var v = values[f.id];
        if (v != null) return colour(v);
        if (notListed && cs) return colour(0);
        return 'url(#hatch)';
      })
      .attr('stroke', css('--bg')).attr('stroke-width', 0.4)
      .attr('tabindex', 0)
      .on('mousemove', function (ev, f) { showTip(ev, mapTip(f, values, ranks, nWith, cs, y)); d3.select(this).classed('hi', true).raise(); })
      .on('mouseleave', function () { hideTip(); d3.select(this).classed('hi', false); })
      .on('focus', function (ev, f) { var b = this.getBoundingClientRect(); showTip({ pageX: b.right + scrollX, pageY: b.top + scrollY }, mapTip(f, values, ranks, nWith, cs, y)); })
      .on('blur', hideTip)
      .on('keydown', function (ev, f) { if (ev.key === 'Enter') location.href = '/country/' + f.id + '/'; })
      .on('click', function (ev, f) {
        if (ev.pointerType === 'touch' && !this.classList.contains('tapped')) { d3.selectAll('.tapped').classed('tapped', false); this.classList.add('tapped'); showTip(ev, mapTip(f, values, ranks, nWith, cs, y)); return; }
        location.href = '/country/' + f.id + '/';
      });
    var items = legendItems.concat(notListed ? [] : [{ c: 'url(#hatch)', t: 'No data' }]);
    var mt = wrapFit(svg, (cs && isBinary() ? 'Status in ' : '') + y + (cs ? '' : ' · ' + unitShown(o)), 11, W - 20);
    multiText(svg, 10, hgt + 14, mt, 11, 14, { fill: css('--ink'), opacity: 0.65 });
    var lh = svgLegend(svg, items, 10, hgt + 10 + 14 * mt.length, W - 20, false);
    svg.attr('viewBox', '0 0 ' + W + ' ' + (hgt + 16 + 14 * mt.length + lh));
    E.legend.innerHTML = '';
  }
  function mapTip(f, values, ranks, nWith, cs, y) {
    var iso = f.id, v = values[iso], o = opt(), body;
    var nm = name(iso) !== iso ? name(iso) : f.properties.name;
    if (cs) {
      if (v == null && !isBinary()) body = '<div class="pc-val">No data in GAID wave 2 v1</div>';
      else {
        var lab = (cs.find(function (c) { return c.v === (v == null ? 0 : v); }) || { label: String(v) }).label;
        var ly = isBinary() ? listedYear(iso) : null;
        body = '<div class="pc-val">' + esc(lab) + (ly && v === 1 ? ' (' + ly + ')' : '') + '</div>';
      }
      return tipHead(nm, isBinary() ? 'Status in ' + y : String(y)) + body + tipNote(v != null ? noteFor(iso, isBinary() ? listedYear(iso) : y) : null);
    }
    if (v == null) {
      var a = ser()[iso];
      body = '<div class="pc-val">' + (a ? 'No data for ' + y : 'No data in GAID wave 2 v1' + (D.options.length > 1 ? ' for this breakdown' : '')) + '</div>' + (a ? spark(iso) : '');
      return tipHead(nm, String(y)) + body;
    }
    body = '<div class="pc-val">' + esc(fmt(v)) + '</div>' +
      '<div class="pc-sub">' + esc(unitShown(o)) + ' · ' + ordinal(ranks[iso]) + ' of ' + nWith + ' countries with data</div>' + spark(iso);
    return tipHead(nm, String(y)) + body + tipNote(noteFor(iso, y));
  }

  /* line */
  function drawLine() {
    var o = opt(), sel = S.sel.filter(function (i) { return ser()[i]; });
    if (!sel.length) return empty('No country selected. Use the panel on the left to add countries.');
    var y0 = S.y0, y1 = S.y1;
    var data = sel.map(function (i) {
      var pts = (ser()[i] || []).filter(function (p) { return p[0] >= y0 && p[0] <= y1; }).sort(function (a, b) { return a[0] - b[0]; });
      if (S.rel) {
        var base = pts.find(function (p) { return p[1] !== 0; });
        pts = base ? pts.filter(function (p) { return p[0] >= base[0]; }).map(function (p) { return [p[0], (p[1] / base[1] - 1) * 100]; }) : [];
      }
      return { iso: i, pts: pts };
    }).filter(function (d) { return d.pts.length; });
    if (!data.length) return empty('The selected countries have no data between ' + y0 + ' and ' + y1 + '.');
    var labels = data.length <= 12, hgt = Math.max(300, Math.min(440, W * 0.6)), svg = svgFor(hgt);
    var all = []; data.forEach(function (d) { d.pts.forEach(function (p) { all.push(p[1]); }); });
    var logOn = S.log && !S.rel && d3.min(all) > 0;
    var ext = d3.extent(all);
    var y = logOn ? d3.scaleLog().domain(ext).nice() : d3.scaleLinear().domain([Math.min(0, ext[0]), ext[1]]).nice();
    if (o.type === 'Rank') y = d3.scaleLinear().domain([ext[1], Math.min(1, ext[0])]).nice();
    var tf = S.rel ? function (v) { return (v > 0 ? '+' : '') + (Math.abs(v) >= 1e6 ? sci(v) : NF3.format(v)) + '%'; } : tick(o);
    // the title sits on its own line(s) above the plot; the margins come from measured label widths
    var ttl = S.rel ? 'Relative change since the first year shown (%)' : unitShown(o) + (logOn ? ' (logarithmic scale)' : '');
    var tlines = wrapFit(svg, ttl, 11, W - 8);
    var crowd = data.length > MANY;
    var nlines = labels ? [] : wrapFit(svg, crowd ? data.length + ' countries, coloured by World Bank region. Point at a line to pick out one country' : data.length + ' countries: labels hidden; the map and table show every country', 11, W - 8);
    var M = { t: 14 * (tlines.length + nlines.length) + 14, r: 20, b: 34, l: 0 };
    y.range([hgt - M.b, M.t]);
    var yt = fitTicks(svg, y, tf, false, 11);
    M.l = Math.ceil(d3.max(yt, function (v) { return tw(svg, tf(v), 11, 'sans-serif'); }) || 20) + 14;
    var nameW = labels ? d3.max(data, function (d) { return tw(svg, name(d.iso), 11.5); }) : 0;
    if (labels) M.r = Math.min(nameW + 16, Math.max(60, W * 0.38));
    var x = d3.scaleLinear().domain([y0, y1]).range([M.l, W - M.r]);
    var xt = fitTicks(svg, x, function (v) { return String(Math.round(v)); }, true, 11).filter(function (v) { return v === Math.round(v); });
    var xa = d3.axisBottom(x).tickValues(xt).tickFormat(d3.format('d'));
    svg.append('g').attr('transform', 'translate(0,' + (hgt - M.b) + ')').call(xa).call(axisStyle);
    var ya = d3.axisLeft(y).tickValues(yt).tickFormat(tf).tickSize(-(W - M.l - M.r));
    svg.append('g').attr('transform', 'translate(' + M.l + ',0)').call(ya).call(axisStyle).call(function (g) { g.selectAll('.tick line').attr('stroke-opacity', 0.08); g.select('.domain').remove(); });
    multiText(svg, 4, 11, tlines, 11, 14, { fill: css('--ink'), opacity: 0.6 });
    var line = d3.line().x(function (p) { return x(p[0]); }).y(function (p) { return y(p[1]); });
    var gl = svg.append('g');
    data.forEach(function (d) {
      var c = colourOf(d.iso);
      var gg = gl.append('g').attr('class', 'ser').attr('data-iso', d.iso).style('color', c);
      gg.append('path').attr('class', 'line').attr('d', line(d.pts)).attr('stroke', c).attr('fill', 'none').attr('stroke-width', crowd ? 1.1 : 2).attr('stroke-opacity', crowd ? 0.5 : 1);
      if (crowd && d.pts.length >= 2) return;
      gg.selectAll('circle').data(d.pts.length < 3 ? d.pts : [d.pts[d.pts.length - 1]]).join('circle')
        .attr('cx', function (p) { return x(p[0]); }).attr('cy', function (p) { return y(p[1]); }).attr('r', 3.5).attr('fill', c);
    });
    if (labels) {
      var lab = placeLabels(data.map(function (d) { var p = d.pts[d.pts.length - 1]; return { iso: d.iso, y: y(p[1]), x: x(p[0]) }; }), 15, M.t, hgt - M.b - 8);
      lab.forEach(function (l) {
        labelText(svg.append('text').attr('class', 'dlabel').attr('x', W - M.r + 8).attr('y', l.y + 4).attr('font-size', 11.5).attr('fill', css('--ink')), name(l.iso), fitLabel(svg, name(l.iso), 11.5, M.r - 10));
        svg.append('line').attr('x1', l.x + 4).attr('x2', W - M.r + 5).attr('y1', y(data.find(function (d) { return d.iso === l.iso; }).pts.slice(-1)[0][1])).attr('y2', l.y)
          .attr('stroke', colourOf(l.iso)).attr('stroke-opacity', 0.5).attr('stroke-width', 0.8);
      });
    } else {
      multiText(svg, 4, 11 + 14 * tlines.length, nlines, 11, 14, { fill: css('--ink'), opacity: 0.6 });
    }
    var guide = svg.append('line').attr('class', 'guide').attr('y1', M.t).attr('y2', hgt - M.b).attr('stroke', css('--ink')).attr('stroke-opacity', 0.45).attr('stroke-dasharray', '3 3').style('display', 'none');
    var dots = svg.append('g');
    var yrs = d3.range(y0, y1 + 1);
    function at(yy, py) {
      guide.style('display', null).attr('x1', x(yy)).attr('x2', x(yy));
      var rows = data.map(function (d) { var p = d.pts.find(function (q) { return q[0] === yy; }); return { iso: d.iso, v: p ? p[1] : null }; });
      var near = null, best = 1e9;
      if (py != null) rows.forEach(function (r) { if (r.v != null && Math.abs(y(r.v) - py) < best) { best = Math.abs(y(r.v) - py); near = r.iso; } });
      var pick = near && best < (crowd ? 14 : 30) ? near : null;
      dots.selectAll('circle').data(rows.filter(function (r) { return r.v != null && (!crowd || r.iso === pick); })).join('circle').attr('cx', x(yy)).attr('cy', function (r) { return y(r.v); }).attr('r', 4.5)
        .attr('fill', function (r) { return colourOf(r.iso); }).attr('stroke', css('--bg')).attr('stroke-width', 1.5);
      gl.selectAll('.ser').attr('opacity', function () { return pick && this.getAttribute('data-iso') !== pick ? (crowd ? 0.12 : 0.2) : 1; })
        .select('path').attr('stroke-width', function () { return crowd && this.parentNode.getAttribute('data-iso') === pick ? 2.6 : (crowd ? 1.1 : 2); })
        .attr('stroke-opacity', function () { return crowd && this.parentNode.getAttribute('data-iso') !== pick ? 0.5 : 1; });
      if (pick) gl.select('.ser[data-iso="' + pick + '"]').raise();
      rows.sort(function (a, b) { if (a.v == null) return 1; if (b.v == null) return -1; return o.type === 'Rank' ? a.v - b.v : b.v - a.v; });
      if (crowd) {
        var withV = rows.filter(function (r) { return r.v != null; }), rk = {};
        withV.forEach(function (r, k) { rk[r.iso] = k + 1; });
        var top = withV.slice(0, 5), pr = pick ? withV.find(function (r) { return r.iso === pick; }) : null;
        var line1 = function (r, b) { return '<tr' + (b ? ' style="font-weight:600"' : '') + '><td><span class="k" style="background:' + colourOf(r.iso) + '"></span>' + rk[r.iso] + '. ' + esc(name(r.iso)) + '</td><td class="n">' + esc(S.rel ? (r.v > 0 ? '+' : '') + NF3.format(r.v) + '%' : fmt(r.v)) + '</td></tr>'; };
        return tipHead(String(yy), S.rel ? 'Relative change since the first year shown' : unitShown(o)) + '<table>' + (pr ? line1(pr, true) + '<tr><td colspan="2" class="pc-note">Highest values</td></tr>' : '') +
          top.map(function (r) { return line1(r, false); }).join('') + '</table><div class="pc-note">' + withV.length + ' of ' + rows.length + ' countries have a value in ' + yy + '</div>';
      }
      var t = '<table>' + rows.map(function (r) {
        var n = r.v != null ? noteFor(r.iso, yy) : null;
        return '<tr' + (r.iso === near && best < 30 ? ' style="font-weight:600"' : '') + '><td><span class="k" style="background:' + colourOf(r.iso) + '"></span>' + esc(name(r.iso)) + '</td><td class="n">' +
          (r.v == null ? 'No data' : esc(S.rel ? (r.v > 0 ? '+' : '') + NF3.format(r.v) + '%' : fmt(r.v))) + '</td></tr>' + (n && rows.length <= 4 ? '<tr><td colspan="2" class="pc-note">' + esc(String(n).charAt(0).toUpperCase() + String(n).slice(1)) + '</td></tr>' : '');
      }).join('') + '</table>';
      return tipHead(String(yy), S.rel ? 'Relative change since the first year shown' : unitShown(o)) + t;
    }
    var cur = y1;
    var ov = svg.append('rect').attr('x', M.l).attr('y', M.t).attr('width', W - M.l - M.r).attr('height', hgt - M.t - M.b).attr('fill', 'transparent').attr('tabindex', 0)
      .attr('aria-label', 'Line chart. Use the left and right arrow keys to move between years.')
      .on('mousemove', function (ev) { var pt = d3.pointer(ev); cur = Math.round(x.invert(pt[0])); cur = Math.max(y0, Math.min(y1, cur)); showTip(ev, at(cur, pt[1])); })
      .on('mouseleave', function () { hideTip(); guide.style('display', 'none'); dots.selectAll('*').remove(); gl.selectAll('.ser').attr('opacity', 1).select('path').attr('stroke-width', crowd ? 1.1 : 2).attr('stroke-opacity', crowd ? 0.5 : 1); })
      .on('keydown', function (ev) {
        if (ev.key !== 'ArrowLeft' && ev.key !== 'ArrowRight') return;
        ev.preventDefault(); cur = Math.max(y0, Math.min(y1, cur + (ev.key === 'ArrowRight' ? 1 : -1)));
        var b = this.getBoundingClientRect(); showTip({ pageX: b.left + scrollX + (x(cur) - M.l) * b.width / (W - M.l - M.r), pageY: b.top + scrollY + 20 }, at(cur));
      }).on('blur', function () { hideTip(); guide.style('display', 'none'); });
    void yrs; void ov;
    if (crowd) { var lgh = svgLegend(svg, regionLegend(), 4, hgt + 6, W - 8, true); svg.attr('viewBox', '0 0 ' + W + ' ' + (hgt + 10 + lgh)); }
    E.legend.innerHTML = '';
  }

  /* slope */
  function drawSlope() {
    var o = opt(), y0 = S.y0, y1 = S.y1;
    if (y0 === y1) return empty('Choose two different years on the timeline.');
    var rows = S.sel.map(function (i) { return { iso: i, a: val(i, y0), b: val(i, y1) }; }).filter(function (r) { return r.a != null && r.b != null; });
    var missing = S.sel.filter(function (i) { return !rows.some(function (r) { return r.iso === i; }); });
    if (!rows.length) return empty('None of the selected countries has data for both ' + y0 + ' and ' + y1 + '. Choose other years or countries.');
    var hgt = 440, svg = svgFor(hgt), few = rows.length <= 12;
    var foot = wrapFit(svg, unitShown(o) + (S.log && d3.min(rows, function (r) { return Math.min(r.a, r.b); }) > 0 ? ' (logarithmic scale)' : '') + (missing.length ? ' · not shown, no data for both years: ' + (missing.length > 12 ? missing.length + ' countries' : missing.map(name).join(', ')) : ''), 11, W - 8);
    // labels: "name  value" on the left and "value  name" on the right; the value is dropped and the name shortened when the side is too narrow
    var side = Math.max(70, W * 0.36), showVal = true;
    if (few) {
      var need = d3.max(rows, function (r) { return tw(svg, name(r.iso) + '  ' + fmt(Math.abs(r.a) > Math.abs(r.b) ? r.a : r.b), 11.5); }) + 14;
      if (need > side) showVal = W >= 600;
      var need2 = showVal ? need : d3.max(rows, function (r) { return tw(svg, name(r.iso), 11.5); }) + 14;
      side = Math.min(side, need2);
    } else side = 30;
    var M = { t: 30, r: side, b: 14 * foot.length + 18, l: side };
    var all = []; rows.forEach(function (r) { all.push(r.a, r.b); });
    var logOn = S.log && d3.min(all) > 0;
    var y = (logOn ? d3.scaleLog().domain(d3.extent(all)) : d3.scaleLinear().domain([Math.min(0, d3.min(all)), d3.max(all)])).nice().range([hgt - M.b, M.t]);
    if (o.type === 'Rank') y = d3.scaleLinear().domain([d3.max(all), Math.min(1, d3.min(all))]).range([hgt - M.b, M.t]);
    var xa = M.l, xb = W - M.r, ink = css('--ink');
    [[xa, y0], [xb, y1]].forEach(function (c) {
      svg.append('line').attr('x1', c[0]).attr('x2', c[0]).attr('y1', M.t).attr('y2', hgt - M.b).attr('stroke', ink).attr('stroke-opacity', 0.2);
      svg.append('text').attr('x', c[0]).attr('y', 16).attr('text-anchor', 'middle').attr('font-size', 12).attr('font-weight', 600).attr('fill', ink).text(c[1]);
    });
    var L = placeLabels(rows.map(function (r) { return { iso: r.iso, y: y(r.a), v: r.a }; }), 15, 28, hgt - M.b + 8), R = placeLabels(rows.map(function (r) { return { iso: r.iso, y: y(r.b), v: r.b }; }), 15, 28, hgt - M.b + 8);
    var crowd = rows.length > MANY;
    rows.forEach(function (r) {
      var c = colourOf(r.iso);
      var g = svg.append('g').attr('class', 'ser').style('color', c).style('cursor', 'pointer');
      g.append('line').attr('class', 'line').attr('x1', xa).attr('x2', xb).attr('y1', y(r.a)).attr('y2', y(r.b)).attr('stroke', c).attr('stroke-width', crowd ? 1.1 : 2).attr('stroke-opacity', crowd ? 0.5 : 1);
      g.append('line').attr('x1', xa).attr('x2', xb).attr('y1', y(r.a)).attr('y2', y(r.b)).attr('stroke', 'transparent').attr('stroke-width', crowd ? 6 : 12);
      g.append('circle').attr('cx', xa).attr('cy', y(r.a)).attr('r', crowd ? 2 : 4).attr('fill', c);
      g.append('circle').attr('cx', xb).attr('cy', y(r.b)).attr('r', crowd ? 2 : 4).attr('fill', c);
      g.on('mousemove', function (ev) {
        var d = r.b - r.a, pc = r.a !== 0 ? d / Math.abs(r.a) * 100 : null;
        showTip(ev, tipHead(name(r.iso), y0 + ' to ' + y1) + '<table><tr><td>' + y0 + '</td><td class="n">' + esc(fmt(r.a)) + '</td></tr><tr><td>' + y1 + '</td><td class="n">' + esc(fmt(r.b)) +
          '</td></tr><tr><td>Absolute change</td><td class="n">' + (d > 0 ? '+' : '') + esc(kind(o) === 'pct' ? NF3.format(d) + ' points' : fmt(d)) + '</td></tr>' +
          (pc != null && kind(o) !== 'rank' ? '<tr><td>Relative change</td><td class="n">' + (pc > 0 ? '+' : '') + NF3.format(pc) + '%</td></tr>' : '') + '</table>');
        svg.selectAll('.ser').attr('opacity', crowd ? 0.12 : 0.2); d3.select(this).attr('opacity', 1).raise().select('.line').attr('stroke-width', crowd ? 2.6 : 2).attr('stroke-opacity', 1);
      }).on('mouseleave', function () { hideTip(); svg.selectAll('.ser').attr('opacity', 1).select('.line').attr('stroke-width', crowd ? 1.1 : 2).attr('stroke-opacity', crowd ? 0.5 : 1); });
    });
    if (few) {
      function sideLabel(l, left) {
        var full = left ? name(l.iso) + '  ' + fmt(l.v) : fmt(l.v) + '  ' + name(l.iso), room = side - 14, shown;
        if (showVal) shown = left ? fitLabel(svg, name(l.iso), 11.5, room - tw(svg, '  ' + fmt(l.v), 11.5)) + '  ' + fmt(l.v) : fmt(l.v) + '  ' + fitLabel(svg, name(l.iso), 11.5, room - tw(svg, fmt(l.v) + '  ', 11.5));
        else shown = fitLabel(svg, name(l.iso), 11.5, room);
        labelText(svg.append('text').attr('x', left ? xa - 10 : xb + 10).attr('y', l.y + 4).attr('text-anchor', left ? 'end' : 'start').attr('font-size', 11.5).attr('fill', ink), full, shown);
      }
      L.forEach(function (l) { sideLabel(l, true); });
      R.forEach(function (l) { sideLabel(l, false); });
    }
    multiText(svg, W / 2, hgt - M.b + 30, foot, 11, 14, { 'text-anchor': 'middle', fill: ink, opacity: 0.6 });
    svg.attr('viewBox', '0 0 ' + W + ' ' + (hgt + 18));
    if (crowd) { var lgh = svgLegend(svg, regionLegend(), 4, hgt + 22, W - 8, true); svg.attr('viewBox', '0 0 ' + W + ' ' + (hgt + 26 + lgh)); }
    E.legend.innerHTML = '';
  }

  /* bar (ranked) */
  function drawBar() {
    var o = opt(), y = S.y1;
    var pool = S.all ? withData() : S.sel;
    var rows = pool.map(function (i) { return { iso: i, v: val(i, y) }; }).filter(function (r) { return r.v != null; });
    if (!rows.length) return empty(S.all ? 'No data for ' + y + '.' : 'None of the selected countries has data for ' + y + '. Choose another year or add countries.');
    var rk = o.type === 'Rank';
    rows.sort(function (a, b) { return rk ? a.v - b.v : b.v - a.v; });
    var allRows = withData().map(function (i) { return { iso: i, v: val(i, y) }; }).filter(function (r) { return r.v != null; }).sort(function (a, b) { return rk ? a.v - b.v : b.v - a.v; });
    var pos = {}; allRows.forEach(function (r, k) { pos[r.iso] = k + 1; });
    var vals = rows.map(function (r) { return r.v; });
    var logOn = S.log && d3.min(vals) > 0 && !rk;
    var bh = 22, svg = svgFor(100), ink = css('--ink');
    var tlines = wrapFit(svg, unitShown(o) + ', ' + y + (logOn ? ' (logarithmic scale)' : '') + (rk ? ' (longer bar = higher position)' : ''), 11, W - 8);
    var nameW = d3.max(rows, function (r) { return tw(svg, name(r.iso), 11.5); }), valW = d3.max(rows, function (r) { return tw(svg, fmt(r.v), 11); });
    var M = { t: 14 * tlines.length + 10, r: Math.min(valW + 14, W * 0.3), b: 10, l: Math.min(nameW + 14, W * 0.4) }, hgt = M.t + rows.length * bh + M.b;
    svg.attr('viewBox', '0 0 ' + W + ' ' + hgt);
    var x = logOn ? d3.scaleLog().domain([d3.min(vals) / 2, d3.max(vals)]) : d3.scaleLinear().domain([Math.min(0, d3.min(vals)), d3.max(vals)]);
    if (rk) x = d3.scaleLinear().domain([d3.max(vals) + 1, 0]);
    x.range([M.l, W - M.r]);
    multiText(svg, 4, 12, tlines, 11, 14, { fill: ink, opacity: 0.6 });
    var g = svg.selectAll('g.b').data(rows).join('g').attr('class', 'b').attr('transform', function (d, k) { return 'translate(0,' + (M.t + k * bh) + ')'; }).style('cursor', 'pointer');
    var x0 = logOn ? x.domain()[0] : rk ? x.domain()[0] : 0;
    g.append('rect').attr('class', 'bar').attr('x', function (d) { return Math.min(x(x0), x(d.v)); }).attr('y', 3).attr('height', bh - 6)
      .attr('width', function (d) { return Math.max(1, Math.abs(x(d.v) - x(x0))); }).attr('rx', 3)
      .attr('fill', function (d) { return S.all && S.sel.indexOf(d.iso) >= 0 ? css('--hl') : ink; }).attr('fill-opacity', function (d) { return S.all && S.sel.indexOf(d.iso) >= 0 ? 1 : 0.55; });
    g.append('text').attr('x', M.l - 8).attr('y', bh / 2 + 4).attr('text-anchor', 'end').attr('font-size', 11.5).attr('fill', ink).each(function (d) { labelText(d3.select(this), name(d.iso), fitLabel(svg, name(d.iso), 11.5, M.l - 12)); });
    g.append('text').attr('x', function (d) { return Math.max(x(d.v), x(x0)) + 6; }).attr('y', bh / 2 + 4).attr('font-size', 11).attr('fill', ink).attr('opacity', 0.8).text(function (d) { return fmt(d.v); });
    g.on('mousemove', function (ev, d) {
      d3.select(this).select('rect').attr('fill', css('--hl')).attr('fill-opacity', 1);
      showTip(ev, tipHead(name(d.iso), String(y)) + '<div class="pc-val">' + esc(fmt(d.v)) + '</div><div class="pc-sub">' + esc(unitShown(o)) + (rk ? '' : ' · ' + ordinal(pos[d.iso]) + ' of ' + allRows.length + ' countries with data') + '</div>' + tipNote(noteFor(d.iso, y)));
    }).on('mouseleave', function (ev, d) { hideTip(); d3.select(this).select('rect').attr('fill', S.all && S.sel.indexOf(d.iso) >= 0 ? css('--hl') : ink).attr('fill-opacity', S.all && S.sel.indexOf(d.iso) >= 0 ? 1 : 0.55); })
      .on('click', function (ev, d) { if (S.all) toggle(d.iso); });
    E.legend.innerHTML = '';
  }

  /* table */
  function drawTable() {
    var o = opt(), cs = cats(o), y0 = S.y0, y1 = S.y1, two = !cs && y0 !== y1;
    var isos = withData();
    if (isBinary()) WORLD.features.forEach(function (f) { if (isos.indexOf(f.id) < 0 && C[f.id]) isos.push(f.id); });
    var rows = isos.map(function (i) {
      var r = { iso: i, n: name(i), b: val(i, y1) };
      if (two) { r.a = val(i, y0); r.d = r.a != null && r.b != null ? r.b - r.a : null; r.p = r.d != null && r.a !== 0 ? r.d / Math.abs(r.a) * 100 : null; }
      return r;
    }).filter(function (r) { return r.b != null || r.a != null || isBinary(); });
    var cols = [{ k: 'n', t: 'Country' }];
    if (cs) cols.push({ k: 'b', t: isBinary() ? 'Status in ' + y1 : 'Status, ' + y1 });
    else if (two) cols.push({ k: 'a', t: String(y0) }, { k: 'b', t: String(y1) }, { k: 'd', t: 'Absolute change' }, { k: 'p', t: 'Relative change' });
    else cols.push({ k: 'b', t: String(y1) });
    var sk = S.tsort || (cs ? 'n' : 'b'), asc = S.tsort ? S.tasc : (cs || o.type === 'Rank');
    rows.sort(function (p, q) {
      var a = p[sk], b = q[sk];
      if (sk === 'n') return asc ? a.localeCompare(b) : b.localeCompare(a);
      if (a == null) return 1; if (b == null) return -1; return asc ? a - b : b - a;
    });
    var sel = rows.filter(function (r) { return S.sel.indexOf(r.iso) >= 0; }), rest = rows.filter(function (r) { return S.sel.indexOf(r.iso) < 0; });
    E.chart.innerHTML = '';
    var t = h('table', { class: 'data' }), thead = h('thead'), tr = h('tr');
    cols.forEach(function (c) {
      tr.appendChild(h('th', { class: c.k === 'n' ? '' : 'num', text: c.t + (sk === c.k ? (asc ? ' ▲' : ' ▼') : ''), tabindex: 0, 'aria-sort': sk === c.k ? (asc ? 'ascending' : 'descending') : 'none',
        onclick: function () { if (S.tsort === c.k) S.tasc = !S.tasc; else { S.tsort = c.k; S.tasc = c.k === 'n'; } drawTable(); } }));
    });
    thead.appendChild(tr); t.appendChild(thead);
    var tb = h('tbody');
    function cell(r, k) {
      var v = r[k];
      if (k === 'n') return h('td', {}, [h('a', { href: '/country/' + r.iso + '/', text: r.n })]);
      if (cs) { var lab = v == null ? (isBinary() ? cs[1].label : 'No data') : (cs.find(function (c) { return c.v === v; }) || { label: String(v) }).label;
        var ly = isBinary() && v === 1 ? listedYear(r.iso) : null; return h('td', { text: lab + (ly ? ' (' + ly + ')' : '') }); }
      if (v == null) return h('td', { class: 'num', text: '' });
      if (k === 'p') return h('td', { class: 'num', text: (v > 0 ? '+' : '') + NF3.format(v) + '%' });
      if (k === 'd') return h('td', { class: 'num', text: (v > 0 ? '+' : '') + (kind(o) === 'pct' ? NF3.format(v) + ' pts' : fmt(v)) });
      return h('td', { class: 'num', text: fmt(v), title: noteFor(r.iso, k === 'a' ? y0 : y1) || '' });
    }
    sel.concat(rest).forEach(function (r) {
      var row = h('tr', { class: S.sel.indexOf(r.iso) >= 0 ? 'sel' : '' });
      cols.forEach(function (c) { row.appendChild(cell(r, c.k)); });
      tb.appendChild(row);
    });
    t.appendChild(tb);
    E.chart.appendChild(h('div', { class: 'tbl-wrap table-scroll' }, [t]));
    E.legend.innerHTML = '<span class="muted">' + rows.length + ' countries and territories · ' + esc(unitShown(o)) + (sel.length ? ' · selected countries listed first' : '') + '</span>';
  }

  /* scatter (decision D10) */
  function drawScatter() {
    var P = PAIRS[S.pair], X = PARTNER[P.x_indicator], Y = PARTNER[P.y_indicator];
    if (!X || !Y) { empty('Loading…'); loadPair(P).then(render); return; }
    function keyFor(Dx, metric) { var o = Dx.options.find(function (q) { return q.metric === metric; }); return o ? o.key : 'm0'; }
    var kx = keyFor(X, P.x_metric), ky = keyFor(Y, P.y_metric);
    var xs = X.series[kx], ys = Y.series[ky], pts = [];
    Object.keys(xs).forEach(function (i) {
      var a = (xs[i] || []).find(function (p) { return p[0] === +P.x_year; }), b = (ys[i] || []).find(function (p) { return p[0] === +P.y_year; });
      if (a && b) pts.push({ iso: i, x: a[1], y: b[1], r: (C[i] || {}).r || 'Not classified' });
    });
    var hgt = Math.max(320, Math.min(480, W * 0.62)), svg = svgFor(hgt + 40), ink = css('--ink');
    var lx = S.logx && d3.min(pts, function (p) { return p.x; }) > 0, ly = S.logy && d3.min(pts, function (p) { return p.y; }) > 0;
    var ox = X.options.find(function (q) { return q.key === kx; }), oy = Y.options.find(function (q) { return q.key === ky; });
    var txf = tick(ox), tyf = tick(oy);
    // axis titles are wrapped to the plot size; the x title sits below the tick labels, the y title left of them
    var xtl = wrapFit(svg, X.title + ', ' + P.x_year + ' (' + unitShown(ox) + ')' + (lx ? ', log' : ''), 11.5, W - 24 - (W < 600 ? 100 : 150));
    var M = { t: 20, r: 24, b: 28 + 14 * xtl.length + 8, l: 0 };
    var y = (ly ? d3.scaleLog() : d3.scaleLinear()).domain(d3.extent(pts, function (p) { return p.y; })).nice().range([hgt - M.b - 9, M.t + 9]);   // 9 px inset: no dot sits on an axis
    var yt = fitTicks(svg, y, tyf, false, 11);
    var ytl = wrapFit(svg, Y.title + ', ' + P.y_year + (ly ? ', log' : ''), 11.5, hgt - M.b - M.t);
    var tickW = Math.ceil(d3.max(yt, function (v) { return tw(svg, tyf(v), 11, 'sans-serif'); }) || 20);
    M.l = 15 * ytl.length + 10 + tickW + 10;
    var x = (lx ? d3.scaleLog() : d3.scaleLinear()).domain(d3.extent(pts, function (p) { return p.x; })).nice().range([M.l + 9, W - M.r - 9]);
    var xt = fitTicks(svg, x, txf, true, 11);
    var firstX = xt.length ? x(d3.min(xt)) - tw(svg, txf(d3.min(xt)), 11, 'sans-serif') / 2 : W;
    if (firstX < M.l - 2) yt = yt.filter(function (v) { return y(v) < hgt - M.b - 14; });
    svg.append('g').attr('transform', 'translate(0,' + (hgt - M.b) + ')').call(d3.axisBottom(x).tickValues(xt).tickFormat(txf).tickSize(-(hgt - M.t - M.b))).call(axisStyle).call(function (g) { g.selectAll('.tick line').attr('stroke-opacity', 0.08); });
    svg.append('g').attr('transform', 'translate(' + M.l + ',0)').call(d3.axisLeft(y).tickValues(yt).tickFormat(tyf).tickSize(-(W - M.l - M.r))).call(axisStyle).call(function (g) { g.selectAll('.tick line').attr('stroke-opacity', 0.08); });
    multiText(svg, M.l <= (W < 600 ? 100 : 150) ? (M.l + W - M.r) / 2 : W / 2, hgt - M.b + 34, xtl, 11.5, 14, { 'text-anchor': 'middle', fill: ink });
    var cy = (hgt - M.b + M.t) / 2, yg = svg.append('g').attr('transform', 'translate(14,' + cy + ') rotate(-90)');
    ytl.forEach(function (l, k) { yg.append('text').attr('x', 0).attr('y', k * 15).attr('text-anchor', 'middle').attr('font-size', 11.5).attr('fill', ink).text(l); });
    var regions = []; Object.keys(C).forEach(function (i) { var r = C[i].r; if (r && regions.indexOf(r) < 0) regions.push(r); }); regions.sort();
    var rc = {}; regions.forEach(function (r, k) { rc[r] = k < 7 ? pal()[k] : css('--grey9'); });
    function rcol(r) { return rc[r] || css('--grey9'); }
    svg.append('g').selectAll('circle').data(pts).join('circle').attr('cx', function (p) { return x(p.x); }).attr('cy', function (p) { return y(p.y); }).attr('r', 5)
      .attr('fill', function (p) { return rcol(p.r); }).attr('fill-opacity', 0.85).attr('stroke', css('--bg')).attr('stroke-width', 1.5).style('cursor', 'pointer')
      .on('mousemove', function (ev, p) {
        showTip(ev, '<div class="pc-head"><b>' + esc(name(p.iso)) + '</b><span>' + esc(p.r) + '</span></div><table><tr><td>' + esc(X.title) + ', ' + P.x_year + '</td><td class="n">' + esc(fmt(p.x, ox)) +
          '</td></tr><tr><td>' + esc(Y.title) + ', ' + P.y_year + '</td><td class="n">' + esc(fmt(p.y, oy)) + '</td></tr></table>');
      }).on('mouseleave', hideTip).on('click', function (ev, p) { toggle(p.iso); });
    // selected points: each label takes the nearest position that touches no dot, no ring, no other label and stays
    // inside the plot; a label set away from its dot gets a thin leader line (decision D34)
    var dotsXY = pts.map(function (p) { return [x(p.x), y(p.y), 6.5]; });
    var selPts = pts.filter(function (p) { return S.sel.indexOf(p.iso) >= 0; });
    selPts.forEach(function (p) { dotsXY.push([x(p.x), y(p.y), 9]); });
    var boxes = [];
    function hitsDot(b) { return dotsXY.some(function (d) { var nx = Math.max(b[0], Math.min(d[0], b[2])), ny = Math.max(b[1], Math.min(d[1], b[3])); return (nx - d[0]) * (nx - d[0]) + (ny - d[1]) * (ny - d[1]) < d[2] * d[2]; }); }
    function hitsBox(b) { return boxes.some(function (q) { return !(b[2] + 3 < q[0] || q[2] + 3 < b[0] || b[3] + 2 < q[1] || q[3] + 2 < b[1]); }); }
    var leaders = [];
    function segDist(px, py, ax, ay, bx, by) { var vx = bx - ax, vy = by - ay, L = vx * vx + vy * vy, t = L ? Math.max(0, Math.min(1, ((px - ax) * vx + (py - ay) * vy) / L)) : 0; return Math.hypot(ax + t * vx - px, ay + t * vy - py); }
    var strict = true;
    function lineHits(ax, ay, bx, by, ox, oy) {   // a leader line may not cross another ring or label, nor (first try) another dot
      if (strict !== 'none' && dotsXY.some(function (d) { return !(d[0] === ox && d[1] === oy) && (strict === true || d[2] > 8) && segDist(d[0], d[1], ax, ay, bx, by) < d[2] - 1; })) return true;
      return boxes.some(function (q) { for (var k = 0; k <= 20; k++) { var px = ax + (bx - ax) * k / 20, py = ay + (by - ay) * k / 20; if (px > q[0] - 2 && px < q[2] + 2 && py > q[1] - 2 && py < q[3] + 2) return true; } return false; });
    }
    var dirs32 = d3.range(32).map(function (k) { var a = k * Math.PI / 16; return [Math.cos(a), Math.sin(a)]; });
    var dirs = d3.range(16).map(function (k) { var a = -Math.PI / 4 + k * Math.PI / 8; return [Math.cos(a), Math.sin(a)]; });   // starts up-right
    selPts.slice().sort(function (a, b) {   // the most crowded dots are labelled first
      function crowd(p) { var cx = x(p.x), cy = y(p.y); return dotsXY.filter(function (d) { return Math.abs(d[0] - cx) < 40 && Math.abs(d[1] - cy) < 40; }).length; }
      return crowd(b) - crowd(a);
    }).forEach(function (p) {
      var cx = x(p.x), cy = y(p.y), nw = tw(svg, name(p.iso), 11.5), hh = 16, best = null;   // full glyph box of 11.5 px text
      svg.append('circle').attr('cx', cx).attr('cy', cy).attr('r', 8).attr('fill', 'none').attr('stroke', ink).attr('stroke-width', 1.2);
      function search(far) { return (far ? d3.range(150, Math.max(W, hgt), 15) : [12, 20, 30, 42, 56, 72, 90, 110, 135]).some(function (dist) {
        return (far ? dirs32 : dirs).some(function (dv) {
          // the box edge nearest the dot sits dist pixels away along the direction
          var bx = dv[0] > 0.3 ? cx + dv[0] * dist : dv[0] < -0.3 ? cx + dv[0] * dist - nw : cx - nw / 2;
          var by = dv[1] > 0.3 ? cy + dv[1] * dist : dv[1] < -0.3 ? cy + dv[1] * dist - hh : cy - hh / 2 + dv[1] * dist;
          var b = [bx, by, bx + nw, by + hh];
          if (b[0] < M.l + 2 || b[2] > W - M.r - 2 || b[1] < 2 || b[3] > hgt - M.b - 2) return false;
          if (hitsDot(b) || hitsBox(b)) return false;
          var nx = Math.max(b[0], Math.min(cx, b[2])), ny = Math.max(b[1], Math.min(cy, b[3])), dd = Math.hypot(nx - cx, ny - cy);
          if (dd > 16 && lineHits(cx + (nx - cx) * 9 / dd, cy + (ny - cy) * 9 / dd, nx, ny, cx, cy)) return false;
          best = b; return true;
        });
      }); }
      strict = true; search();
      if (!best) { strict = false; search(); }
      if (!best) { strict = 'none'; search(); }
      if (!best) { strict = true; search(true); }    // crowded corner: look further across the whole plot
      if (!best) { strict = false; search(true); }
      if (!best) { strict = 'none'; search(true); }   // last resort: the leader line may pass a ring, the label still covers nothing
      if (!best) return;   // no free place anywhere near: the ring stays and the tooltip names the country
      boxes.push(best);
      var nx = Math.max(best[0], Math.min(cx, best[2])), ny = Math.max(best[1], Math.min(cy, best[3])), dd = Math.hypot(nx - cx, ny - cy);
      if (dd > 16) svg.append('line').attr('x1', cx + (nx - cx) * 9 / dd).attr('y1', cy + (ny - cy) * 9 / dd).attr('x2', nx).attr('y2', ny)
        .attr('stroke', ink).attr('stroke-opacity', 0.45).attr('stroke-width', 0.8);
      svg.append('text').attr('x', best[0]).attr('y', best[3] - 4).attr('font-size', 11.5).attr('fill', ink)
        .attr('stroke', css('--bg')).attr('stroke-width', 3).attr('stroke-linejoin', 'round').attr('paint-order', 'stroke').text(name(p.iso));
    });
    var lx0 = W < 600 ? 4 : M.l, lh = svgLegend(svg, regions.map(function (r) { return { c: rc[r], t: r }; }), lx0, hgt + 6, W - lx0 - 6, true);
    svg.attr('viewBox', '0 0 ' + W + ' ' + (hgt + 12 + lh));
    E.legend.innerHTML = '<span class="muted">' + pts.length + ' countries with values on both indicators. Colour shows the World Bank region. No fitted line or correlation is drawn: the chart describes the pattern and does not test it. Click a point to label it.</span>';
  }
  function loadPair(P) {
    var need = [P.x_indicator, P.y_indicator].filter(function (id) { return !PARTNER[id]; });
    return Promise.all(need.map(function (id) {
      if (id === D.id) { PARTNER[id] = D; return null; }
      var slug = (window.GAID_SLUGS || {})[id];
      return fetch('/data/indicators/' + slug + '.json' + VQ).then(function (r) { return r.json(); }).then(function (j) { PARTNER[id] = j; });
    }));
  }

  /* ── render ────────────────────────────────────────────────── */
  function drawOnly() {
    hideTip();
    W = Math.max(340, Math.min(1100, E.chart.clientWidth || 900));
    var t = S.tab;
    if (t === 'map') drawMap(); else if (t === 'line') drawLine(); else if (t === 'slope') drawSlope();
    else if (t === 'bar') drawBar(); else if (t === 'table') drawTable(); else if (t === 'scatter') drawScatter();
    writeURL();
    if (!root.classList.contains('no-side')) renderSide();
  }
  function render() {
    var vs = views(); if (vs.indexOf(S.tab) < 0) { S.tab = preferredTab(vs); resetTime(); }
    if (S.y1 == null) resetTime();
    renderControls(); renderTabs(); renderSide(); renderTime(); renderFoot(); drawOnly();
  }

  /* ── Download, Screenshot, Share, full-screen ──────────────── */
  var modal = h('div', { class: 'modal-back', onclick: function (e) { if (e.target === modal) closeModal(); } });
  document.body.appendChild(modal);
  function closeModal() { modal.classList.remove('on'); modal.innerHTML = ''; }
  addEventListener('keydown', function (e) { if (e.key === 'Escape') closeModal(); });
  function openModal(title, body) {
    modal.innerHTML = '';
    var m = h('div', { class: 'modal', role: 'dialog', 'aria-modal': 'true', 'aria-label': title }, [
      h('button', { class: 'btn small close', text: 'Close', onclick: closeModal }), h('h3', { text: title }), body]);
    modal.appendChild(m); modal.classList.add('on'); m.querySelector('button').focus();
  }
  function buildActions() {
    E.actions.appendChild(h('button', { class: 'btn', text: 'Download', onclick: openDownload }));
    E.actions.appendChild(h('button', { class: 'btn', text: 'Screenshot', onclick: function () { exportImage('png'); } }));
    E.actions.appendChild(h('button', { class: 'btn', text: 'Share', onclick: openShare }));
    var fs = h('button', { class: 'btn', text: 'Enter full-screen', onclick: function () {
      if (document.fullscreenElement) document.exitFullscreen(); else if (root.requestFullscreen) root.requestFullscreen(); } });
    document.addEventListener('fullscreenchange', function () { fs.textContent = document.fullscreenElement ? 'Exit full-screen' : 'Enter full-screen'; setTimeout(drawOnly, 60); });
    E.actions.appendChild(fs);
  }
  function dl(name_, blob) { var a = h('a', { href: URL.createObjectURL(blob), download: name_ }); document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500); }
  function wrapText(txt, n) { var w = String(txt).split(' '), out = [], cur = ''; w.forEach(function (x) { if ((cur + ' ' + x).trim().length > n) { out.push(cur.trim()); cur = x; } else cur += ' ' + x; }); if (cur.trim()) out.push(cur.trim()); return out; }
  function composeSVG() {
    var src = E.chart.querySelector('svg');
    if (!src) return null;
    var vb = src.viewBox.baseVal, cw = vb.width, ch = vb.height, pad = 40, ink = css('--ink'), bg = css('--bg');
    var titleL = wrapText(D.title, 70), subL = wrapText(D.subtitle || '', 120);
    var b = breakdownLabel();
    var foot = [D.coverage + '.'];
    if (S.tab === 'scatter') { var P = PAIRS[S.pair]; [PARTNER[P.x_indicator], PARTNER[P.y_indicator]].forEach(function (X, k) { foot.push((k ? 'y axis. ' : 'x axis. ') + 'Data source: ' + X.source.name + ' (' + X.source.year + '), ' + X.source.dataset); foot.push(X.licence.statement); }); }
    else { foot.push('Data source: ' + D.source.name + ' (' + D.source.year + '), ' + D.source.dataset); if (opt().warning) foot.push('Warning: ' + opt().warning); foot.push(D.licence.statement); }
    foot.push('GAID Observatory, AI in Society | ' + SITE + '/grapher/' + SLUG + ' | Chart by Jason Hung | Global AI Dataset (GAID), wave 2, version 1, doi:10.7910/DVN/CO99MB');
    var footL = []; foot.forEach(function (f) { footL = footL.concat(wrapText(f, 150)); });
    var top = pad + titleL.length * 30 + subL.length * 17 + (b ? 18 : 0) + 14;
    var Wt = cw + pad * 2, Ht = top + ch + 20 + footL.length * 15 + pad;
    var ns = 'http://www.w3.org/2000/svg';
    var out = document.createElementNS(ns, 'svg');
    out.setAttribute('xmlns', ns); out.setAttribute('width', Wt); out.setAttribute('height', Ht); out.setAttribute('viewBox', '0 0 ' + Wt + ' ' + Ht);
    out.setAttribute('font-family', "'Source Serif 4', Georgia, serif");
    var r = document.createElementNS(ns, 'rect'); r.setAttribute('width', Wt); r.setAttribute('height', Ht); r.setAttribute('fill', bg); out.appendChild(r);
    function txt(x, y, s, size, extra) { var t = document.createElementNS(ns, 'text'); t.setAttribute('x', x); t.setAttribute('y', y); t.setAttribute('font-size', size); t.setAttribute('fill', ink); for (var k in (extra || {})) t.setAttribute(k, extra[k]); t.textContent = s; out.appendChild(t); }
    var yy = pad + 22;
    titleL.forEach(function (l) { txt(pad, yy, l, 26, { 'font-family': "'Cormorant Garamond', Georgia, serif", 'font-weight': 600 }); yy += 30; });
    subL.forEach(function (l) { txt(pad, yy - 4, l, 13, { opacity: 0.75 }); yy += 17; });
    if (b) { txt(pad, yy - 2, b, 12, { 'font-style': 'italic', opacity: 0.7 }); yy += 18; }
    var clone = src.cloneNode(true);
    inline(src, clone);
    clone.setAttribute('x', pad); clone.setAttribute('y', top); clone.setAttribute('width', cw); clone.setAttribute('height', ch);
    clone.removeAttribute('style'); clone.setAttribute('color', ink);
    out.appendChild(clone);
    var fy = top + ch + 26;
    footL.forEach(function (l) { txt(pad, fy, l, 11, { opacity: 0.75 }); fy += 15; });
    return out;
  }
  var PROPS = ['fill', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-opacity', 'stroke-dasharray', 'opacity', 'font-size', 'font-weight', 'font-style', 'text-anchor', 'display'];
  function inline(a, b) {
    var cs = getComputedStyle(a);
    if (b.setAttribute && a.tagName !== 'svg') PROPS.forEach(function (p) { var v = cs.getPropertyValue(p); if (v && p !== 'display') b.setAttribute(p, v); if (p === 'display' && v === 'none') b.setAttribute('display', 'none'); });
    if (b.removeAttribute) { b.removeAttribute('class'); b.removeAttribute('tabindex'); }
    for (var i = 0; i < a.children.length; i++) inline(a.children[i], b.children[i]);
  }
  function exportImage(fmt_) {
    var svg = composeSVG();
    if (!svg) { openModal('Download', h('p', { text: 'Switch to a chart view (map, line, slope, bar or scatter) to save an image. The table can be downloaded as data.' })); return; }
    var str = new XMLSerializer().serializeToString(svg);
    var base = SLUG + (S.tab ? '-' + S.tab : '');
    if (fmt_ === 'svg') return dl(base + '.svg', new Blob([str], { type: 'image/svg+xml' }));
    var img = new Image(), w = +svg.getAttribute('width'), hh = +svg.getAttribute('height'), scale = 2;
    img.onload = function () {
      var c = document.createElement('canvas'); c.width = w * scale; c.height = hh * scale;
      var ctx = c.getContext('2d'); ctx.fillStyle = css('--bg'); ctx.fillRect(0, 0, c.width, c.height); ctx.drawImage(img, 0, 0, c.width, c.height);
      c.toBlob(function (bl) { dl(base + (fmt_ === 'jpeg' ? '.jpg' : '.png'), bl); }, fmt_ === 'jpeg' ? 'image/jpeg' : 'image/png', 0.93);
    };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(str);
  }
  function displayedCSV() {
    var o = opt(), lines = [], y0 = S.y0, y1 = S.y1;
    var isos = S.tab === 'map' || S.tab === 'table' || (S.tab === 'bar' && S.all) ? withData() : S.sel;
    lines.push('# ' + D.citation);
    lines.push('# ' + D.data_citation);
    lines.push('# ' + D.licence.statement);
    lines.push('Entity,Code,Year,' + JSON.stringify(D.title + (breakdownLabel() ? ' (' + breakdownLabel() + ')' : '') + ' [' + o.unit + ']'));
    isos.forEach(function (i) { (ser()[i] || []).forEach(function (p) { if (p[0] >= y0 && p[0] <= y1) lines.push(JSON.stringify((D.names && D.names[i]) || name(i)) + ',' + i + ',' + p[0] + ',' + p[1]); }); });
    return lines.join('\n') + '\n';
  }
  function openDownload() {
    var body = h('div'), tabs = h('div', { class: 'tabs' }), pane = h('div');
    function show(which) {
      tabs.querySelectorAll('.tab').forEach(function (t) { t.setAttribute('aria-selected', t.dataset.w === which ? 'true' : 'false'); });
      pane.innerHTML = '';
      if (which === 'vis') {
        [['png', 'Image (PNG)', 'Suitable for slides and documents'], ['jpeg', 'Image (JPEG)', 'Smaller file size'], ['svg', 'Vector graphic (SVG)', 'For editing and print']].forEach(function (x) {
          pane.appendChild(h('div', { class: 'row' }, [h('div', { html: esc(x[1]) + '<small>' + esc(x[2]) + '</small>' }), h('button', { class: 'btn small', text: 'Download', onclick: function () { exportImage(x[0]); } })]));
        });
        pane.appendChild(h('p', { class: 'note', text: 'Each image shows the title of the chart, the number of countries with data, the source of the data and the licence. ' + D.licence.statement }));
      } else {
        var g = D.licence.group;
        if (g <= 3) {
          var api = '/api/v1/indicators/' + SLUG;
          [['Full data (CSV)', 'All countries, years and breakdowns of this indicator', api + '.csv', null],
           ['Displayed data (CSV)', 'Only the countries, years and breakdown shown', null, function () { dl(SLUG + '-displayed.csv', new Blob([displayedCSV()], { type: 'text/csv' })); }],
           ['Data (Excel)', 'All countries, years and breakdowns, with a sheet of metadata', api + '.xlsx', null],
           ['Metadata (JSON)', 'Source, unit, licence and citation', api + '.json', null]].forEach(function (x) {
            var b = x[2] ? h('a', { class: 'btn small', href: x[2], download: '', text: 'Download' }) : h('button', { class: 'btn small', text: 'Download', onclick: x[3] });
            pane.appendChild(h('div', { class: 'row' }, [h('div', { html: esc(x[0]) + '<small>' + esc(x[1]) + '</small>' }), b]));
          });
        } else {
          pane.appendChild(h('p', { html: 'The licence of the source does not allow the GAID Observatory to offer the data as files. The data are available from the source and in the GAID dataset on Harvard Dataverse. The terms of the source apply to any use of the data.' }));
          if (D.source.url) pane.appendChild(h('div', { class: 'row' }, [h('div', { html: 'Original source<small>' + esc(D.source.name) + ', ' + esc(D.source.dataset) + '</small>' }), h('a', { class: 'btn small', href: D.source.url, rel: 'noopener', text: 'Open' })]));
          pane.appendChild(h('div', { class: 'row' }, [h('div', { html: 'GAID dataset, wave 2, version 1<small>Harvard Dataverse, doi:10.7910/DVN/CO99MB</small>' }), h('a', { class: 'btn small', href: D.doi, text: 'Open' })]));
        }
        pane.appendChild(h('p', { class: 'lbl', text: 'Cite this chart' }));
        pane.appendChild(h('p', { class: 'note', style: 'opacity:.9', text: D.citation }));
        pane.appendChild(h('p', { class: 'note', style: 'opacity:.9', text: D.data_citation }));
      }
    }
    [['vis', 'Visualisation'], ['data', 'Data']].forEach(function (x) { var t = h('button', { class: 'tab', text: x[1], onclick: function () { show(x[0]); } }); t.dataset.w = x[0]; tabs.appendChild(t); });
    body.appendChild(tabs); body.appendChild(pane); show('vis');
    openModal('Download', body);
  }
  function openShare() {
    writeURL();
    var url = location.href.replace(/[?&]embed=1/, ''), enc = encodeURIComponent(url), tt = encodeURIComponent(D.title + ' | GAID Observatory');
    var body = h('div');
    var copyBtn = h('button', { class: 'btn small', text: 'Copy link', onclick: function () { navigator.clipboard.writeText(url).then(function () { copyBtn.textContent = 'Copied'; }); } });
    body.appendChild(h('div', { class: 'row' }, [h('div', { html: 'Copy link<small>The link keeps the selected countries, view, years and breakdown</small>' }), copyBtn]));
    var code = '<iframe src="' + url + (url.indexOf('?') >= 0 ? '&' : '?') + 'embed=1" loading="lazy" style="width:100%;height:640px;border:0" title="' + esc(D.title) + '"></iframe>';
    body.appendChild(h('p', { class: 'lbl', text: 'Embed this chart' }));
    var ta = h('textarea', { rows: 3, readonly: 'readonly' }); ta.value = code; body.appendChild(ta);
    [['X', 'https://x.com/intent/post?url=' + enc + '&text=' + tt], ['LinkedIn', 'https://www.linkedin.com/sharing/share-offsite/?url=' + enc], ['Facebook', 'https://www.facebook.com/sharer/sharer.php?u=' + enc]].forEach(function (x) {
      body.appendChild(h('div', { class: 'row' }, [h('div', { text: 'Share on ' + x[0] }), h('a', { class: 'btn small', href: x[1], target: '_blank', rel: 'noopener', text: 'Open' })]));
    });
    openModal('Share', body);
  }

  /* ── start ─────────────────────────────────────────────────── */
  buildFrame();
  E.chart.appendChild(h('div', { class: 'empty', text: 'Loading the chart…' }));
  Promise.all([
    fetch('/data/indicators/' + SLUG + '.json' + VQ).then(function (r) { return r.json(); }),
    fetch('/data/countries.json' + VQ).then(function (r) { return r.json(); }),
    fetch('/assets/vendor/world.json' + VQ).then(function (r) { return r.json(); }),
    fetch('/data/scatter_pairs.json' + VQ).then(function (r) { return r.json(); })
  ]).then(function (res) {
    D = res[0]; C = res[1]; WORLD = res[2];
    window.GAID_SLUGS = res[3].slugs;
    PAIRS = res[3].pairs.filter(function (p) { return p.x_indicator === D.id || p.y_indicator === D.id; });
    if (PAIRS.length && D.views.indexOf('scatter') < 0) D.views.push('scatter');
    setSel(D.default_countries || []);
    readURL();
    var vs = views(); S.tab = vs.indexOf(S.tab) >= 0 ? S.tab : preferredTab(vs);
    if (S.y1 == null) resetTime();
    if (S.tab === 'scatter') loadPair(PAIRS[S.pair]).then(render); else render();
    if (PAIRS.length) loadPair(PAIRS[S.pair]);
  }).catch(function (e) { empty('The chart could not be loaded. ' + e); });
  var rt; addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { if (D) drawOnly(); }, 200); });
  addEventListener('gaid-obs-theme', function () { if (D) render(); });
})();

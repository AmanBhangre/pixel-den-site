"""Build the standalone Pixel Den website (index.html + admin.html) from the artifact page.

The artifact page (pixelden/pixel-den.html) holds the site, the admin and their scripts in one file and talks
to Claude's artifact database. This script splits it into two normal pages that use Supabase instead:
  index.html  public site; the board reads busy_slots() with the publishable key
  admin.html  Den Control behind an email + password login (Supabase Auth); data through a small store
Usage: python3 -I build_site.py <artifact page> <output folder>
"""
import json
import re
import sys
from pathlib import Path

SB_URL = 'https://dvagqustogubhwsipshj.supabase.co'
SB_KEY = 'sb_publishable_eRKpslZ0hTy_DX4tvENQIg_QFaXLPO0'   # publishable: meant for browsers, row-level security guards the data
SUPABASE_JS = 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.js'

src = Path(sys.argv[1]).read_text()
out = Path(sys.argv[2])


def must_replace(text, old, new, count=1):
    assert text.count(old) == count, f'expected {count}× in source: {old[:80]!r} (found {text.count(old)})'
    return text.replace(old, new)


# ---------- split the artifact page ----------
first_style_end = src.index('</style>') + len('</style>')
head_bits = src[:first_style_end]
head_bits = re.sub(r'<title>.*?</title>\n', '', head_bits)
head_bits = head_bits.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
base_style = head_bits[head_bits.index('<style>'):]
head_links = head_bits[:head_bits.index('<style>')]
head_links = re.sub(r'<meta name="description"[^>]*>\n', '', head_links)

site_start = src.index('<div id="site">')
site_end = src.index('\n</div>\n', site_start) + len('\n</div>\n')
site_html = src[site_start + len('<div id="site">'):site_end - len('</div>\n')]
site_script_start = src.index('<script>', site_end)
site_script = src[site_script_start:src.index('</script>', site_script_start) + len('</script>')]

admin_style_start = src.index('<style>', site_script_start)
admin_style = src[admin_style_start:src.index('</style>', admin_style_start) + len('</style>')]
admin_html_start = src.index('<div class="ad" id="admin" hidden>')
admin_script_start = src.index('<script>', admin_html_start)
admin_html = src[admin_html_start:admin_script_start]
admin_script = src[admin_script_start:src.index('</script>', admin_script_start) + len('</script>')]

FAVICON = ('<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27%3E'
           '%3Cpath d=%27M12 2 21 7v10l-9 5-9-5V7z%27 fill=%27%2307090e%27 stroke=%27%2300f0ff%27 stroke-width=%272%27/%3E'
           '%3Cpath d=%27M12 7l4.5 2.5v5L12 17l-4.5-2.5v-5z%27 fill=%27%23ff2d8f%27/%3E%3C/svg%3E">')


def page(title, extra_head, body, scripts):
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            f'<title>{title}</title>\n{extra_head}{FAVICON}\n<meta name="theme-color" content="#07090e">\n'
            f'<style>/* the reset Claude\'s artifact wrapper used to supply */ body{{margin:0}} img{{max-width:100%}} [hidden]{{display:none!important}}</style>\n'
            f'{head_links}{base_style}\n</head>\n<body>\n{body}\n{scripts}\n</body>\n</html>\n')


# ---------- public site ----------
site_html = re.sub(r'\s*<div class="owner-bar" id="owner-bar" hidden>.*?</div>', '', site_html, flags=re.S)
site_html = must_replace(site_html, '\n      <a class="label" href="#admin" id="admin-link" hidden>Admin</a>', '')

s = site_script
s = must_replace(s, "  const ARTIFACT_URL = 'https://claude.ai/artifact/UhJFW2kLrX883YLtvoVrQk';",
                 f"""  const STAFF_URL = new URL('admin.html', location.href).href.split('#')[0];
  /* the den's database: the public board reads only which station-hours are taken (no names or numbers) */
  const SB_URL = '{SB_URL}', SB_KEY = '{SB_KEY}';""")
s = must_replace(s, "Pixel Den staff link: ${ARTIFACT_URL}#${encodeBookingLink()}", "Pixel Den staff link: ${STAFF_URL}#${encodeBookingLink()}")
s = must_replace(s, '  /* the published artifact\'s address: the page runs in a frame and cannot read it. The owner\'s staff link\n'
                    '     opens the admin at #bk-… with this booking filled in; nobody else can open the admin. */\n',
                 '  /* the owner\'s staff link opens admin.html at #bk-… with this booking filled in; only the owner can sign in there */\n')
s = must_replace(s, '  let ownerMode = false, db = null;', '  const ownerMode = false;')
busy_start = s.index('  /* booked hours from the shared store;')
busy_end = s.index('  /* phone bar:')
s = s[:busy_start] + '''  /* booked hours from the den's database; without it every future hour shows free and booking by WhatsApp still works */
  async function loadBusy() {
    try {
      const r = await fetch(`${SB_URL}/rest/v1/rpc/busy_slots`, { method: 'POST', headers: { apikey: SB_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ from_date: DATES[0] }) });
      if (!r.ok) return;
      const rows = await r.json();
      taken.clear();
      rows.forEach(x => taken.add(key(x.date, x.station, x.hour)));
      if (state.start != null && !rangeFree()) state.start = firstFree();
      render();
    } catch { /* offline: the board shows every future hour as free */ }
  }
  /* the game list and the stations out of order, as the owners set them in Den Control (den_catalog) */
  async function loadCatalog() {
    try {
      const r = await fetch(`${SB_URL}/rest/v1/rpc/den_catalog`, { method: 'POST', headers: { apikey: SB_KEY, 'Content-Type': 'application/json' }, body: '{}' });
      if (r.ok) applyCatalog(await r.json());
    } catch { /* offline: the built-in game list stays */ }
  }
  loadCatalog(); loadBusy();
  setInterval(() => { loadCatalog(); loadBusy(); }, 60e3);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { loadCatalog(); loadBusy(); } });

''' + s[busy_end:]
assert 'claude' not in s and 'toggleTaken' not in s.split('function onSlot')[0], 'artifact code left in the site script'
s = s.replace("  function onSlot(st, h) { if (ownerMode) return toggleTaken(st, h); if (free(state.date, st, h)) pick(st, h); }",
              "  function onSlot(st, h) { if (free(state.date, st, h)) pick(st, h); }")
assert 'toggleTaken' not in s

SITE = 'https://pixeldenplay.in/'
DESCRIPTION = ('PS5 and PC gaming zone in Mandla: three PS5 stations and an RTX gaming PC at Bineka Tiraha, Dindori Road. '
               'Hourly slots from ₹50, GTA 6 at ₹80, open 12 noon to 9 PM. Book on WhatsApp.')
# the facts search engines and maps read; they must match the Google Business Profile word for word
LOCAL_BUSINESS = {
    '@context': 'https://schema.org',
    '@type': 'EntertainmentBusiness',
    '@id': SITE + '#den',
    'name': 'Pixel Den',
    'description': DESCRIPTION,
    'url': SITE,
    'image': [SITE + 'img/share.jpg', SITE + 'img/ps5-room.webp'],
    'logo': SITE + 'apple-touch-icon.png',
    'telephone': '+91 83053 65470',
    'priceRange': '₹50–₹100 per hour',
    'currenciesAccepted': 'INR',
    'paymentAccepted': 'Cash, UPI',
    'address': {'@type': 'PostalAddress', 'streetAddress': 'Bineka Tiraha, Dindori Road', 'addressLocality': 'Mandla',
                'addressRegion': 'Madhya Pradesh', 'addressCountry': 'IN'},
    'areaServed': 'Mandla',
    'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification',
                                   'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
                                   'opens': '12:00', 'closes': '21:00'}],
    'amenityFeature': [{'@type': 'LocationFeatureSpecification', 'name': 'Air conditioning', 'value': True}],
    'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Gaming by the hour', 'itemListElement': [
        {'@type': 'Offer', 'name': name, 'price': str(price), 'priceCurrency': 'INR',
         'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': str(price), 'priceCurrency': 'INR', 'unitText': 'hour'}}
        for name, price in [('PS5, 1 player', 50), ('PS5, 2 players', 80), ('PS5, 3 players', 100),
                            ('GTA 6 on PS5, 1 player', 80), ('RTX gaming PC', 50)]]},
}
INDEX_HEAD = (
    f'<meta name="description" content="{DESCRIPTION}">\n'
    f'<link rel="canonical" href="{SITE}">\n'
    '<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
    '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
    '<meta property="og:type" content="website">\n'
    '<meta property="og:site_name" content="Pixel Den">\n'
    '<meta property="og:locale" content="en_IN">\n'
    f'<meta property="og:url" content="{SITE}">\n'
    '<meta property="og:title" content="Pixel Den Mandla · PS5 &amp; PC gaming by the hour">\n'
    f'<meta property="og:description" content="{DESCRIPTION}">\n'
    f'<meta property="og:image" content="{SITE}img/share.jpg">\n'
    '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    '<meta property="og:image:alt" content="Pixel Den: PS5 and PC gaming in Mandla, from ₹50 an hour">\n'
    '<meta name="twitter:card" content="summary_large_image">\n'
    f'<script type="application/ld+json">{json.dumps(LOCAL_BUSINESS, ensure_ascii=False)}</script>\n')
index = page('Pixel Den Mandla · PS5 &amp; PC gaming by the hour', INDEX_HEAD, site_html, s)

# ---------- admin ----------
a_html = admin_html.replace('<div class="ad" id="admin" hidden>', '<div class="ad" id="admin">', 1)
gate_start = a_html.index('  <div class="ad-gate" id="ad-gate">')
gate_end = a_html.index('  <div id="ad-app" hidden>')
a_html = a_html[:gate_start] + '''  <div class="ad-gate" id="ad-gate">
    <h1 id="ad-gate-h">Den Control</h1>
    <p id="ad-gate-p">Checking your login…</p>

    <form class="ad-auth" id="ad-login" hidden novalidate>
      <div class="ad-f"><label for="ad-l-email">Email</label><input id="ad-l-email" type="email" autocomplete="username" inputmode="email" required></div>
      <div class="ad-f"><label for="ad-l-pass">Password</label><input id="ad-l-pass" type="password" autocomplete="current-password" required></div>
      <button class="ad-btn ad-btn--go" type="submit">Log in</button>
      <p class="ad-msg" id="ad-l-msg" role="status"></p>
      <p class="ad-msg ad-msg--info">Need access or a new password? Ask the Pixel Den developers.</p>
    </form>

    <form class="ad-auth" id="ad-setpw" hidden novalidate>
      <div class="ad-f"><label for="ad-p-pass">New password (8 or more characters)</label><input id="ad-p-pass" type="password" autocomplete="new-password" minlength="8" maxlength="72" required></div>
      <div class="ad-f"><label for="ad-p-pass2">Type it again</label><input id="ad-p-pass2" type="password" autocomplete="new-password" minlength="8" maxlength="72" required></div>
      <button class="ad-btn ad-btn--go" type="submit">Save password</button>
      <p class="ad-msg" id="ad-p-msg" role="status"></p>
    </form>

    <button class="ad-btn ad-btn--quiet" type="button" id="ad-gate-out" hidden>Log out</button>
    <a class="ad-btn ad-btn--quiet" href="index.html" id="ad-gate-back">Open the Pixel Den site</a>
  </div>

''' + a_html[gate_end:]
a_html = must_replace(a_html, '<a class="ad-btn ad-btn--quiet ad-view" href="#top">View site</a>',
                      '<a class="ad-btn ad-btn--quiet ad-view" href="index.html">View site</a>\n          <button class="ad-btn ad-btn--quiet" type="button" id="ad-logout">Log out</button>')
a_html = must_replace(a_html, '<a href="#top" style="color: var(--cyan)">Open the public site</a>', '<a href="index.html" style="color: var(--cyan)">Open the public site</a>')
a_html = must_replace(a_html, '<a class="ad-brand" href="#admin">', '<a class="ad-brand" href="admin.html">')

a_style = admin_style.replace('</style>', '''.ad-auth { display: grid; gap: 14px; width: min(380px, 100%); text-align: left; }
.ad-auth .ad-btn { width: 100%; min-height: 48px; }
.ad-linkbtn { background: none; border: 0; color: var(--cyan); font: 500 14px var(--font-text); cursor: pointer; padding: 6px 0; justify-self: start; min-height: 32px; }
.ad-linkbtn:hover { text-decoration: underline; }
.ad-msg--info { color: var(--muted); }
</style>''')

j = admin_script
j = must_replace(j, "  const site = $('site'), admin = $('admin');", "  const admin = $('admin');")
route_start = j.index('  /* ---------------- routing ---------------- */')
route_end = j.index('  /* ---------------- staff link from a website booking')
j = j[:route_start] + '''  /* ---------------- staff link in the address (#bk-…), kept until the owner is logged in ---------------- */
  function route() { if (location.hash.startsWith('#bk-')) { pendingLink = location.hash.slice(1); if (haveB) openPendingLink(); } }
  addEventListener('hashchange', route);

''' + j[route_end:]
j = must_replace(j, "history.replaceState(null, '', '#admin'); } catch { location.hash = '#admin'; }",
                 "history.replaceState(null, '', location.pathname + location.search); } catch { location.hash = ''; }")

boot_start = j.index("  function gate(h, p, back) {")
boot_end = j.index('  /* ---------------- writes ---------------- */')
j = j[:boot_start] + '''  /* ---------------- login (Supabase Auth: email + password) ---------------- */
  const SB_URL = '__SB_URL__', SB_KEY = '__SB_KEY__';
  const SESSION_HOURS = 12, SIGNED_IN_KEY = 'pd-signed-in-at';
  const sb = window.supabase ? window.supabase.createClient(SB_URL, SB_KEY, { auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: false } }) : null;
  const here = () => location.origin + location.pathname;
  const lsGet = k => { try { return localStorage.getItem(k); } catch { return null; } };
  const lsSet = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch {} };

  function gate(h, p, view, showOut) {
    $('ad-gate').hidden = false; $('ad-app').hidden = true;
    $('ad-gate-h').textContent = h; $('ad-gate-p').textContent = p || '';
    ['login', 'setpw'].forEach(v => $('ad-' + v).hidden = v !== view);
    $('ad-gate-out').hidden = !showOut;
    const first = view && $('ad-' + view).querySelector('input'); if (first) first.focus();
  }
  function say(id, text, kind) { const m = $(id); m.className = 'ad-msg ad-msg--' + (kind || 'err'); m.textContent = text; }
  const authWord = e => {
    const m = String(e && (e.message || e.error_description) || e || '');
    if (/database error saving new user|email_not_allowed|not allowed/i.test(m)) return 'This email can\\u2019t be used here. Only the Pixel Den owner\\u2019s email can make an account.';
    if (/invalid login/i.test(m)) return 'Wrong email or password.';
    if (/not confirmed/i.test(m)) return 'Confirm your email first: open the link we sent you, then log in.';
    if (/already registered/i.test(m)) return 'That email already has an account. Log in instead.';
    if (/rate limit|too many/i.test(m)) return 'Too many tries. Wait a few minutes and try again.';
    if (/password/i.test(m) && /characters|short|weak/i.test(m)) return 'Choose a longer password: 8 or more characters.';
    return m || 'Something went wrong. Check the connection and try again.';
  };
  async function showLoginOrSetup() {
    gate('Den Control', 'Log in with the owner email and password.', 'login');
  }
  function expired() { const t = +lsGet(SIGNED_IN_KEY); return !t || Date.now() - t > SESSION_HOURS * 3600e3; }
  async function logout(reason) {
    try { await sb.auth.signOut(); } catch {}
    lsSet(SIGNED_IN_KEY, null); booted = false; haveB = false;
    if (dataChannel) { try { sb.removeChannel(dataChannel); } catch {} dataChannel = null; }
    await showLoginOrSetup();
    if (reason) say('ad-l-msg', reason, 'info');
  }
  async function afterLogin() {
    gate('Den Control', 'Opening…');
    const { data: ok, error } = await sb.rpc('is_admin');
    if (error) return gate('Could not check your account', authWord(error), null, true);
    if (ok) return boot();
    gate('This account isn\\u2019t a Pixel Den admin', 'Log out and log in with the owner email.', null, true);
  }
  /* one-time "set password" link made by the developers: #setpw-<64 hex>. Read once, then cleared from the address. */
  let setpwToken = null;
  function readSetpwLink() {
    const m = /^#setpw-([0-9a-f]{64})$/.exec(location.hash);
    if (!m) return false;
    setpwToken = m[1];
    try { history.replaceState(null, '', location.pathname + location.search); } catch {}
    return true;
  }
  async function openSetpw() {
    try { await sb.auth.signOut({ scope: 'local' }); } catch {}
    lsSet(SIGNED_IN_KEY, null); booted = false; haveB = false;
    if (dataChannel) { try { sb.removeChannel(dataChannel); } catch {} dataChannel = null; }
    gate('Set your password', 'Choose the password you will use to log in to Den Control.', 'setpw');
  }
  /* the link can also arrive in a tab that already has the admin open */
  addEventListener('hashchange', () => { if (sb && readSetpwLink()) openSetpw(); });
  async function startAuth() {
    if (!sb) return gate('Admin did not load', 'The login service did not load. Check the connection and reload the page.');
    if (readSetpwLink()) return openSetpw();
    const { data: { session } } = await sb.auth.getSession();
    if (session && !expired()) return afterLogin();
    if (session) return logout('You were logged out after 12 hours. Log in again.');
    showLoginOrSetup();
  }
  $('ad-login').addEventListener('submit', async e => {
    e.preventDefault();
    const email = $('ad-l-email').value.trim(), password = $('ad-l-pass').value;
    if (!email || !password) return say('ad-l-msg', 'Write the email and the password.');
    say('ad-l-msg', 'Logging in…', 'info');
    const { error } = await sb.auth.signInWithPassword({ email, password });
    if (error) return say('ad-l-msg', authWord(error));
    lsSet(SIGNED_IN_KEY, String(Date.now())); $('ad-l-pass').value = ''; say('ad-l-msg', '', 'info');
    afterLogin();
  });
  $('ad-setpw').addEventListener('submit', async e => {
    e.preventDefault();
    const p1 = $('ad-p-pass').value, p2 = $('ad-p-pass2').value;
    if (p1.length < 8) return say('ad-p-msg', 'Choose a password of 8 or more characters.');
    if (p1.length > 72) return say('ad-p-msg', 'Keep the password under 72 characters.');
    if (p1 !== p2) return say('ad-p-msg', 'The two passwords are different. Type the same password twice.');
    say('ad-p-msg', 'Saving…', 'info');
    const { data: email, error } = await sb.rpc('set_password_with_link', { token: setpwToken, new_password: p1 });
    if (error) return say('ad-p-msg', 'Could not save. Check the connection and try again.');
    if (!email) return say('ad-p-msg', 'This link has expired or was already used. Ask the Pixel Den developers for a new one.');
    setpwToken = null; $('ad-p-pass').value = ''; $('ad-p-pass2').value = '';
    gate('Den Control', 'Password set. Log in with your new password.', 'login');
    $('ad-l-email').value = email; $('ad-l-pass').focus();
  });
  $('ad-gate-out').addEventListener('click', () => logout());
  $('ad-logout').addEventListener('click', () => logout('Logged out.'));
  setInterval(() => { if (!$('ad-app').hidden && expired()) logout('You were logged out after 12 hours. Log in again.'); }, 60e3);

  /* ---------------- data: a small store over Supabase with the same calls the admin already makes ---------------- */
  let dataChannel = null;
  function makeStore() {
    const subs = []; let rows = new Map(), loaded = false;
    /* games (table games): one row per game, columns as the admin uses them */
    const gameSubs = [];
    async function loadGames() {
      const { data, error } = await sb.from('games').select('id,name,stations,max_players,price,tag,status,sort');
      if (error) throw error;
      const docs = data.map(r => ({ id: r.id, exists: true, data: () => r }));
      gameSubs.forEach(f => f({ docs }));
    }
    const gamesReady = loadGames().catch(() => {});   // bookings wait for it, so a website link finds its game
    const emit = () => { const docs = [...rows].map(([id, data]) => ({ id, exists: true, data: () => data })); subs.forEach(f => f({ docs })); };
    async function load() {
      const [, { data, error }] = await Promise.all([gamesReady, sb.from('bookings').select('id,data')]);   // games first in, so a link finds its game
      if (error) throw error;
      rows = new Map(data.map(r => [r.id, r.data])); loaded = true; emit();
    }
    dataChannel = sb.channel('bookings-live')
      .on('postgres_changes', { event: '*', schema: 'public', table: 'bookings' }, p => {
        if (p.eventType === 'DELETE') rows.delete(p.old.id); else rows.set(p.new.id, p.new.data);
        emit();
      })
      .on('postgres_changes', { event: '*', schema: 'public', table: 'games' }, () => { loadGames().catch(() => {}); })
      .subscribe(status => { if (status === 'SUBSCRIBED' && loaded) load().catch(() => {}); });   // catch up after a reconnect
    const fail = error => { if (error) throw error; };
    return {
      doc(path) {
        const [col, id] = path.split('/');
        if (col === 'games') return {
          async set(v) { const { error } = await sb.from('games').insert({ ...v, id }); fail(error); },
          async update(patch) { const { error } = await sb.from('games').update(patch).eq('id', id); fail(error); },
          async delete() { const { error } = await sb.from('games').delete().eq('id', id); fail(error); },
        };
        if (col === 'settings') return {
          onSnapshot(f) { sb.from('settings').select('value').eq('key', id).maybeSingle().then(({ data }) => f({ exists: !!data, data: () => data && data.value })); return () => {}; },
          async set(v) { const { error } = await sb.from('settings').upsert({ key: id, value: v }); fail(error); },
        };
        return {
          async update(patch) {
            const next = { ...(rows.get(id) || {}), ...patch };
            const { error } = await sb.from('bookings').update({ data: next, updated_at: new Date().toISOString() }).eq('id', id); fail(error);
            rows.set(id, next); emit();
          },
          async set(data) { const { error } = await sb.from('bookings').insert({ id, data }); fail(error); rows.set(id, data); emit(); },
          async delete() { const { error } = await sb.from('bookings').delete().eq('id', id); fail(error); rows.delete(id); emit(); },
        };
      },
      collection(name) {
        if (name === 'games') return { onSnapshot(f) { gameSubs.push(f); gamesReady.then(() => loadGames()).catch(() => {}); return () => {}; } };
        return {
          onSnapshot(f, onErr) { subs.push(f); load().catch(e => onErr && onErr(e)); return () => {}; },
          async add(data) { const { data: r, error } = await sb.from('bookings').insert({ data }).select('id').single(); fail(error); rows.set(r.id, data); emit(); return { id: r.id }; },
        };
      },
    };
  }

  async function boot() {
    if (booted) return; booted = true;
    gate('Den Control', 'Loading bookings…');
    db = makeStore();
    watchGames();
    db.collection('bookings').onSnapshot(snap => {
      haveB = true;
      bookings = snap.docs.map(d => ({ id: d.id, ...d.data() }));
      showApp(); render(); openPendingLink();
    }, err => gate('Could not read bookings', authWord(err), null, true));
    db.doc('settings/payment').onSnapshot(s => { upi = (s.exists && s.data().upi) || DEFAULT_UPI; });
  }
  function showApp() { $('ad-gate').hidden = true; $('ad-app').hidden = false; }
  /* the public board works its busy hours out from bookings in the database (busy_slots), so nothing to sync */
  function reconcileSlots() {}

''' + j[boot_end:]
j = j.replace('__SB_URL__', SB_URL).replace('__SB_KEY__', SB_KEY)
j = must_replace(j, '\n  route();\n})();', '\n  route();\n  startAuth();\n})();')
assert 'claude' not in j.lower().replace('claude.ai', ''), 'artifact calls left in the admin script'

admin = page('Den Control · Pixel Den', '<meta name="robots" content="noindex">\n', a_html,
             f'<script src="{SUPABASE_JS}"></script>\n' + a_style + '\n' + j)

out.mkdir(parents=True, exist_ok=True)
(out / 'index.html').write_text(index)
(out / 'admin.html').write_text(admin)
(out / 'robots.txt').write_text(f'User-agent: *\nDisallow: /admin\n\nSitemap: {SITE}sitemap.xml\n')
(out / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                 '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                 f'  <url><loc>{SITE}</loc><changefreq>weekly</changefreq></url>\n</urlset>\n')
(out / '_headers').write_text('''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/admin.html
  X-Frame-Options: DENY
  Cache-Control: no-store
''')
print('built', out)

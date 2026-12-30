'use strict';
/* Chant grégorien : partitions de GregoBase dessinées par exsurge, écoute, leçons et exercices. */
window.Chant = K => {
const { $, $$, esc, fl, retour, navJour, charge, reg, regler, note, lirejour, cal, horsCal } = K;
const NOTES = { 0: 'do', 2: 'ré', 4: 'mi', 5: 'fa', 7: 'sol', 9: 'la', 10: 'si ♭', 11: 'si' }, NIV = ['', 'niveau facile', 'niveau moyen', 'niveau difficile'];
const VIT = { lent: .62, moyen: .46, normal: .34 };
Object.assign(reg, { vit: VIT[reg.vit] ? reg.vit : 'moyen', ton: +reg.ton || 0 });

/* ---------- Partitions ---------- */
let E, pret;
const biblio = () => pret ??= new Promise((ok, non) => {
  const s = document.createElement('script'); s.src = 'chant/exsurge.min.js'; s.onload = ok; s.onerror = () => non(Error('partitions')); document.head.append(s);
}).then(() => Promise.all([['17px Texte', 'aǽ'], ['italic 17px Texte', 'aǽ'], ['700 17px Texte', 'aǽ'], ['17px Signes', '℣℟'], ['700 50px Titre', 'A']].map(([f, t]) => document.fonts.load(f, t)))).then(() => E = window.exsurge).catch(e => { pret = null; throw e; });
function contexte(t) {
  const c = new E.ChantContext(E.TextMeasuringStrategy.Canvas), encre = '#24190F', rouge = '#A32A1C';
  c.condenseLineAmount = 1; c.lineBreaking = 'optimal'; c.setGlyphScaling(t / 15);
  c.textColor = c.neumeLineColor = c.dividerLineColor = encre; c.staffLineColor = rouge;
  c.setFont('Texte, serif', 17 * t); c.spaceBetweenSystems = 0; c.minLyricWordSpacing *= .7; c.accidentalSpaceMultiplier = 1.5;
  Object.assign(c.textStyles.dropCap, { size: 52 * t, font: 'Titre, serif', color: '#1D3C7A' });
  Object.assign(c.specialCharProperties, { 'font-family': 'Signes', 'font-variant': 'normal' }); c.specialCharText = x => x; c.setRubricColor(rouge);
  return c;
}
function dessine(el) { // el : { z, g, cap, t } ; garde la partition pour l'écoute
  const c = contexte(el.t * reg.t), s = new E.ChantScore(c, E.Gabc.createMappingsFromSource(c, el.g), el.cap);
  s.performLayout(c); s.layoutChantLines(c, el.z.clientWidth - 2);
  const n = s.createSvgNode(c); n.setAttribute('role', 'img'); n.setAttribute('aria-label', el.nom || 'Partition');
  el.z.replaceChildren(n); el.s = s; el.ev = null;
}
let vues = [], large = 0;
async function pose() { // dessine toutes les partitions de l'écran
  arrete(); vues = []; const z = $$('[data-gabc]'); if (!z.length) return;
  const G = donnees; try { await biblio(); } catch { z.forEach(x => x.innerHTML = '<p class="doux">La partition n’a pas pu être chargée. Vérifie le réseau, puis rouvre cette page.</p>'); return; }
  for (const x of z) { if (!x.isConnected || donnees !== G) return; const el = { z: x, g: G[+x.dataset.gabc], cap: 'cap' in x.dataset, t: +x.dataset.t || 1, nom: x.dataset.nom }; try { dessine(el); vues.push(el); } catch (e) { console.error(e); x.innerHTML = '<p class="doux">Cette partition ne peut pas être affichée.</p>'; } }
  large = innerWidth;
}
addEventListener('resize', () => { if (innerWidth !== large && vues.length) { arrete(); vues.forEach(v => v.z.isConnected && dessine(v)); large = innerWidth; } });
let donnees = [];
const portee = (g, o = {}) => { donnees.push(g); return `<div class="portee${o.cl ? ' ' + o.cl : ''}" data-gabc="${donnees.length - 1}"${o.cap ? ' data-cap' : ''} data-t="${o.t || 1}" data-nom="${esc(o.nom || 'Exemple')}"></div>`; };

/* ---------- Durées, d'après les usages de Solesmes ---------- */
function deroule(el) {
  if (el.ev) return el.ev;
  const P = el.s.getPlaybackPitches(), brut = el.s.notations.flatMap(n => n.notes?.length ? n.notes : [n]).filter(n => P.has(n) || (n.isDivider && n.constructor !== E.Virgula)), ev = [];
  const est = n => n && P.has(n), meme = (a, b) => P.get(a) === P.get(b), dern = n => n === n.neume.notes.at(-1), prem = n => n === n.neume.notes[0];
  let ph = 0;
  brut.forEach((n, i) => {
    const a = brut[i - 1], b = brut[i + 1];
    if (!est(n)) { const d = n.constructor === E.QuarterBar ? 0 : n.constructor === E.HalfBar ? 1 : 2; if (d) { ev.push({ r: d, ph }); ph++; } return; }
    let d = 1;
    if (n.morae.length) d = 2;
    else if (est(b) && (b.morae.length > 1 || b.shape === E.NoteShape.Quilisma || (b.ictus && est(brut[i + 2]) && b.neume !== n.neume && !b.neume.lyrics?.length && P.get(b) > P.get(n) && P.get(brut[i + 2]) > P.get(b)))) d = 1.7;
    else if (n.episemata.length) d = 1 + .8 / (1 + (est(a) && a.episemata.length ? 1 : 0) + (est(b) && b.episemata.length ? 1 : 0));
    const lie = est(a) && meme(a, n) && (a.neume === n.neume || (dern(a) && prem(n) && !n.neume.lyrics?.length)); // apostrophes et pressus : une seule note tenue
    ev.push({ n, m: P.get(n), d, lie, ph });
  });
  return el.ev = ev;
}

/* ---------- Écoute : un jeu d'orgue doux, avec un peu d'écho ---------- */
let ac, sortie, onde, joue = null;
function son() {
  if (ac) return ac.resume();
  ac = new (window.AudioContext || window.webkitAudioContext)(); sortie = ac.createGain(); sortie.gain.value = .5;
  const lim = ac.createDynamicsCompressor(), sec = ac.createGain(), eau = ac.createGain(), cv = ac.createConvolver(), n = ac.sampleRate * 1.9 | 0, b = ac.createBuffer(2, n, ac.sampleRate);
  for (let k = 0; k < 2; k++) { const x = b.getChannelData(k); let y = 0; for (let i = 0; i < n; i++) { y += .35 * ((Math.random() * 2 - 1) - y); x[i] = y * (1 - i / n) ** 3.2; } }
  cv.buffer = b; sec.gain.value = .8; eau.gain.value = .32; sortie.connect(sec).connect(lim); sortie.connect(cv).connect(eau).connect(lim); lim.connect(ac.destination);
  onde = ac.createPeriodicWave(new Float32Array(9), new Float32Array([0, 1, .55, .32, .2, .08, .06, .03, .03]));
  return ac.resume();
}
function voix(midi, t, d) {
  const o = ac.createOscillator(), f = ac.createBiquadFilter(), g = ac.createGain(); o.setPeriodicWave(onde); o.frequency.value = 440 * 2 ** ((midi - 69) / 12);
  f.type = 'lowpass'; f.frequency.value = 1900; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.5, t + .045); g.gain.setValueAtTime(.5, Math.max(t + .05, t + d - .03)); g.gain.linearRampToValueAtTime(0, t + d + .07);
  o.connect(f).connect(g).connect(sortie); o.start(t); o.stop(t + d + .1); return o;
}
const ecart = ev => { const m = ev.filter(e => e.n).map(e => e.m); return Math.round(56 - (Math.min(...m) + Math.max(...m)) / 2) + reg.ton; };
function allume(e, on) {
  let x = e.n?.svgNode; if (!x) return;
  const h = x.getAttribute('href') || x.getAttribute('xlink:href') || x.getAttributeNS('http://www.w3.org/1999/xlink', 'href') || '';
  if (h === '#None' && x.previousSibling) x = x.previousSibling; // seconde note d'un porrectus : même trait
  x.classList?.toggle('chantee', on);
}
function arrete() {
  if (!joue) return; clearTimeout(joue.mt); joue.os.forEach(o => { try { o.stop(); } catch { /* déjà finie */ } }); joue.el.z.querySelectorAll('.chantee').forEach(x => x.classList.remove('chantee')); joue.verrou?.release?.().catch(() => {});
  const el = joue.el; joue = null; el.fini?.(); bouton();
}
async function lance(el, i = 0) {
  arrete(); await son();
  const ev = deroule(el), J = joue = { el, i, os: [], tr: ecart(ev), t: ac.currentTime + .12 }; if (!ev.length) return arrete();
  bouton(); navigator.wakeLock?.request('screen').then(v => { if (joue === J) J.verrou = v; else v.release(); }).catch(() => {});
  let av = null; const file = []; // on programme le son un peu en avance, l'affichage suit
  const boucle = () => {
    if (joue !== J) return;
    const tp = VIT[reg.vit];
    while (J.t < ac.currentTime + .35) {
      if (J.i >= ev.length || (el.phrase && J.ph !== undefined && ev[J.i].ph !== J.ph && !ev[J.i].r)) {
        if (el.phrase) { const p = J.ph; J.i = ev.findIndex(e => e.ph === p); J.t += tp * 1.5; } else break;
      }
      const e = ev[J.i]; J.ph = e.ph; let d = (e.r || e.d) * tp;
      if (e.n && !e.lie) { let k = J.i + 1, L = d; while (ev[k]?.lie) L += ev[k++].d * tp; J.os.push(voix(e.m + J.tr, J.t, L)); if (J.os.length > 24) J.os.shift(); }
      file.push([J.t, e, J.i]); J.t += d; J.i++;
    }
    while (file.length && file[0][0] <= ac.currentTime + .02) {
      const [, e, k] = file.shift(); if (av) allume(av, false); av = null;
      if (e.n) { allume(e, true); av = e; J.vu = k; affiche(e, el); }
    }
    if (J.i >= ev.length && !file.length && ac.currentTime > J.t) return arrete();
    J.mt = setTimeout(boucle, 25);
  };
  boucle();
}
function affiche(e, el) {
  const z = $('#nomnote'); if (z && el.grand) z.textContent = NOTES[((e.m % 12) + 12) % 12] || '';
  if (!el.grand) return; const r = e.n.svgNode?.getBoundingClientRect?.(); if (!r || (!r.width && !r.top)) return;
  if (r.top < 70 || r.bottom > innerHeight - 230) scrollBy({ top: r.top - innerHeight * .33, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
}
function bouton() { const b = $('[data-ecoute]'); if (b) { const o = joue?.el.grand; b.textContent = o ? 'Arrêter' : vues.some(v => v.repr) ? 'Reprendre' : 'Écouter'; b.setAttribute('aria-pressed', !!o); } if (!joue) { const z = $('#nomnote'); if (z) z.textContent = ''; } }

/* ---------- Écrans ---------- */
const MODE = m => m ? `mode ${m}` : 'mode libre';
async function piece(id, D, titre) {
  const c = D.c[id], v = c[5] && reg.strophes, fait = note(lirejour()).g; donnees = [];
  return `<h1>${esc(c[0])}</h1><p class="sous">${esc([c[1], MODE(c[2]), NIV[c[3]]].join(', '))}</p>${titre}` +
    portee(c[4] + (v ? ' ' + c[5] : ''), { cap: true, nom: `Partition : ${c[0]}`, cl: 'grande' }) +
    (c[5] ? `<p><button class="bt" data-strophes>${v ? 'Première strophe seulement' : 'Toutes les strophes'}</button></p>` : '') +
    `<div class="lecteur"><button class="bt plein" data-ecoute aria-pressed="false">Écouter</button><b id="nomnote" aria-hidden="true"></b><button class="bt" data-phrase aria-pressed="${!!reg.phrase}">Répéter<br>la phrase</button></div>` +
    `<div class="choix fin">${['lent', 'moyen', 'normal'].map(x => `<button data-vit="${x}" aria-pressed="${reg.vit === x}">${x[0].toUpperCase() + x.slice(1)}</button>`).join('')}</div>` +
    `<div class="hauteur"><button data-ton="-1">Plus grave</button><span id="ton">${tonTexte()}</span><button data-ton="1">Plus aigu</button></div>` +
    `<p class="doux">Touche une note pour partir de là.</p><h2>${c[5] ? 'Traduction du début' : 'Traduction'}</h2><p class="trad">${esc(c[6])}</p>` +
    `<div class="bts"><button class="bt large" data-note="g" aria-pressed="${!!fait}">${fait ? 'Chant travaillé' : 'J’ai travaillé mon chant'}</button></div>`;
}
const tonTexte = () => reg.ton ? `${reg.ton > 0 ? '+' : '−'}${Math.abs(reg.ton)} demi-ton${Math.abs(reg.ton) > 1 ? 's' : ''}` : 'hauteur normale';
const src = '<p class="src">Partitions : GregoBase, d’après les éditions de Solesmes et du Vatican, versées dans le domaine public. Dessin : exsurge. Le son est produit par le téléphone.</p>';
const bloc = (x, D) => typeof x === 'string' ? `<p>${esc(x)}</p>` : x.h ? `<h2>${esc(x.h)}</h2>` :
  x.g ? `<figure class="ex">${portee(x.g, { t: 1.15, nom: x.l })}<figcaption>${esc(x.l)}</figcaption></figure>` :
  x.n ? `<ul class="neumes">${x.n.map(([g, n, d]) => `<li>${portee(g, { t: 1.35, nom: n })}<div><b>${esc(n)}</b><p>${esc(d)}</p></div></li>`).join('')}</ul>` :
  x.tab ? `<table class="tab">${x.tab.map((l, i) => `<tr>${l.map(c => i ? `<td>${esc(c)}</td>` : `<th scope="col">${esc(c)}</th>`).join('')}</tr>`).join('')}</table>` :
  x.c ? `<ul class="liste">${x.c.map(i => `<li><a href="#chant-${i}"><span>${esc(D.c[i][0])}<small>${MODE(D.c[i][2])}, ${NIV[D.c[i][3]]}</small></span>${fl(1)}</a></li>`).join('')}</ul>` : '';
const EX = { neumes: 'Reconnaître les neumes', notes: 'Lire les notes' };
let q = null, pts = [0, 0];
const hasard = a => a[Math.floor(Math.random() * a.length)], bat = a => a.map(x => [Math.random(), x]).sort((x, y) => x[0] - y[0]).map(x => x[1]);
const haut = (g, k) => g.replace(/[a-mA-M]/g, l => String.fromCharCode(l.charCodeAt(0) + k)); // déplace un neume sur la portée
function question(type) {
  if (type === 'notes') {
    const cl = hasard([['c4', 9], ['c3', 7], ['f3', 4]]), p = 2 + Math.floor(Math.random() * 9), N = ['do', 'ré', 'mi', 'fa', 'sol', 'la', 'si']; // rang de la lettre « a » : do = c en clé c4, h en clé c3, e en clé f3
    const rang = { c4: 2, c3: 0, f3: 4 }[cl[0]]; return { type, g: `(${cl[0]})(${String.fromCharCode(97 + p)})(::)`, ok: N[((p - rang) % 7 + 7) % 7], r: N };
  }
  const T = { Punctum: 'g', Virga: 'gv', Podatus: 'fh', Clivis: 'hf', Torculus: 'fgf', Porrectus: 'hfg', Scandicus: 'fgh', Climacus: 'hvGF', 'Torculus resupinus': 'fgfh', 'Porrectus flexus': 'gfgf', 'Scandicus flexus': 'fghg', 'Climacus resupinus': 'hvGFg', 'Pes subpunctis': 'fhvGF', Quilisma: 'fgwh', Céphalicus: 'gf~', Épiphonus: 'fg~' };
  const n = Object.keys(T).filter(x => x !== q?.ok), ok = hasard(n), k = Math.floor(Math.random() * 4) - 1;
  return { type, g: `(c4)(${haut(T[ok], k)})(::)`, ok, r: bat([ok, ...bat(n.filter(x => x !== ok)).slice(0, 3)]) };
}
const ecrans = {
  async chant(id) {
    const D = await charge('chants');
    if (id && D.c[id]) return retour('repertoire', 'Tous les chants') + await piece(id, D, '') + src;
    if (!cal()[lirejour()]) return navJour() + horsCal();
    const L = await charge('chant-lecons'), [i, r] = D.j[lirejour()];
    return navJour() + `<p class="theme">${esc(D.n[r])}</p>` + await piece(i, D, '') +
      `<h2>Apprendre</h2><ul class="liste">${L.map((x, k) => `<li><a href="#lecon-${k + 1}"><span>${k + 1}. ${esc(x.t)}<small>${esc(x.s)}</small></span>${fl(1)}</a></li>`).join('')}</ul>` +
      `<h2>S’exercer</h2><ul class="liste">${Object.entries(EX).map(([k, t]) => `<li><a href="#exercice-${k}">${t}${fl(1)}</a></li>`).join('')}<li><a href="#repertoire">Tous les chants<small>${Object.keys(D.c).length}</small></a></li></ul>` + src;
  },
  async lecon(n) {
    const [L, D] = await Promise.all([charge('chant-lecons'), charge('chants')]), i = +n - 1, x = L[i]; if (!x) return ecrans.chant(); donnees = [];
    return retour('chant', 'Chant') + `<p class="theme">Leçon ${n} sur ${L.length}</p><h1>${esc(x.t)}</h1><p class="sous">${esc(x.s)}</p><div class="txt lect">${x.b.map(b => bloc(b, D)).join('')}</div>` +
      `<div class="bts">${L[i + 1] ? `<a class="bt large" href="#lecon-${i + 2}"><span>Leçon suivante : ${esc(L[i + 1].t)}</span>${fl(1)}</a>` : `<a class="bt large" href="#exercice-neumes">S’exercer${fl(1)}</a>`}</div><p class="src">Leçon rédigée par une IA pour cette appli, d’après la méthode de Solesmes et la préface du Liber usualis. Touche une portée pour l’écouter.</p>`;
  },
  async repertoire() {
    const D = await charge('chants'), O = {}, ord = ['Antienne à la Sainte Vierge', 'Hymnes et chants', 'Ordinaire de la messe', 'Introïts du dimanche et des fêtes', 'Communions du dimanche'];
    for (const [i, c] of Object.entries(D.c)) { const k = /Sainte Vierge/.test(c[1]) && !/^Ordinaire/.test(c[1]) ? 0 : /^Ordinaire/.test(c[1]) ? 2 : c[1] === 'Introït' ? 3 : c[1] === 'Communion' ? 4 : 1; (O[k] ??= []).push([i, c]); }
    return retour('chant', 'Chant du jour') + `<h1>Tous les chants</h1><p class="sous">${Object.keys(D.c).length} partitions à écouter et à travailler.</p>` + [0, 1, 2, 3, 4].map(k => { const l = O[k].sort((a, b) => k < 3 ? a[1][3] - b[1][3] || a[1][0].localeCompare(b[1][0]) : a[1][0].localeCompare(b[1][0])), h = `<ul class="liste">${l.map(([i, c]) => `<li><a href="#chant-${i}"><span>${esc(c[0])}<small>${esc([k === 1 ? c[1] : '', MODE(c[2]), k < 3 ? NIV[c[3]] : ''].filter(Boolean).join(', '))}</small></span>${fl(1)}</a></li>`).join('')}</ul>`; return k < 3 ? `<h2>${ord[k]}</h2>${h}` : `<details class="mart"><summary>${ord[k]} (${l.length})</summary>${h}</details>`; }).join('');
  },
  async exercice(t) {
    if (!EX[t]) t = 'neumes'; if (q?.type !== t || q.fait) { if (q?.type !== t) pts = [0, 0]; q = question(t); } donnees = [];
    return retour('chant', 'Chant') + `<h1>${EX[t]}</h1><p class="sous">${pts[1] ? `${pts[0]} bonne${pts[0] > 1 ? 's' : ''} réponse${pts[0] > 1 ? 's' : ''} sur ${pts[1]}` : t === 'notes' ? 'Regarde bien la clé, puis choisis le nom de la note.' : 'Choisis le nom du neume.'}</p>` + portee(q.g, { t: 2, nom: 'Neume à reconnaître', cl: 'quiz' }) +
      `<div class="bts reponses${t === 'notes' ? ' sept' : ''}">${q.r.map(r => `<button class="bt" data-rep="${esc(r)}">${esc(r)}</button>`).join('')}</div><p id="verdict" role="status"></p><div id="suite" hidden><button class="bt plein large" data-suite>Question suivante</button></div><p style="margin-top:20px"><a class="bt" href="#lecon-${t === 'notes' ? 2 : 4}">Revoir la leçon</a></p>`;
  }
};
document.addEventListener('click', e => {
  const b = e.target.closest('[data-ecoute],[data-phrase],[data-vit],[data-ton],[data-strophes],[data-rep],[data-suite],[data-gabc]'); if (!b) return; const d = b.dataset, el = vues.find(v => v.z.classList.contains('grande'));
  if ('ecoute' in d) { if (joue?.el.grand) { el.repr = joue.vu; arrete(); } else if (el) { el.grand = true; el.phrase = !!reg.phrase; const i = el.repr ?? 0; lance(el, i >= deroule(el).length - 2 ? 0 : i); el.repr = 0; } }
  else if ('phrase' in d) { regler('phrase', !reg.phrase); b.setAttribute('aria-pressed', !!reg.phrase); if (el) el.phrase = !!reg.phrase; }
  else if (d.vit) { regler('vit', d.vit); $$('[data-vit]').forEach(x => x.setAttribute('aria-pressed', x.dataset.vit === d.vit)); }
  else if (d.ton) { regler('ton', Math.max(-12, Math.min(14, reg.ton + +d.ton))); $('#ton').textContent = tonTexte(); if (joue) joue.tr = ecart(joue.el.ev); else if (el) { el.grand = true; son().then(() => { const v = deroule(el).find(x => x.n); if (v) voix(v.m + ecart(el.ev), ac.currentTime + .05, .7); }); } }
  else if ('strophes' in d) { regler('strophes', !reg.strophes); K.affiche(true); }
  else if (d.rep) {
    if (q.fait) return; q.fait = true; const bon = d.rep === q.ok; pts[0] += bon; pts[1]++;
    $$('[data-rep]').forEach(x => { x.disabled = true; if (x.dataset.rep === q.ok) x.classList.add('bon'); }); if (!bon) b.classList.add('faux');
    $('#verdict').textContent = bon ? 'Oui, c’est cela.' : `Non : c’était ${q.type === 'notes' ? 'un ' : 'un '}${q.ok.toLowerCase()}.`; $('#suite').hidden = false; if (vues[0]) lance(vues[0]);
  }
  else if ('suite' in d) K.affiche(true);
  else if ('gabc' in d) {
    const v = vues.find(x => x.z === b); if (!v) return;
    if (!b.classList.contains('grande')) { if (joue?.el === v) arrete(); else if (!b.classList.contains('quiz') || q?.fait) lance(v); return; }
    v.grand = true; v.phrase = !!reg.phrase; let mieux = null, dm = 1e9; // la note la plus proche du doigt
    deroule(v).forEach((x, i) => { const r = x.n?.svgNode?.getBoundingClientRect(); if (!r) return; const dx = Math.max(r.left - e.clientX, 0, e.clientX - r.right), dy = Math.max(r.top - e.clientY, 0, e.clientY - r.bottom), k = dx + dy * 1.6; if (k < dm) { dm = k; mieux = i; } });
    if (mieux !== null && dm < 90) lance(v, mieux);
  }
});
document.addEventListener('visibilitychange', () => { if (document.hidden) arrete(); });
return { ecrans, pose, arrete };
};

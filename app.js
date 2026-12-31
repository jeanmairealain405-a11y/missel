'use strict';
/* Missel et bréviaire 1962. Aucune dépendance, aucun compte : le carnet reste sur l'appareil. */
{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const vue = $('#vue');
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const HEURES = [['Matutinum', 'Matines', 0], ['Laudes', 'Laudes', 5], ['Prima', 'Prime', 7], ['Tertia', 'Tierce', 9], ['Sexta', 'Sexte', 12], ['Nona', 'None', 14], ['Vespera', 'Vêpres', 16], ['Completorium', 'Complies', 20]];
const NOM = Object.fromEntries(HEURES.map(h => [h[0], h[1]]));

/* ---------- Dates (toujours en heure locale) ---------- */
const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const lire = s => { const [a, m, j] = s.split('-').map(Number); return new Date(a, m - 1, j, 12); };
const plus = (s, n) => { const d = lire(s); d.setDate(d.getDate() + n); return iso(d); };
const auj = () => iso(new Date());
const long = (s, o = { weekday: 'long', day: 'numeric', month: 'long' }) => { const t = lire(s).toLocaleDateString('fr-FR', o).replace(/\b1 (?=[a-zéû])/, '1er '); return t[0].toUpperCase() + t.slice(1); };

/* ---------- Mémoire de l'appareil ---------- */
const lit = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const ecrit = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { avis('Impossible d’enregistrer sur cet appareil.'); return false; } };
let carnet = lit('missel.carnet', {});
const reg = Object.assign({ t: 1, gestes: true, messe: 'propre', forme: '1962', saint: '62', carnet: 'mois' }, lit('missel.reglages', {}));
const note = j => carnet[j] || {};
const noter = (j, k, v) => {
  const n = { ...note(j) };
  if (k === 'o') { const s = new Set(n.o || []); s.has(v) ? s.delete(v) : s.add(v); n.o = HEURES.map(h => h[0]).filter(h => s.has(h)); if (!n.o.length) delete n.o; }
  else if (n[k]) delete n[k]; else n[k] = 1;
  if (Object.keys(n).length) carnet[j] = n; else delete carnet[j];
  ecrit('missel.carnet', carnet);
};
const regler = (k, v) => { reg[k] = v; ecrit('missel.reglages', reg); };
const taille = () => document.documentElement.style.setProperty('--t', reg.t);
let minuteur;
function avis(t) { const a = $('#avis'); a.textContent = t; a.classList.add('vu'); clearTimeout(minuteur); minuteur = setTimeout(() => a.classList.remove('vu'), 4200); }

/* ---------- Données ---------- */
const cache = {};
const charge = n => cache[n] ??= fetch(`data/${n}.json`).then(r => { if (!r.ok) throw Error(n); return r.json(); }).catch(e => { delete cache[n]; throw e; });
async function textes(j, cle) {
  const [com, m] = await Promise.all([charge('commun'), charge(j.slice(0, 7))]);
  const li = i => i < com.length ? com[i] : m.L[i - com.length], jour = m.J[j.slice(8)];
  return { parties: jour[cle].map(c => m.C[c].map(x => x.map(li))), titre: jour.t?.[cle] };
}
let cal, jour = auj();
const messes = {}; // messe choisie les jours où il y en a plusieurs

/* ---------- Mise en page des textes ---------- */
const nu = l => l.replace(/<[^>]+>/g, '');
const rub = l => /^<i>[^<]*<\/i>$/.test(l.trim()) && nu(l).length > 22;
const ligne = (a, b) => {
  if (a === undefined || b === undefined || a === b || nu(a) === nu(b)) { const x = b ?? a; return `<div class="seul${rub(x) ? ' rub' : ''}">${x}</div>`; }
  return `<div class="l${rub(a) && rub(b) ? ' rub' : ''}"><div lang="la">${a}</div><div>${b}</div></div>`;
};
function paire(la, fr) {
  if (!la.length) return fr.map(x => `<div class="seul f">${x}</div>`).join('');
  if (la.length === fr.length) return la.map((x, i) => ligne(x, fr[i])).join('');
  const c = (x, l) => `<div${l}>${x.map(y => `<div class="${rub(y) ? 'rub' : ''}" style="margin-bottom:.34em">${y}</div>`).join('')}</div>`;
  return `<div class="l">${c(la, ' lang="la"')}${c(fr, '')}</div>`;
}
function corps(parties) {
  const sauts = []; let n = 0;
  const h = parties.map(([la, fr]) => {
    const t = fr[0]?.[0] === '#' ? fr[0] : null, titre3 = x => x[0] === '#' ? `<b>${x.slice(1)}</b>` : x;
    const a = la.slice(la[0]?.[0] === '#' ? 1 : 0).map(titre3), b = fr.slice(t ? 1 : 0).map(titre3);
    if (t) sauts.push([`s${++n}`, t.slice(1)]);
    return (t ? `<h2 id="s${n}">${t.slice(1)}</h2>` : '<div style="height:.7em"></div>') + paire(a, b);
  }).join('');
  return { h, sauts };
}
const barre = s => s.length > 2 ? `<div class="saut">${s.map(([i, t]) => `<a href="#${i}" data-saut="${i}">${t}</a>`).join('')}</div>` : '';
const lettrine = c => `<svg viewBox="0 0 112 112" aria-hidden="true"><rect width="112" height="112" fill="#D9A73C"/><rect x="5" y="5" width="102" height="102" fill="#A32A1C"/><rect x="11" y="11" width="90" height="90" fill="#1D3C7A"/><g fill="none" stroke="#8FB0E0" stroke-width="1.3"><path d="M18 94C18 72 26 66 34 72C41 78 34 88 27 84M94 18C94 40 88 47 80 42C72 36 79 26 86 30M94 94C78 94 70 88 76 80C82 73 91 79 87 86M18 18C18 32 23 38 29 34C35 29 29 21 23 25"/></g><g fill="#F4D27A"><circle cx="92" cy="58" r="2.2"/><circle cx="20" cy="54" r="2.2"/><circle cx="58" cy="94" r="2.2"/></g><text x="56" y="84" text-anchor="middle" font-family="Titre,serif" font-weight="700" font-size="84" fill="#F4D27A">${esc(c)}</text></svg>`;
const sansAccent = c => c.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toUpperCase();
const fl = d => `<svg width="12" height="20" viewBox="0 0 12 20" aria-hidden="true"><path d="${d < 0 ? 'M10 2L2 10L10 18' : 'M2 2L10 10L2 18'}" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>`;
const navJour = () => `<div class="jour"><button data-jour="-1" aria-label="Jour précédent">${fl(-1)}</button><label><input type="date" id="date" value="${jour}" aria-label="Choisir une date"><span>${long(jour, { weekday: 'long', day: 'numeric', month: 'long', ...(jour.slice(0, 4) !== auj().slice(0, 4) && { year: 'numeric' }) })}</span></label><button data-jour="1" aria-label="Jour suivant">${fl(1)}</button></div>`;
const retour = (h, t) => `<a class="retour" href="#${h}">${fl(-1)}${t}</a>`;
const horsCal = () => { const k = Object.keys(cal); return `<h1>Pas encore de textes</h1><p class="sous">Le missel va du ${long(k[0], { day: 'numeric', month: 'long', year: 'numeric' }).toLowerCase()} au ${long(k.at(-1), { day: 'numeric', month: 'long', year: 'numeric' }).toLowerCase()}.</p><p style="margin-top:16px"><button class="bt" data-auj>Revenir à aujourd’hui</button></p>`; };
const penitence = (j, c) => {
  if (/^Mercredi des Cendres/i.test(c[0]) || /^Vendredi Saint/i.test(c[0])) return 'Jeûne et abstinence';
  return lire(j).getDay() === 5 && c[3] !== '1re classe' ? 'Vendredi, jour de pénitence' : '';
};
/* ---------- Lecture quotidienne : un thème par jour de la semaine ---------- */
const ORDRE = ['liturgie', 'catechisme', 'theologie', 'philosophie', 'magistere', 'spirituel', 'marie'], LUNDI0 = '2026-12-28', PERES = [6, 3, 5, 1, 4, 2]; // jour des Pères de l'Église, différent chaque semaine à partir du 4 janvier 2027
const ecart = (a, b) => Math.round((lire(a) - lire(b)) / 864e5);
function lectureDu(j, I) { // toujours la même lecture pour une même date
  const d = lire(j).getDay(), sem = Math.floor(ecart(j, LUNDI0) / 7), noel = `${j.slice(0, 4)}-12-25`;
  if (!d && j < noel && ecart(noel, j) <= 28) { // les quatre dimanches de l'Avent
    const l = I.themes.find(t => t.id === 'avent').l; return ['avent', (((+j.slice(0, 4) - 2027) * 4 + 4 - Math.ceil(ecart(noel, j) / 7)) % l.length + l.length) % l.length];
  }
  const p = I.themes.find(x => x.id === 'peres'), aux = s => p && s > 0 ? PERES[s % 6] : -1;
  if (aux(sem) === d) return ['peres', p.ordre[(sem - 1) % p.ordre.length]];
  let s = sem; for (let k = 1; k < sem; k++) if (aux(k) === d) s--; // la lecture remplacée est lue la semaine suivante
  const t = I.themes.find(x => x.id === ORDRE[d]), n = t.l.length, i = (s % n + n) % n;
  return [t.id, t.ordre ? t.ordre[i] : i];
}
const auteur = (I, x) => `${I.oeuvres[x.o].a}, ${I.oeuvres[x.o].o}`;
function pageLecture(p, cat) { // ¿ marque une question du catéchisme, # un intertitre
  let lettre = !cat;
  return p.map(x => {
    if (x[0] === '¿') return `<p class="q">${esc(x.slice(1))}</p>`;
    if (x[0] === '#') return `<h2>${esc(x.slice(2))}</h2>`;
    const m = x.match(/^(\d+(?:\.|°)) (.*)$/s), c = lettre && /^[A-ZÀÂÉÈÊÎÔÇ]/.test(x) ? x[0] : ''; lettre = false;
    return m ? `<p><u>${m[1]}</u> ${esc(m[2])}</p>` : c ? `<p class="lettre">${lettrine(sansAccent(c)).replace('aria-hidden="true"', `role="img" aria-label="${c}"`)}${esc(x.slice(1))}</p>` : `<p>${esc(x)}</p>`;
  }).join('');
}
/* ---------- Images : gravures et miniatures anciennes ---------- */
const images = () => charge('images').catch(() => null); // l'appli reste utilisable sans elles
const figure = (I, id, cl = '', leg = true) => { const x = I?.i[id]; return x ? `<figure class="pl ${cl}"><img src="images/${id}.webp" width="${x[2]}" height="${x[3]}" alt="${esc(x[0])}">${leg ? `<figcaption>${esc(x[0])}<small>${esc(I.c[x[1]])}</small></figcaption>` : ''}</figure>` : ''; };
/* ---------- Saint du jour, dans les deux calendriers ---------- */
function saintsDu(S, j, f) { // une entrée : [nom, [vies], image, rang]
  let md = j.slice(5); const a = +j.slice(0, 4);
  if (f === 'vi') return [...(S.mo[j] || []), ...(S.o[md] || [])];
  if (a % 4 === 0 && md >= '02-24' && md <= '02-29') md = md === '02-24' ? 'x' : '02-' + (+md.slice(3) - 1); // années bissextiles : décalage d'un jour après le 24 février
  return [...(S.mf[j] || []), ...(S.f[md] || [])];
}
const vieDe = (S, x) => x[1].map(v => { const p = S.v[v]; return p.map((t, i) => { const c = i || !/^[A-ZÀÂÉÈÊÎÔÇ]/.test(t) ? '' : t[0]; return c ? `<p class="lettre">${lettrine(sansAccent(c)).replace('aria-hidden="true"', `role="img" aria-label="${c}"`)}${esc(t.slice(1))}</p>` : `<p>${esc(t)}</p>`; }).join(''); }).join('');
const entete = c => `<h1>${esc(c[0])}</h1><p class="sous">${[c[3], c[2] && `ornements ${{ blanc: 'blancs', rouge: 'rouges', vert: 'verts', violet: 'violets', rose: 'roses', noir: 'noirs' }[c[2]]}`].filter(Boolean).map(esc).join(', ')}</p>`;

/* ---------- Écrans ---------- */
const ecrans = {
  async jour() {
    const c = cal[jour]; if (!c) return navJour() + horsCal();
    let lec = ''; try { const I = await charge('lectures'), [t, i] = lectureDu(jour, I), x = I.themes.find(y => y.id === t).l[i]; lec = `<h2>Lecture du jour</h2><ul class="liste"><li><a href="#lecture"><span>${esc(x[0])}<small>${esc(I.oeuvres[x[1]].a)}</small></span>${fl(1)}</a></li></ul>`; } catch { /* l'écran reste utilisable sans la lecture */ }
    let sts = ''; try {
      const [S, I] = await Promise.all([charge('saints'), images()]), li = (f, t) => { const L = saintsDu(S, jour, f), x = L[0], im = x ? x[2] : f === '62' ? S.s[jour.slice(5)] : ''; return `<li><a href="#saint-${f}">${im && I?.i[im] ? `<img src="images/${im}.webp" alt="" width="52" height="66">` : ''}<span>${x ? L.map(y => esc(y[0].split(',')[0])).join('<br>') : 'Pas de saint fêté ce jour'}<small>${t}</small></span>${fl(1)}</a></li>`; };
      sts = `<h2>Saint du jour</h2><ul class="liste vign">${li('62', 'calendrier de 1962')}${li('vi', 'calendrier actuel')}</ul>`;
    } catch { /* idem */ }
    try { const D = await charge('chants'), [i, r] = D.j[jour], x = D.c[i]; lec += `<h2>Chant du jour</h2><ul class="liste"><li><a href="#chant"><span lang="la">${esc(x[0])}<small lang="fr">${esc(D.n[r])}</small></span>${fl(1)}</a></li></ul>`; } catch { /* idem */ }
    const n = note(jour), h = new Date().getHours(), ici = jour === auj() ? HEURES.filter(x => x[2] <= h).at(-1)[0] : '';
    const mots = c[5].split(' '), p = penitence(jour, c), soir = h >= 17 || h < 3;
    const mem = c[4].filter(x => x[0] === 'Mémoire');
    return navJour() + entete(c) +
      mem.map(x => `<p class="sous">Mémoire : ${esc(x[1])}</p>`).join('') + (p ? `<p class="sous" style="color:var(--verm);font-weight:500">${p}</p>` : '') +
      (c[5] ? `<a class="enl" href="#messe">${lettrine(sansAccent(c[5][0]))}<div><b lang="la">${esc(c[5].slice(1))}</b><em>${esc(c[6])}</em><span>La messe du jour</span></div></a>` : `<p style="margin-top:18px"><a class="bt" href="#messe">La messe du jour</a></p>`) +
      `<h2>Mes offices</h2><div class="heures">${HEURES.map(x => `<a href="#office-${x[0]}" class="${(n.o || []).includes(x[0]) ? 'fait' : ''}${x[0] === ici ? ' ici' : ''}"${(n.o || []).includes(x[0]) ? ' aria-label="' + x[1] + ', prié"' : ''}>${x[1]}</a>`).join('')}</div>` + sts + lec +
      `<h2>Ma journée</h2><div class="bts">${bouton('r', 'J’ai fait mon oraison', n.r, 'large')}${bouton('m', 'J’étais à la messe', n.m)}${bouton('c', 'Je me suis confessé', n.c)}${bouton('l', 'J’ai fait ma lecture spirituelle', n.l, 'large')}${bouton('g', 'J’ai travaillé mon chant', n.g, 'large')}</div>` +
      `<h2>Prières</h2><ul class="liste"><li><a href="#priere-${soir ? 'soir' : 'matin'}">Prière du ${soir ? 'soir' : 'matin'}${fl(1)}</a></li><li><a href="#priere-rosaire">Chapelet<small>${MYST[lire(jour).getDay()]}</small></a></li></ul>` +
      '<div id="installer"></div>';
  },
  async saint(f) {
    if (!cal[jour]) return navJour() + horsCal();
    if (f === '62' || f === 'vi') { if (reg.saint !== f) regler('saint', f); }
    const [S, I, M] = await Promise.all([charge('saints'), images(), charge('martyrologe')]), v = reg.saint, L = saintsDu(S, jour, v), md = +jour.slice(0, 4) % 4 === 0 && /^02-2[5-9]$/.test(jour.slice(5)) ? '02-' + (+jour.slice(8) - 1) : jour.slice(5), seul = v === '62' && !L.length && S.s[md], m = M[md] || [];
    const src = new Set();
    let h = navJour() + `<div class="choix">${pression('saint', '62', 'Calendrier de 1962')}${pression('saint', 'vi', 'Calendrier actuel')}</div>`;
    if (!L.length) h += `<h1 style="margin-top:18px">Pas de saint fêté ce jour</h1><p class="sous">${v === '62' ? 'Le missel de 1962' : 'Le calendrier romain actuel'} n’a pas de fête de saint à cette date. Voici ceux dont le martyrologe fait mémoire.</p>` + (seul ? figure(I, seul) : '');
    L.forEach((x, i) => {
      const [n, ...t] = x[0].split(', '), T = i ? 'h2' : 'h1', s = [t.join(', '), v === 'vi' && (x[3] || '')].filter(Boolean).map(y => y[0].toUpperCase() + y.slice(1)).join('. ');
      x[1].forEach(y => src.add(y[0]));
      h += `<section class="st"><${T}>${esc(n)}</${T}>${s ? `<p class="sous">${esc(s)}</p>` : ''}${figure(I, x[2])}<div class="txt lect">${vieDe(S, x)}</div></section>`;
    });
    if (m.length) h += `<details class="mart"${L.length ? '' : ' open'}><summary>Martyrologe romain de ce jour</summary><div class="txt lect">${m.map(p => `<p>${esc(p)}</p>`).join('')}</div></details>`;
    return h + `<p class="src">${src.has('d') ? 'Vie : leçons des matines du bréviaire romain, traduction du projet Divinum Officium. Ces récits anciens mêlent parfois l’histoire et la légende. ' : ''}${src.has('r') ? `${src.has('d') ? 'Les autres textes sont des résumés rédigés' : 'Résumé rédigé'} par une IA pour cette appli, d’après l’Écriture, les traditions anciennes et des notices de référence. ` : ''}Martyrologe : traduction du projet Divinum Officium.</p>`;
  },
  async messe() {
    const c = cal[jour]; if (!c) return navJour() + horsCal();
    const I = await images();
    let h = navJour() + entete(c) + figure(I, I?.[reg.forme === 'vi' ? 'v' : 'm'][jour]) + `<div class="choix">${pression('forme', '1962', 'Missel de 1962')}${pression('forme', 'vi', 'Paul VI')}</div>`;
    if (reg.forme === 'vi') return h + '<div id="aelf"><p class="doux" style="margin-top:20px">Chargement des lectures…</p></div>';
    const mm = c[7], no = mm && (messes[jour] || mm[0]);
    const { parties } = await textes(jour, (reg.messe === 'propre' ? 'P' : 'M') + (mm ? no : '')), k = corps(parties);
    if (mm) h += `<div class="choix" style="border-width:1px;margin-top:2px">${mm[1].map((t, i) => `<button data-messe="${i + 1}" aria-pressed="${no === i + 1}">${t}</button>`).join('')}</div>`;
    h += `<div class="choix" style="border-width:1px;margin-top:2px">${pression('messe', 'propre', 'Propre du jour')}${pression('messe', 'entiere', 'Messe entière')}</div>`;
    if (reg.messe === 'entiere') h += `<label class="coche"><input type="checkbox" id="gestes"${reg.gestes ? ' checked' : ''}>Afficher les gestes et rubriques</label>`;
    return h + barre(k.sauts) + `<div class="txt${reg.messe === 'entiere' && !reg.gestes ? ' sansgestes' : ''}">${k.h}</div>` +
      `<p style="margin-top:24px">${bouton('m', 'J’étais à la messe', note(jour).m)}</p>`;
  },
  offices() {
    const c = cal[jour]; if (!c) return navJour() + horsCal();
    const n = note(jour).o || [];
    return navJour() + entete(c) + `<ul class="liste" style="margin-top:14px">${HEURES.map(x => `<li><a href="#office-${x[0]}"><span>${x[1]} <small lang="la">${{ Matutinum: 'Matutinum', Laudes: 'Laudes', Prima: 'Prima', Tertia: 'Tertia', Sexta: 'Sexta', Nona: 'Nona', Vespera: 'Vesperæ', Completorium: 'Completorium' }[x[0]]}</small></span>${n.includes(x[0]) ? '<small class="ok">Prié</small>' : fl(1)}</a></li>`).join('')}</ul>`;
  },
  async office(cle) {
    if (!NOM[cle]) return ecrans.offices();
    const c = cal[jour]; if (!c) return retour('offices', 'Offices') + horsCal();
    const { parties, titre } = await textes(jour, cle), k = corps(parties), i = HEURES.findIndex(h => h[0] === cle), s = HEURES[i + 1];
    return retour('offices', 'Offices') + `<h1>${NOM[cle]}</h1><p class="sous">${long(jour)}, ${esc(titre || c[0])}</p>` + figure(await images(), MINI[cle], 'haut') + barre(k.sauts) + `<div class="txt">${k.h}</div>` +
      `<div class="bts"><button class="bt large" data-heure="${cle}" aria-pressed="${(note(jour).o || []).includes(cle)}">${(note(jour).o || []).includes(cle) ? NOM[cle] + ' : prié' : 'J’ai prié : ' + NOM[cle].toLowerCase()}</button>${s ? `<a class="bt large" style="border-width:0" href="#office-${s[0]}">${s[1]}${fl(1)}</a>` : ''}</div>`;
  },
  async lecture(ref) {
    const I = await charge('lectures'), libre = /^[a-z]+\.\d+$/.test(ref), [t, i] = libre ? ref.split('.') : lectureDu(jour, I), th = I.themes.find(x => x.id === t);
    const x = th && (await charge('lecture-' + t))[+i]; if (!x) return ecrans.lectures();
    const o = I.oeuvres[x.o], n = +i + 1 < th.l.length ? th.l[+i + 1] : null, suite = x.n && x.n[0] < x.n[1], lu = note(jour).l;
    const min = Math.max(1, Math.round(x.p.join(' ').split(/\s+/).length / 190));
    return (libre ? retour('lectures-' + t, th.nom) : navJour() + `<p class="theme">${esc(th.nom)}</p>`) + `<h1>${esc(x.t)}</h1><p class="sous">${esc(auteur(I, x))}${x.s ? `<br>${esc(x.s)}` : ''}${x.n ? `, ${x.n[0]} sur ${x.n[1]}` : ''}<br>${o.g ? `Tradition ${o.g === 'grec' ? 'grecque' : 'latine'}, ` : ''}${min} minute${min > 1 ? 's' : ''} de lecture</p>` +
      `<div class="txt lect">${pageLecture(x.p, x.o === 'cat')}</div>` +
      `<div class="bts"><button class="bt large" data-note="l" aria-pressed="${!!lu}">${lu ? 'Lecture faite' : 'J’ai fait ma lecture'}</button>${n ? `<a class="bt large" style="border-width:0" href="#lecture-${t}.${+i + 1}"><span>${suite ? 'Lire la suite' : 'Continuer : ' + esc(n[0])}</span>${fl(1)}</a>` : ''}</div>` +
      `<p style="margin-top:6px"><a class="bt" href="#lectures">Toutes les lectures</a></p>` +
      `<p class="src">Source : ${esc(o.a)}, ${esc(o.o)}. ${esc(o.e)}.${o.n ? ' ' + esc(o.n) : ''}${o.x ? ' Le titre de l’extrait est donné par l’appli ; le texte est celui de l’édition citée.' : ''}</p>`;
  },
  async lectures(t) {
    const I = await charge('lectures'), th = I.themes.find(x => x.id === t);
    if (!th) return retour('lecture', 'Lecture du jour') + `<h1>Toutes les lectures</h1><p class="sous">Des textes de l’Église, des saints et des docteurs, un thème par jour. Une fois par semaine, un Père de l’Église prend la place du thème du jour.</p><ul class="liste" style="margin-top:12px">${I.themes.map(x => `<li><a href="#lectures-${x.id}"><span>${esc(x.nom)}<small>${/^(les|une)/.test(x.jour) ? '' : 'le '}${x.jour}, ${x.l.length} lectures</small></span>${fl(1)}</a></li>`).join('')}</ul>`;
    let avant = '', h = '';
    th.l.forEach((x, i) => {
      if (x[1] !== avant) { h += `${avant ? '</ul>' : ''}<h2>${esc(I.oeuvres[x[1]].a)}<small>${esc(I.oeuvres[x[1]].o)}</small></h2><ul class="liste">`; avant = x[1]; }
      if (!x[3] || x[3][0] === 1) h += `<li><a href="#lecture-${t}.${i}"><span>${esc(x[0])}${x[2] || x[3] ? `<small>${esc([x[2], x[3] && `${x[3][1]} pages`].filter(Boolean).join(', '))}</small>` : ''}</span>${fl(1)}</a></li>`;
    });
    return retour('lectures', 'Toutes les lectures') + `<h1>${esc(th.nom)}</h1>${t === 'peres' ? '<p class="sous">Les auteurs de tradition grecque d’abord, puis les latins.</p>' : ''}<div class="titres">${h}</ul></div>`;
  },
  async prieres() {
    const P = await charge('prieres'), g = [...new Set(P.map(p => p.g))];
    return '<h1>Prières</h1>' + g.map(x => `<h2>${esc(x)}</h2><ul class="liste">${P.filter(p => p.g === x).map(p => `<li><a href="#priere-${p.id}">${esc(p.t)}${p.n ? `<small>${esc(p.n)}</small>` : fl(1)}</a></li>`).join('')}</ul>`).join('');
  },
  async priere(id) {
    const p = (await charge('prieres')).find(x => x.id === id); if (!p) return ecrans.prieres();
    const ajd = MYST[new Date().getDay()].replace('mystères ', ''), I = await images(), sta = x => figure(I, id === 'croix' && IST[x.h.split('.')[0]], 'petit', false);
    return retour('prieres', 'Prières') + `<h1>${esc(p.t)}</h1>${figure(I, IPR[id], IPR[id]?.[0] === 'h' ? 'haut' : '')}<div class="txt">${p.b.map(x =>
      x.h ? `<h2>${x.h}</h2>${sta(x)}` : x.r ? `<div class="seul"><i>${x.r}</i></div>` : x.f ? `<div class="f">${x.f.map(y => `<p>${y}</p>`).join('')}</div>` :
      x.m ? `<div class="myst${x.m.endsWith(ajd) ? ' ajd' : ''}"><h3>${x.m}</h3>${figure(I, IMY.find(y => y[0].test(x.m))?.[1], 'petit', false)}<p class="doux">${x.m.endsWith(ajd) ? 'Aujourd’hui' : 'Le ' + x.j}</p><ol>${x.l.map(([a, b]) => `<li>${a} <small>fruit : ${b}</small></li>`).join('')}</ol></div>` : paire(x.la, x.fr)).join('')}</div><p class="src">Source : ${esc(p.s)}</p>`;
  },
  carnet() {
    const [a, m] = mois.split('-').map(Number), prem = (new Date(a, m - 1, 1).getDay() + 6) % 7, nb = new Date(a, m, 0).getDate(), J = auj();
    const js = Array.from({ length: nb }, (_, i) => `${mois}-${String(i + 1).padStart(2, '0')}`);
    const n = note(choisi), t = js.reduce((s, j) => { const x = note(j); s.o += (x.o || []).length; s.m += x.m || 0; s.l += x.l || 0; s.g += x.g || 0; s.r += x.r || 0; return s; }, { o: 0, m: 0, l: 0, g: 0, r: 0 });
    const conf = Object.keys(carnet).filter(j => carnet[j].c && j <= J).sort().at(-1), ec = conf && Math.round((lire(J) - lire(conf)) / 864e5);
    return `<h1>Carnet</h1><p class="sous">Dernière confession : ${conf ? `${long(conf, { day: 'numeric', month: 'long' })}${ec ? `, il y a ${ec} jour${ec > 1 ? 's' : ''}` : ', aujourd’hui'}` : 'pas encore notée'}.</p><div class="choix">${pression('carnet', 'mois', 'Mon mois')}${pression('carnet', 'buts', 'Mes objectifs')}</div>` + (reg.carnet === 'buts' ? objectifs(J) :
      `<div class="jour" style="margin-top:14px"><button data-mois="-1" aria-label="Mois précédent">${fl(-1)}</button><label><span>${long(mois + '-01', { month: 'long', year: 'numeric' })}</span></label><button data-mois="1" aria-label="Mois suivant">${fl(1)}</button></div>` +
      `<div class="mois">${['lu', 'ma', 'me', 'je', 've', 'sa', 'di'].map(x => `<span>${x}</span>`).join('')}${'<span></span>'.repeat(prem)}${js.map(j => { const x = note(j); return `<button data-choix="${j}" class="${j === J ? 'ajd' : ''}" aria-pressed="${j === choisi}" aria-label="${long(j)}, ${(x.o || []).length} offices${x.r ? ', oraison' : ''}${x.m ? ', messe' : ''}${x.c ? ', confession' : ''}"${j > J ? ' disabled' : ''}>${+j.slice(8)}<i style="--n:${(x.o || []).length}"></i><em>${x.r ? FLAMME : ''}${x.m ? CROIX : ''}${x.c ? CLE : ''}</em></button>`; }).join('')}</div>` +
      `<div class="legende"><span><i></i>offices priés</span><span>${FLAMME}oraison</span><span>${CROIX}messe</span><span>${CLE}confession</span></div>` +
      `<p class="sous">Ce mois-ci : ${t.o} office${t.o > 1 ? 's' : ''}, ${t.m} messe${t.m > 1 ? 's' : ''}, ${t.r} oraison${t.r > 1 ? 's' : ''}, ${t.l} lecture${t.l > 1 ? 's' : ''}, ${t.g} chant${t.g > 1 ? 's' : ''}.</p>` +
      `<h2>${long(choisi)}</h2><div class="heures">${HEURES.map(x => `<a href="#carnet" role="button" data-coche="${x[0]}" aria-pressed="${(n.o || []).includes(x[0])}" class="${(n.o || []).includes(x[0]) ? 'fait' : ''}">${x[1]}</a>`).join('')}</div><div class="bts">${bouton('r', 'Oraison', n.r, 'large')}${bouton('m', 'Messe', n.m)}${bouton('c', 'Confession', n.c)}${bouton('l', 'Lecture spirituelle', n.l, 'large')}${bouton('g', 'Chant travaillé', n.g, 'large')}</div>`) +
      `<h2>Taille du texte</h2><div class="taille"><button data-taille="-.1" aria-label="Plus petit">A−</button><button data-taille=".1" aria-label="Plus grand" style="font-size:22px">A+</button><span class="txt">Pater noster</span></div>` +
      `<h2>Sauvegarde</h2><p class="doux">Le carnet reste sur ce téléphone. Garde une copie si tu en changes.</p><div class="bts"><button class="bt" data-sauve>Enregistrer une copie</button><label class="bt" style="cursor:pointer">Reprendre une copie<input type="file" id="reprise" accept="application/json,.json" style="position:absolute;opacity:0;width:1px;height:1px"></label></div>` +
      `<p class="src">Textes de 1962 : projet Divinum Officium, licence MIT. Lectures de la forme Paul VI : AELF, chargées depuis leur site pour un usage personnel. Lectures quotidiennes : éditions anciennes libres de droits, la source est indiquée sous chaque texte. Images : gravures de Jacques Callot (1636), Julius Schnorr von Carolsfeld (1860) et Max Schmalzl, Très Riches Heures du duc de Berry, et portraits de Wikimedia Commons. Partitions : GregoBase.</p>`;
  }
};
const MINI = { Matutinum: 'h26', Laudes: 'h38', Prima: 'h44', Tertia: 'h48', Sexta: 'h52', Nona: 'h54', Vespera: 'h57', Completorium: 'h60' };
const IPR = { matin: 's203', soir: 's208', angelus: 's162', regina: 's218', table: 's193', examen: 's198', avconf: 's200', apconf: 's188', avcom: 'hcene', apcom: 'c97-2', rosaire: 'c101-0', misericorde: 's223', michel: 's239', croix: 's215', michel13: 's239', souvenez: 'c97-3', salve: 'h60', tedeum: 's238', commun: 's186' };
const IST = { I: 's213', XII: 's216', XIV: 's217' }, IMY = [[/joyeux/, 's166'], [/douloureux/, 's216'], [/glorieux/, 's218']];
/* ---------- Objectifs du carnet : [clé, nom, précision, but de départ, maximum] ---------- */
const BUTS = [['r', 'Oraison', 'Environ 15 minutes', 7, 7], ['o', 'Offices', 'Touche un jour pour les cocher', 0, 8], ['m', 'Messe', '', 1, 7], ['c', 'Confession', '', 1, 4], ['l', 'Lecture spirituelle', '', 0, 7], ['g', 'Chant', '', 0, 7]];
const but = k => reg.buts?.[k] ?? BUTS.find(b => b[0] === k)[3];
const butTexte = (k, v) => !v ? 'Pas d’objectif' : k === 'o' ? `${v} par jour` : k === 'c' ? `${v} fois par mois` : v === 7 ? 'Chaque jour' : `${v} fois par semaine`;
function objectifs(J) { // la semaine en cours, du lundi au dimanche
  const lun = plus(J, -((lire(J).getDay() + 6) % 7)), S = Array.from({ length: 7 }, (_, i) => plus(lun, i)), d = 'lmmjvsd';
  return BUTS.map(([k, nom, prec, , max]) => {
    const v = but(k), val = j => k === 'o' ? (note(j).o || []).length : note(j)[k] || 0;
    const fait = k === 'c' ? Object.keys(carnet).filter(j => j.slice(0, 7) === J.slice(0, 7) && carnet[j].c).length : S.filter(j => k === 'o' ? val(j) >= (v || 1) : val(j)).length;
    const vise = k === 'o' ? 7 : v, ok = v && fait >= vise;
    const etat = k === 'c' ? `${fait} ce mois-ci` : v ? `${fait} jour${fait > 1 ? 's' : ''}${ok ? '' : ` sur ${vise}`} cette semaine` : fait ? `${fait} jour${fait > 1 ? 's' : ''} cette semaine` : '';
    return `<section class="but"><h2>${nom}</h2><div class="hauteur"><button data-but="${k}" data-d="-1" aria-label="${nom} : baisser l’objectif"${v ? '' : ' disabled'}>−</button><b>${butTexte(k, v)}</b><button data-but="${k}" data-d="1" aria-label="${nom} : augmenter l’objectif"${v < max ? '' : ' disabled'}>+</button></div>` +
      (k === 'c' ? `<button class="bt" data-fait="c" data-j="${J}" aria-pressed="${!!val(J)}">Je me suis confessé aujourd’hui</button>` : `<div class="sept-jours">${S.map((j, i) => { const n = val(j), plein = k === 'o' ? n && n >= (v || 1) : n; return `<button ${k === 'o' ? `data-voir="${j}"` : `data-fait="${k}" data-j="${j}"`} class="${plein ? 'plein' : n ? 'part' : ''}${j === J ? ' ajd' : ''}"${k === 'o' ? '' : ` aria-pressed="${!!n}"`} aria-label="${nom}, ${long(j)}${k === 'o' ? `, ${n} sur ${v || 8}` : ''}"${j > J ? ' disabled' : ''}>${k === 'o' && n ? n : d[i]}</button>`; }).join('')}</div>`) +
      (etat || prec ? `<p class="doux">${[prec, ok ? `Objectif atteint : ${etat}` : etat].filter(Boolean).join('. ')}.</p>` : '') + '</section>';
  }).join('');
}
/* Chant grégorien : dans chant.js */
const CH = Chant({ $, $$, esc, fl, retour, navJour, charge, reg, regler, note, horsCal, lirejour: () => jour, cal: () => cal, affiche: g => affiche(g) });
Object.assign(ecrans, CH.ecrans);
const MYST = ['mystères glorieux', 'mystères joyeux', 'mystères douloureux', 'mystères glorieux', 'mystères joyeux', 'mystères douloureux', 'mystères glorieux'];
const CROIX = '<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M7 0V14M2 4.500H12" stroke="#A32A1C" stroke-width="2.600"/></svg>';
const FLAMME = '<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M7 0C7.500 3 11.500 5 11.500 9A4.500 4.500 0 0 1 2.500 9C2.500 6.800 4 6 4.600 4.200 5.600 4.800 6 5.400 6.200 6.200 7.200 4.600 7.400 2.400 7 0Z" fill="#C98A1B"/></svg>';
const CLE = '<svg viewBox="0 0 14 14" aria-hidden="true"><circle cx="4.200" cy="4.200" r="2.900" fill="none" stroke="#24190F" stroke-width="2"/><path d="M6.300 6.300L13 13M10 10L12.500 7.500" stroke="#24190F" stroke-width="2"/></svg>';
let mois = jour.slice(0, 7), choisi = jour;
const bouton = (k, t, v, c = '') => `<button class="bt ${c}" data-note="${k}" aria-pressed="${!!v}">${t}</button>`;
const pression = (k, v, t) => `<button data-reg="${k}" data-v="${v}" aria-pressed="${reg[k] === v}">${t}</button>`;

/* ---------- Lectures de la forme Paul VI (AELF) ---------- */
function propre(html) { // n'accepte que du texte simplement mis en forme
  const d = new DOMParser().parseFromString(html || '', 'text/html'), ok = { P: 'p', BR: 'br', STRONG: 'b', B: 'b', EM: 'em', I: 'em', SUP: 'sup' };
  const f = n => n.nodeType === 3 ? esc(n.data) : n.nodeType !== 1 ? '' : /^(SCRIPT|STYLE)$/.test(n.tagName) ? '' : n.tagName === 'BR' ? '<br>' : ok[n.tagName] ? `<${ok[n.tagName]}>${[...n.childNodes].map(f).join('')}</${ok[n.tagName]}>` : [...n.childNodes].map(f).join('');
  return [...d.body.childNodes].map(f).join('');
}
const LECT = { lecture_1: 'Première lecture', lecture_2: 'Deuxième lecture', lecture_3: 'Troisième lecture', lecture_4: 'Quatrième lecture', lecture_5: 'Cinquième lecture', lecture_6: 'Sixième lecture', lecture_7: 'Septième lecture', epitre: 'Épître', psaume: 'Psaume', cantique: 'Cantique', sequence: 'Séquence', evangile: 'Évangile', entree_messianique: 'Entrée messianique' };
const urlAelf = j => `https://api.aelf.org/v1/messes/${j}/romain`;
async function lecturesVI(j) {
  let c; try { c = await caches.open('aelf'); } catch { /* pas de cache ici */ }
  try { const r = await fetch(urlAelf(j)); if (!r.ok) throw Error(r.status); c?.put(urlAelf(j), r.clone()); return await r.json(); }
  catch (e) { const r = await c?.match(urlAelf(j)); if (r) return r.json(); throw e; }
}
async function aelf() {
  const z = $('#aelf'), j = jour; if (!z) return;
  try {
    const d = await lecturesVI(j); if (j !== jour || !z.isConnected) return;
    const i = d.informations || {};
    z.innerHTML = `<p class="sous">${esc([i.ligne1, i.ligne2, i.ligne3].filter(Boolean).join(', ') || i.jour_liturgique_nom)}</p><div class="txt">${(d.messes || []).map(m =>
      (d.messes.length > 1 ? `<h1 style="font-size:28px;margin-top:26px">${esc(m.nom)}</h1>` : '') + m.lectures.map(l =>
        `<h2>${esc(LECT[l.type] || 'Lecture')} <small>${esc(l.ref)}</small></h2>${l.verset_evangile ? `<div class="f">${propre(l.verset_evangile)}</div>` : ''}${l.intro_lue ? `<p><i>${esc(l.intro_lue)}</i></p>` : ''}${l.titre ? `<p><b style="font-size:1em">${propre(l.titre)}</b></p>` : ''}${l.refrain_psalmique ? `<div class="f"><b style="font-size:1em">R/ ${propre(l.refrain_psalmique).replace(/<\/?p>/g, ' ')}</b></div>` : ''}<div class="f">${propre(l.contenu)}</div>`).join('')).join('')}</div><p class="src">Textes liturgiques © AELF, Paris. <a href="https://www.aelf.org/${j}/romain/messe" rel="noopener">Voir sur aelf.org</a></p>`;
  } catch {
    if (z.isConnected && j === jour) z.innerHTML = `<p style="margin-top:20px">Les lectures n’ont pas pu être chargées. Il faut du réseau la première fois.</p><p><a class="bt" href="https://www.aelf.org/${j}/romain/messe" rel="noopener">Les lire sur aelf.org</a></p>`;
  }
}

/* ---------- Navigation ---------- */
let tour = 0;
async function affiche(garde) {
  const [v, ...r] = (location.hash.slice(1) || 'jour').split('-'), f = ecrans[v] ? v : 'jour', moi = ++tour, y = scrollY; CH.arrete();
  const o = { office: 'offices', priere: 'prieres', lectures: 'lecture', saint: 'jour', lecon: 'chant', repertoire: 'chant', exercice: 'chant' }[f] || f;
  $$('#onglets a').forEach(a => a.dataset.o === o ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  let h;
  try { h = await ecrans[f](r.join('-')); } catch (e) { console.error(e); h = '<h1>Textes indisponibles</h1><p class="sous">Ils n’ont pas pu être ouverts. Vérifie le réseau, puis réessaie.</p><p style="margin-top:16px"><button class="bt" data-encore>Réessayer</button></p>'; }
  if (moi !== tour) return;
  vue.innerHTML = h;
  scrollTo(0, garde ? y : 0);
  if (f === 'messe' && reg.forme === 'vi') aelf();
  if (f === 'jour') installer();
  CH.pose();
}
addEventListener('hashchange', () => { if (/^#s\d+$/.test(location.hash)) return; affiche(); });
const va = j => { jour = j; affiche(); };
document.addEventListener('click', e => {
  const b = e.target.closest('[data-saut],[data-jour],[data-auj],[data-note],[data-heure],[data-coche],[data-reg],[data-messe],[data-mois],[data-choix],[data-but],[data-fait],[data-voir],[data-taille],[data-sauve],[data-encore],[data-installe]'); if (!b) return;
  const d = b.dataset, carn = location.hash === '#carnet';
  if (d.saut) { e.preventDefault(); $('#' + d.saut)?.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); }
  else if (d.jour) va(plus(jour, +d.jour));
  else if ('auj' in d) va(auj());
  else if (d.note) { noter(carn ? choisi : jour, d.note); affiche(true); }
  else if (d.heure) { noter(jour, 'o', d.heure); affiche(true); }
  else if (d.coche) { e.preventDefault(); noter(choisi, 'o', d.coche); affiche(true); }
  else if (d.reg) { regler(d.reg, d.v); if (d.reg === 'saint') history.replaceState(null, '', '#saint-' + d.v); affiche(d.reg !== 'saint'); }
  else if (d.messe) { messes[jour] = +d.messe; affiche(true); }
  else if (d.mois) { const [a, m] = mois.split('-').map(Number); mois = iso(new Date(a, m - 1 + +d.mois, 1, 12)).slice(0, 7); affiche(true); }
  else if (d.choix) { choisi = d.choix; affiche(true); }
  else if (d.but) { const m = BUTS.find(x => x[0] === d.but); regler('buts', { ...reg.buts, [d.but]: Math.max(0, Math.min(m[4], but(d.but) + +d.d)) }); affiche(true); }
  else if (d.fait) { noter(d.j, d.fait); affiche(true); }
  else if (d.voir) { choisi = d.voir; mois = choisi.slice(0, 7); regler('carnet', 'mois'); affiche(true).then?.(() => $('.mois ~ h2')?.scrollIntoView()); }
  else if (d.taille) { regler('t', Math.min(1.6, Math.max(.8, Math.round((reg.t + +d.taille) * 10) / 10))); taille(); }
  else if ('sauve' in d) sauve();
  else if ('encore' in d) affiche();
  else if ('installe' in d) invite?.prompt();
});
document.addEventListener('change', async e => {
  if (e.target.id === 'date' && e.target.value) va(e.target.value);
  if (e.target.id === 'gestes') { regler('gestes', e.target.checked); affiche(true); }
  if (e.target.id === 'reprise' && e.target.files[0]) {
    try {
      const d = JSON.parse(await e.target.files[0].text()); if (d.type !== 'carnet-missel' || typeof d.jours !== 'object') throw 0;
      let n = 0;
      for (const [j, x] of Object.entries(d.jours)) { // fusionne sans rien effacer
        if (!/^\d{4}-\d\d-\d\d$/.test(j) || !x) continue;
        const a = note(j), o = new Set([...(a.o || []), ...(Array.isArray(x.o) ? x.o : [])]), y = {};
        if (o.size) y.o = HEURES.map(h => h[0]).filter(h => o.has(h));
        for (const k of ['m', 'c', 'l', 'g', 'r']) if (a[k] || x[k]) y[k] = 1;
        carnet[j] = y; n++;
      }
      if (d.buts && typeof d.buts === 'object') regler('buts', Object.fromEntries(BUTS.filter(b => Number.isInteger(d.buts[b[0]])).map(b => [b[0], Math.max(0, Math.min(b[4], d.buts[b[0]]))])));
      ecrit('missel.carnet', carnet); affiche(true); avis(`Copie reprise : ${n} jour${n > 1 ? 's' : ''}.`);
    } catch { avis('Ce fichier n’est pas une copie du carnet.'); }
  }
});
async function sauve() {
  const nom = `carnet-missel-${auj()}.json`, f = new File([JSON.stringify({ type: 'carnet-missel', v: 1, jours: carnet, buts: reg.buts }, null, 1)], nom, { type: 'application/json' });
  try { if (navigator.canShare?.({ files: [f] })) { await navigator.share({ files: [f], title: 'Carnet du missel' }); return; } } catch (e) { if (e.name === 'AbortError') return; }
  const a = document.createElement('a'); a.href = URL.createObjectURL(f); a.download = nom; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); avis('Copie enregistrée dans les téléchargements.');
}

/* ---------- Installation et hors connexion ---------- */
let invite;
addEventListener('beforeinstallprompt', e => { e.preventDefault(); invite = e; installer(); });
addEventListener('appinstalled', () => { invite = null; installer(); });
function installer() { const z = $('#installer'); if (z) z.innerHTML = invite ? '<p style="margin-top:24px"><button class="bt plein" data-installe>Installer sur l’écran d’accueil</button></p>' : ''; }
async function horsLigne() { // garde tous les mois sur le téléphone, une seule fois
  try {
    if (!('serviceWorker' in navigator) || !(location.protocol === 'https:' || location.hostname === 'localhost')) return;
    await navigator.serviceWorker.register('sw.js'); await navigator.serviceWorker.ready;
    const n = (await caches.keys()).filter(k => k.startsWith('missel-')).at(-1); if (!n) return;
    const c = await caches.open(n), ms = [...new Set(Object.keys(cal).map(k => k.slice(0, 7)))].filter(m => m >= auj().slice(0, 7));
    let neuf = 0;
    for (const m of ms) if (!await c.match(`data/${m}.json`)) { await c.add(`data/${m}.json`); neuf++; }
    const I = await images(), im = Object.keys(I?.i || {}).map(i => `images/${i}.webp`), la = new Set((await c.keys()).map(r => r.url.split('/images/')[1])), reste = im.filter(u => !la.has(u.slice(7)));
    for (let i = 0; i < reste.length; i += 8) await Promise.all(reste.slice(i, i + 8).map(u => c.add(u))); // les images ensuite, par petits groupes
    if (reste.length > 50) neuf = 3;
    if (neuf > 2) avis('Le missel est prêt, même sans réseau.');
  } catch { /* on réessaiera à la prochaine ouverture */ }
}
let dernier = auj();
document.addEventListener('visibilitychange', () => { if (!document.hidden && dernier !== auj()) { if (jour === dernier) jour = auj(); dernier = auj(); affiche(); } });

taille();
charge('calendrier').then(c => { cal = c; affiche(); setTimeout(() => { horsLigne(); // avance : une semaine de lectures Paul VI pour les jours sans réseau
  if (reg.forme === 'vi' && navigator.onLine) (async () => { for (let i = 0; i < 8; i++) await lecturesVI(plus(auj(), i)).catch(() => {}); })();
}, 4000); }).catch(() => { vue.innerHTML = '<h1>Missel et bréviaire</h1><p class="sous">Les textes n’ont pas pu être chargés. Vérifie le réseau, puis rouvre l’appli.</p>'; });
navigator.storage?.persist?.().catch(() => {});
}

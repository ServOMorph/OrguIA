import html
import json
import sqlite3
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlencode, urlsplit

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orguia.base import CHEMIN_BASE, RACINE, connecter
from orguia.discussion import ECRANS, FICHIER_NOTES, TEXTE_MAX, Discussion, valider
from orguia import retours, roadmap, seances
from orguia.agenda import CHEMIN_AGENDA, lire_agenda, par_jour
from orguia.atlas import DOSSIER_ATLAS, lire_atlas

HOTE = "127.0.0.1"
PORT = 4019

CSP = "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"

CSS = """
*{box-sizing:border-box}
body{margin:0;font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#14181c;color:#e6e6e3}
header{background:#1b2730;color:#fff;padding:.8rem 1rem}
header a{color:#fff;text-decoration:none;font-weight:600}
main{padding:.8rem;max-width:760px;margin:0 auto}
form.filtres{display:grid;grid-template-columns:1fr 1fr;gap:.5rem;margin-bottom:.8rem}
form.filtres input,form.filtres select,form.filtres button{width:100%;font:inherit;padding:.5rem;border:1px solid #3a4148;border-radius:6px;background:#1e252b;color:#e6e6e3;min-height:44px}
form.filtres .large{grid-column:1/-1}
form.filtres button{background:#3c5266;color:#fff;border:0}
.compte{color:#9aa3ab;font-size:.9rem;margin:.2rem 0 .6rem}
ul.liste{list-style:none;margin:0;padding:0}
ul.liste li{margin-bottom:.5rem}
ul.liste a{display:block;background:#1e252b;border:1px solid #30373d;border-radius:8px;padding:.7rem .8rem;color:inherit;text-decoration:none}
.nom{font-weight:600;font-size:1.05rem}
.meta{color:#9aa3ab;font-size:.85rem;margin-top:.2rem}
.badge{display:inline-block;background:#2b333a;color:#e6e6e3;border-radius:4px;padding:0 .35rem;margin-right:.3rem;font-size:.8rem}
.badge.alerte{background:#5a3a26;color:#f6d9c8}
ul.liste li{display:flex;align-items:stretch;gap:.4rem}
ul.liste li a{flex:1}
button.favori{min-width:44px;min-height:44px;font:inherit;font-size:.8rem;border:1px solid #3a4148;border-radius:8px;background:#1e252b;color:#e6e6e3}
button.favori.actif{background:#5a4a1f;border-color:#8a7030;color:#f0d98c}
section{background:#1e252b;border:1px solid #30373d;border-radius:8px;padding:.7rem .8rem;margin-bottom:.7rem}
h1{font-size:1.3rem;margin:.2rem 0 .6rem}
h2{font-size:1.05rem;margin:0 0 .4rem}
dl{display:grid;grid-template-columns:auto 1fr;gap:.25rem .8rem;margin:0}
dt{color:#9aa3ab}
dd{margin:0;word-break:break-word}
.vide{color:#7d858c;font-style:italic}
pre{white-space:pre-wrap;word-break:break-word;margin:0;font:inherit}
ul.debrief{margin:.2rem 0 .4rem;padding-left:1.1rem}
ul.debrief li{margin-bottom:.35rem}
section p{margin:.2rem 0 .5rem}
section.diapo{font-size:1.08rem;padding:1rem}
section.diapo h1{font-size:1.45rem}
progress{width:100%;height:.5rem;margin-bottom:.6rem}
details{background:#232b32;border:1px solid #3a4148;border-radius:8px;margin:.5rem 0;padding:0 .7rem}
details summary{cursor:pointer;padding:.75rem 0;min-height:44px;color:#b9d3ea;font-weight:600}
details[open]{padding-bottom:.5rem}
nav.pas{display:flex;gap:.6rem;margin-bottom:1rem}
nav.pas .pas{flex:1;text-align:center;min-height:48px;line-height:48px;border-radius:8px;background:#2b333a;color:#e6e6e3;text-decoration:none}
nav.pas .suivant{background:#3c5266;color:#fff;font-weight:600}
nav.pas .inactif{color:#7d858c}
header{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem .6rem}
header::after{content:"";flex-basis:100%;height:0;order:1}
header .ecran{font-size:.8rem;background:#3c5266;border-radius:4px;padding:0 .35rem}
header .claude{margin-left:auto;min-height:40px;display:inline-flex;align-items:center;background:#e6e6e3;color:#1b2730;border-radius:8px;padding:0 1rem}
.contexte{color:#9aa3ab;font-size:.85rem;margin:0 0 .6rem}
ul.messages{list-style:none;margin:0 0 .8rem;padding:0}
ul.messages li{background:#1e252b;border:1px solid #30373d;border-radius:8px;padding:.5rem .7rem;margin-bottom:.4rem}
ul.messages li.utilisateur{background:#233140;margin-left:1.5rem}
ul.messages li.outil{background:transparent;border-style:dashed;color:#9aa3ab;font-size:.85rem}
ul.messages li.erreur{background:#5a3a26;color:#f6d9c8}
.qui{color:#9aa3ab;font-size:.75rem;margin-bottom:.2rem}
form.discussion textarea{width:100%;min-height:6rem;font:inherit;padding:.5rem;border:1px solid #3a4148;border-radius:6px;background:#1e252b;color:#e6e6e3}
form.discussion button{width:100%;min-height:44px;font:inherit;margin-top:.4rem;background:#3c5266;color:#fff;border:0;border-radius:6px}
form.discussion button:disabled{opacity:.5}
.etat{color:#9aa3ab;font-size:.9rem;min-height:1.3rem}
.retour-bouton{position:fixed;right:.8rem;bottom:.8rem;z-index:20;min-height:48px;padding:0 1.1rem;border:0;border-radius:24px;background:#e6e6e3;color:#1b2730;font:inherit;font-weight:600;box-shadow:0 2px 8px rgba(0,0,0,.5)}
.retour-bouton.urgent{background:#c0452b;color:#fff}
.retour-feuille{position:fixed;left:0;right:0;bottom:0;z-index:30;background:#1b2730;border-top:1px solid #3a4148;padding:.8rem;box-shadow:0 -4px 16px rgba(0,0,0,.6)}
.retour-feuille[hidden]{display:none}
.retour-feuille textarea{width:100%;min-height:7rem;font:inherit;padding:.5rem;border:1px solid #3a4148;border-radius:6px;background:#1e252b;color:#e6e6e3}
.retour-urgent{display:flex;align-items:center;gap:.5rem;min-height:44px;margin:.3rem 0;font-weight:600}
.retour-urgent input{width:1.4rem;height:1.4rem}
.retour-actions{display:flex;gap:.6rem}
.retour-actions button{flex:1;min-height:48px;font:inherit;border:0;border-radius:8px;background:#2b333a;color:#e6e6e3}
.retour-actions button[type=submit]{background:#3c5266;color:#fff;font-weight:600}
header .nav{order:2;flex:1 1 0;text-align:center;min-height:44px;display:flex;align-items:center;justify-content:center;background:#2b333a;border-radius:8px;font-weight:600;font-size:.95rem}
.poignee{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:44px;border:1px solid #3a4148;border-radius:8px;background:#2b333a;color:#e6e6e3;font-size:1.3rem;line-height:1;touch-action:none;user-select:none;-webkit-user-select:none;cursor:grab}
.poignee .rang{font-size:.75rem;color:#f0d98c}
ul.liste li.glisse{opacity:.85;outline:2px solid #8a7030;border-radius:8px;position:relative;z-index:2}
body.glissement{user-select:none;-webkit-user-select:none}
.etat-ordre{color:#9aa3ab;font-size:.85rem;min-height:1.1rem}
.creneau{display:flex;justify-content:space-between;align-items:center;gap:.5rem}
ul.roadmap{list-style:none;margin:0;padding:0}
ul.roadmap li{border-top:1px solid #30373d;padding:.5rem 0}
ul.roadmap li:first-child{border-top:0}
.badge.nouveau{background:#3c5266}
.badge.bloquant{background:#5a3a26;color:#f6d9c8}
form.actions{display:flex;flex-wrap:wrap;gap:.3rem;margin-top:.3rem}
form.actions button,form.valider button{min-height:40px;font:inherit;font-size:.85rem;padding:0 .6rem;border:1px solid #3a4148;border-radius:6px;background:#1e252b;color:#e6e6e3}
form.valider button{background:#3c5266;color:#fff;border:0}
form.actions input{min-height:40px;font:inherit;font-size:.85rem;padding:0 .4rem;border:1px solid #3a4148;border-radius:6px;background:#1e252b;color:#e6e6e3}
form.ajout{display:grid;grid-template-columns:1fr 1fr;gap:.5rem}
form.ajout input,form.ajout button{width:100%;font:inherit;padding:.5rem;border:1px solid #3a4148;border-radius:6px;background:#1e252b;color:#e6e6e3;min-height:44px}
form.ajout .large{grid-column:1/-1}
form.ajout label{display:flex;align-items:center;gap:.4rem}
form.ajout label input{width:auto;min-height:0}
form.ajout button{background:#3c5266;color:#fff;border:0}
details summary{color:#9aa3ab;font-size:.85rem;cursor:pointer}
"""

JS = """(function(){
var listeP=document.getElementById('liste-projets');
if(listeP){var tenu=null,defile=0;
function favoris(){return Array.prototype.slice.call(listeP.querySelectorAll('li.fav'));}
function renumeroter(){favoris().forEach(function(li,i){var r=li.querySelector('.rang');if(r)r.textContent=i+1;});}
function boucle(){if(!tenu)return;if(defile)window.scrollBy(0,defile);requestAnimationFrame(boucle);}
listeP.addEventListener('pointerdown',function(ev){var p=ev.target.closest('.poignee');if(!p)return;
ev.preventDefault();tenu={li:p.closest('li'),avant:favoris().map(function(l){return l.dataset.slug;}).join('|')};
tenu.li.classList.add('glisse');document.body.classList.add('glissement');p.setPointerCapture(ev.pointerId);requestAnimationFrame(boucle);});
listeP.addEventListener('pointermove',function(ev){if(!tenu)return;ev.preventDefault();var y=ev.clientY;
defile=y<70?-8:(y>window.innerHeight-70?8:0);
var autres=favoris().filter(function(l){return l!==tenu.li;}),cible=null;
for(var i=0;i<autres.length;i++){var r=autres[i].getBoundingClientRect();if(y<r.top+r.height/2){cible=autres[i];break;}}
if(cible){if(cible!==tenu.li.nextElementSibling)listeP.insertBefore(tenu.li,cible);}
else if(autres.length){var der=autres[autres.length-1];if(der.nextElementSibling!==tenu.li)listeP.insertBefore(tenu.li,der.nextElementSibling);}
renumeroter();});
function lacher(){if(!tenu)return;var t=tenu;tenu=null;defile=0;t.li.classList.remove('glisse');document.body.classList.remove('glissement');
var slugs=favoris().map(function(l){return l.dataset.slug;});if(slugs.join('|')===t.avant)return;
var etat=document.getElementById('etat-ordre');if(etat)etat.textContent='Enregistrement…';
fetch('api/favoris/ordre',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({slugs:slugs})})
.then(function(r){return r.json().then(function(d){if(!r.ok)throw new Error(d.erreur||('erreur '+r.status));if(etat)etat.textContent='Ordre enregistré.';});})
.catch(function(err){if(etat)etat.textContent='Échec : '+err.message+'. Rechargement…';setTimeout(function(){location.reload();},1500);});}
listeP.addEventListener('pointerup',lacher);listeP.addEventListener('pointercancel',lacher);}
document.addEventListener('click',function(ev){
var b=ev.target.closest('.favori');if(!b)return;
ev.preventDefault();b.disabled=true;
fetch('api/favori',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({slug:b.dataset.slug})})
.then(function(r){return r.json().then(function(d){if(!r.ok)throw new Error(d.erreur||('erreur '+r.status));
b.textContent=d.favori?'favori':'ajouter aux favoris';b.classList.toggle('actif',d.favori);if(listeP)location.reload();});})
.catch(function(err){console.error(err);})
.then(function(){b.disabled=false;});});
var rb=document.getElementById('retour-bouton');
if(rb){var rf=document.getElementById('retour-feuille'),rt=document.getElementById('retour-texte'),ru=document.getElementById('retour-urgent'),re=document.getElementById('retour-etat'),renv=document.getElementById('retour-envoyer');
function ouvrirR(){rf.hidden=false;rb.hidden=true;rt.focus();}
function fermerR(){rf.hidden=true;rb.hidden=false;}
rb.addEventListener('click',ouvrirR);
document.getElementById('retour-annuler').addEventListener('click',fermerR);
ru.addEventListener('change',function(){renv.textContent=ru.checked?'Envoyer en urgent':'Envoyer';});
document.getElementById('retour-form').addEventListener('submit',function(ev){ev.preventDefault();var t=rt.value.trim();if(!t)return;
var parts=location.pathname.split('/'),k=parts.indexOf('projet'),projet=k>=0&&parts[k+1]?decodeURIComponent(parts[k+1]):'',chemin=k>=0?'/'+parts.slice(k).join('/'):'/'+parts.slice(-1)[0];
renv.disabled=true;re.textContent='Envoi…';
fetch('api/retour',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texte:t,urgent:ru.checked,ecran:document.body.dataset.ecran,url:chemin+location.search,projet:projet})})
.then(function(r){return r.json().then(function(d){if(!r.ok)throw new Error(d.erreur||('erreur '+r.status));rt.value='';ru.checked=false;renv.textContent='Envoyer';re.textContent='';
rb.classList.add('urgent');rb.textContent=d.urgent?'Urgent envoyé':'Envoyé';fermerR();setTimeout(function(){rb.classList.remove('urgent');rb.textContent='Commenter';},2500);});})
.catch(function(err){re.textContent='Échec : '+err.message;})
.then(function(){renv.disabled=false;});});}
var f=document.getElementById('form-discussion');if(!f)return;
var liste=document.getElementById('messages'),etat=document.getElementById('etat'),zone=f.querySelector('textarea'),bouton=f.querySelector('button');
var noms={utilisateur:'Toi',claude:'Claude',outil:'Outil',erreur:'Erreur'};
var vus=-1,minuterie=null,envoi=false;
function rendre(d){
if(d.messages.length!==vus){liste.textContent='';
d.messages.forEach(function(m){var li=document.createElement('li');li.className=m.role;
var q=document.createElement('div');q.className='qui';q.textContent=(noms[m.role]||m.role)+(m.ecran?' · '+m.ecran:'')+(m.projet?' · '+m.projet:'')+' · '+m.date;
var c=document.createElement('pre');c.textContent=m.texte;li.appendChild(q);li.appendChild(c);liste.appendChild(li);});
vus=d.messages.length;window.scrollTo(0,document.body.scrollHeight);}
etat.textContent=d.en_cours?'Claude travaille…':'';bouton.disabled=d.en_cours||envoi;}
function planifier(ms){clearTimeout(minuterie);minuterie=setTimeout(charger,ms);}
function charger(){fetch('api/conversation',{cache:'no-store'}).then(function(r){return r.json();})
.then(function(d){rendre(d);planifier(d.en_cours?1500:15000);})
.catch(function(){etat.textContent='Connexion perdue, nouvel essai…';planifier(5000);});}
f.addEventListener('submit',function(ev){ev.preventDefault();var texte=zone.value.trim();if(!texte)return;
envoi=true;bouton.disabled=true;
fetch('api/message',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({texte:texte,ecran:f.dataset.ecran,url:f.dataset.url,projet:f.dataset.projet})})
.then(function(r){return r.json().then(function(d){if(!r.ok)throw new Error(d.erreur||('erreur '+r.status));zone.value='';});})
.catch(function(err){etat.textContent=err.message;})
.then(function(){envoi=false;charger();});});
charger();
})();
"""

CORPS_MAX = 64 * 1024

STATUTS_FILTRES = ("categorie", "statut", "potentiel_commercial")


def ouvrir_lecture(chemin):
    cnx = sqlite3.connect(f"{Path(chemin).resolve().as_uri()}?mode=ro", uri=True)
    cnx.row_factory = sqlite3.Row
    return cnx


ORDRE_LISTE = ("favori DESC, CASE WHEN favori = 1 THEN COALESCE(priorite, 1000000000) END, "
               "dernier_signe_de_vie IS NULL, dernier_signe_de_vie DESC, nom")


def ordonner_favoris(chemin_base, slugs):
    if (not isinstance(slugs, list) or not slugs or len(slugs) > 500
            or not all(isinstance(s, str) for s in slugs) or len(set(slugs)) != len(slugs)):
        raise ValueError("liste de favoris invalide")
    cnx = connecter(chemin_base)
    try:
        with cnx:
            actuels = [r[0] for r in cnx.execute(f"SELECT slug FROM projet_vue WHERE favori = 1 ORDER BY {ORDRE_LISTE}")]
            if not set(slugs) <= set(actuels):
                raise ValueError("projet absent des favoris")
            nouveaux = iter(slugs)
            ordre = [next(nouveaux) if s in slugs else s for s in actuels]
            cnx.executemany("UPDATE projet SET priorite = ?, modifie_le = datetime('now', 'localtime') WHERE slug = ?",
                            [(i, s) for i, s in enumerate(ordre, 1)])
        return ordre
    finally:
        cnx.close()


def basculer_favori(chemin_base, slug):
    cnx = connecter(chemin_base)
    try:
        with cnx:
            cnx.execute("UPDATE projet SET favori = 1 - favori, modifie_le = datetime('now', 'localtime'), "
                        "priorite = CASE WHEN favori = 0 THEN (SELECT COALESCE(MAX(priorite), 0) + 1 FROM projet "
                        "WHERE favori = 1) ELSE NULL END WHERE slug = ?", (slug,))
        r = cnx.execute("SELECT favori FROM projet WHERE slug = ?", (slug,)).fetchone()
        return bool(r[0]) if r else None
    finally:
        cnx.close()


def e(valeur):
    return html.escape("" if valeur is None else str(valeur))


def lien_discussion(ecran, url, projet=""):
    params = {"ecran": ecran, "url": url}
    if projet:
        params["projet"] = projet
    return "discussion?" + urlencode(params)


FEUILLE_RETOUR = """<button type="button" id="retour-bouton" class="retour-bouton">Commenter</button>
<div id="retour-feuille" class="retour-feuille" hidden>
<form id="retour-form"><textarea id="retour-texte" maxlength="2000" placeholder="Commentaire sur cet écran…"></textarea>
<label class="retour-urgent"><input type="checkbox" id="retour-urgent"> Urgent</label>
<div class="retour-actions"><button type="button" id="retour-annuler">Annuler</button><button type="submit" id="retour-envoyer">Envoyer</button></div>
<div class="etat" id="retour-etat"></div></form></div>"""


def page(base, titre, corps, ecran="E01", lien=None):
    bouton = f'<a class="claude" href="{e(lien)}">Claude</a>' if lien else ""
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="{e(base)}">
<title>{e(titre)}</title>
<link rel="stylesheet" href="style.css">
</head>
<body data-ecran="{e(ecran)}">
<header><a href="./">OrguIA</a><span class="ecran">{e(ecran)}</span>{bouton}<a class="nav" href="seances">Séances</a><a class="nav" href="roadmap">Roadmap</a><a class="nav" href="debrief">Débrief</a><a class="nav" href="travail">Travail du jour</a></header>
<main>
{corps}
</main>
{FEUILLE_RETOUR}
<script src="discussion.js"></script>
</body>
</html>"""


def options(cnx, colonne, choisi):
    valeurs = [r[0] for r in cnx.execute(
        f"SELECT DISTINCT {colonne} FROM projet_vue WHERE {colonne} IS NOT NULL ORDER BY {colonne}")]
    lignes = ['<option value="">tous</option>']
    for v in valeurs:
        sel = " selected" if v == choisi else ""
        lignes.append(f'<option value="{e(v)}"{sel}>{e(v)}</option>')
    return "".join(lignes)


def vue_liste(cnx, base, filtres, lien=None):
    conditions, params = [], []
    for col in STATUTS_FILTRES:
        if filtres.get(col):
            conditions.append(f"{col} = ?")
            params.append(filtres[col])
    if filtres.get("q"):
        conditions.append("(nom LIKE ? OR description LIKE ?)")
        params += [f"%{filtres['q']}%"] * 2
    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    projets = cnx.execute(
        f"SELECT * FROM projet_vue {where} ORDER BY {ORDRE_LISTE}", params).fetchall()
    total = cnx.execute("SELECT COUNT(*) FROM projet").fetchone()[0]

    formulaire = f"""<form class="filtres" method="get" action="./">
<input class="large" type="search" name="q" placeholder="Rechercher" value="{e(filtres.get('q'))}">
<select name="categorie" aria-label="Catégorie">{options(cnx, 'categorie', filtres.get('categorie'))}</select>
<select name="statut" aria-label="Statut">{options(cnx, 'statut', filtres.get('statut'))}</select>
<select name="potentiel_commercial" aria-label="Potentiel commercial">{options(cnx, 'potentiel_commercial', filtres.get('potentiel_commercial'))}</select>
<button type="submit">Filtrer</button>
</form>"""

    items = []
    rang_favori = 0
    for p in projets:
        badges = [f'<span class="badge">{e(p["categorie"])}</span>',
                  f'<span class="badge">{e(p["statut"])}</span>']
        if not p["present_scan"]:
            badges.append('<span class="badge alerte">absent du scan</span>')
        details = [f"potentiel : {e(p['potentiel_commercial'])}"]
        if p["actions_ouvertes"]:
            details.append(f"{p['actions_ouvertes']} actions ouvertes")
        if p["dernier_signe_de_vie"]:
            details.append(f"vu le {e(p['dernier_signe_de_vie'])}")
        poignee = ""
        if p["favori"]:
            rang_favori += 1
            poignee = (f'<span class="poignee" role="button" aria-label="Glisser pour classer {e(p["nom"])}">'
                       f'<span class="rang">{rang_favori}</span>≡</span>')
        items.append(f"""<li{' class="fav" data-slug="' + e(p['slug']) + '"' if p['favori'] else ''}>{poignee}
<button class="favori{' actif' if p['favori'] else ''}" type="button" data-slug="{e(p['slug'])}">{'favori' if p['favori'] else 'ajouter aux favoris'}</button>
<a href="projet/{quote(p['slug'], safe='')}">
<div class="nom">{e(p['nom'])}</div>
<div class="meta">{''.join(badges)}</div>
<div class="meta">{' · '.join(details)}</div>
</a></li>""")

    corps = (formulaire
             + f'<p class="compte">{len(projets)} projet(s) sur {total}</p>'
             + ('<p class="compte">Favoris : glisse la poignée ≡ pour classer, du plus urgent au moins urgent.</p>'
                '<p class="etat-ordre" id="etat-ordre"></p>' if rang_favori > 1 else "")
             + (f'<ul class="liste" id="liste-projets">{"".join(items)}</ul>' if items else '<p class="vide">Aucun projet.</p>'))
    return page(base, "OrguIA — projets", corps, "E01", lien)


def ligne_dl(libelle, valeur):
    contenu = e(valeur) if valeur not in (None, "") else '<span class="vide">—</span>'
    return f"<dt>{e(libelle)}</dt><dd>{contenu}</dd>"


def vue_projet(cnx, base, slug, lien=None):
    p = cnx.execute("SELECT * FROM projet_vue WHERE slug = ?", (slug,)).fetchone()
    if p is None:
        return None
    try:
        roadmaps = ", ".join(json.loads(p["roadmaps"] or "[]"))
    except (ValueError, TypeError):
        roadmaps = p["roadmaps"]
    phases = cnx.execute("SELECT * FROM phase WHERE projet_id = ? ORDER BY ordre, id", (p["id"],)).fetchall()
    taches = cnx.execute(
        "SELECT t.*, ph.titre AS phase_titre FROM tache t LEFT JOIN phase ph ON ph.id = t.phase_id "
        "WHERE t.projet_id = ? ORDER BY t.echeance IS NULL, t.echeance, t.priorite IS NULL, t.priorite, t.id",
        (p["id"],)).fetchall()

    infos = "".join([
        ligne_dl("Catégorie", p["categorie"]),
        ligne_dl("Statut", p["statut"]),
        ligne_dl("Potentiel", p["potentiel_commercial"]),
        ligne_dl("Priorité", p["priorite"]),
        ligne_dl("Phase en cours", p["phase_en_cours"]),
        ligne_dl("Actions ouvertes", p["actions_ouvertes"]),
        ligne_dl("Roadmaps", roadmaps),
        ligne_dl("Dernier signe de vie", p["dernier_signe_de_vie"]),
        ligne_dl("Dossier", p["chemin"]),
        ligne_dl("Présent au scan", "oui" if p["present_scan"] else "non"),
    ])

    if phases:
        liste_phases = "<ul>" + "".join(
            f"<li>{e(ph['titre'])} <span class=\"badge\">{e(ph['statut'])}</span>"
            + (f" échéance {e(ph['echeance'])}" if ph["echeance"] else "") + "</li>" for ph in phases) + "</ul>"
    else:
        liste_phases = '<p class="vide">Aucune phase saisie.</p>'

    if taches:
        liste_taches = "<ul>" + "".join(
            f"<li>{e(t['titre'])} <span class=\"badge\">{e(t['statut'])}</span>"
            + (f" échéance {e(t['echeance'])}" if t["echeance"] else "")
            + (f" · {e(t['phase_titre'])}" if t["phase_titre"] else "") + "</li>" for t in taches) + "</ul>"
    else:
        liste_taches = '<p class="vide">Aucune tâche saisie.</p>'

    blocs = [f"<h1>{e(p['nom'])}</h1>"
             f"<button class=\"favori{' actif' if p['favori'] else ''}\" type=\"button\" data-slug=\"{e(p['slug'])}\">"
             f"{'favori' if p['favori'] else 'ajouter aux favoris'}</button>"]
    if p["description"]:
        blocs.append(f"<section><p>{e(p['description'])}</p></section>")
    blocs.append(f"<section><dl>{infos}</dl></section>")
    blocs.append(f"<section><h2>Phases</h2>{liste_phases}</section>")
    blocs.append(f"<section><h2>Tâches</h2>{liste_taches}</section>")
    if p["notes"]:
        blocs.append(f"<section><h2>Notes</h2><pre>{e(p['notes'])}</pre></section>")
    if p["notes_scan"]:
        blocs.append(f"<section><h2>Notes du scan</h2><pre>{e(p['notes_scan'])}</pre></section>")
    return page(base, f"OrguIA — {p['nom']}", "".join(blocs), "E02", lien)


def vue_discussion(base, contexte):
    origine = [f"écran d'origine {e(contexte['ecran'])} ({e(ECRANS.get(contexte['ecran'], 'inconnu'))})"]
    if contexte["projet"]:
        origine.append(f"projet {e(contexte['projet'])}")
    retour = e(contexte["url"].lstrip("/") or "./")
    corps = f"""<h1>Discussion avec Claude</h1>
<p class="contexte">{' · '.join(origine)} · <a href="{retour}">retour</a></p>
<ul class="messages" id="messages"></ul>
<p class="etat" id="etat"></p>
<form class="discussion" id="form-discussion" data-ecran="{e(contexte['ecran'])}" data-url="{e(contexte['url'])}" data-projet="{e(contexte['projet'])}">
<textarea name="texte" maxlength="{TEXTE_MAX}" placeholder="Ton message" aria-label="Message" required></textarea>
<button type="submit">Envoyer</button>
</form>"""
    return page(base, "OrguIA — discussion", corps, "E03")


LIBELLES_CRENEAUX = {"maintenant": "Maintenant", "aujourd'hui": "Aujourd'hui",
                     "semaine": "Cette semaine", "plus tard": "Plus tard"}


def vue_element(r, premier, dernier):
    badges = []
    if r["statut"] == "en cours":
        badges.append('<span class="badge">en cours</span>')
    if r["bloquant"]:
        badges.append('<span class="badge bloquant">bloquant</span>')
    if not r["ordre_valide"]:
        badges.append('<span class="badge nouveau">à valider</span>')
    if r["projet_slug"]:
        badges.append(f'<a class="badge" href="projet/{quote(r["projet_slug"], safe="")}">{e(r["projet_nom"])}</a>')
    elif r["projet_texte"]:
        badges.append(f'<span class="badge">{e(r["projet_texte"])}</span>')
    meta = []
    if r["echeance"]:
        meta.append(f"échéance {e(r['echeance'])}")
    elif r["echeance_texte"]:
        meta.append(f"échéance « {e(r['echeance_texte'])} » à préciser")
    meta.append(f"{'note' if r['source'] == 'note' else 'ajout'} du {e(r['note_le'])}")
    detail = f"<details><summary>détail</summary><pre>{e(r['detail'])}</pre></details>" if r["detail"] else ""
    boutons = []
    if not premier:
        boutons.append('<button name="action" value="haut">monter</button>')
    if not dernier:
        boutons.append('<button name="action" value="bas">descendre</button>')
    if r["statut"] != "en cours":
        boutons.append('<button name="action" value="en cours">commencer</button>')
    boutons.append('<button name="action" value="fait">fait</button>')
    boutons.append('<button name="action" value="abandonné">abandonner</button>')
    jour, heure = (r["echeance"] or "")[:10], (r["echeance"] or "")[11:16]
    echeance = f"""<details><summary>changer l'échéance</summary>
<form class="actions" method="post" action="roadmap/echeance"><input type="hidden" name="id" value="{r['id']}">
<input type="date" name="date" value="{e(jour)}" aria-label="Date"><input type="time" name="heure" value="{e(heure)}" aria-label="Heure">
<button>enregistrer</button></form></details>"""
    return f"""<li><div class="nom">{e(r['titre'])}</div>
<div class="meta">{''.join(badges)}</div>
<div class="meta">{' · '.join(meta)}</div>{detail}
<form class="actions" method="post" action="roadmap/action"><input type="hidden" name="id" value="{r['id']}">{''.join(boutons)}</form>{echeance}</li>"""


def vue_atlas(donnees):
    if donnees is None:
        return '<section><h2>Atlas</h2><p class="vide">Données d\'Atlas illisibles ou absentes.</p></section>'
    entrees = "".join(
        f"<li>{e(x['titre'])}<div class=\"meta\"><span class=\"badge\">{e(x['statut'])}</span>"
        f"{e(x['session'])}{' · échéance ' + e(x['echeance']) if x['echeance'] else ''} · {e(x['id'])}</div></li>"
        for x in donnees["entrees"])
    sessions = "".join(
        f"<li>{e(s['nom'])}<div class=\"meta\"><span class=\"badge\">{e(s['statut'])}</span>"
        f"{e(s['projet'])}{' · activité ' + e(s['activite']) if s['activite'] else ''}</div></li>"
        for s in donnees["sessions"])
    return f"""<section><h2>Atlas (lecture seule)</h2>
<p class="contexte">Copie non intégrée aux créneaux. Planning relevé le {e(donnees['planning_releve'] or 'inconnu')}, sessions le {e(donnees['sessions_releve'] or 'inconnu')}.</p>
<details><summary>{len(donnees['entrees'])} entrée(s) ouverte(s) du planning d'Atlas</summary><ul class="roadmap">{entrees}</ul></details>
<details><summary>{len(donnees['sessions'])} session(s)</summary><ul class="roadmap">{sessions}</ul></details>
</section>"""


def vue_agenda(donnees):
    if donnees is None:
        return ('<section><h2>Agenda professionnel</h2>'
                '<p class="vide">Export de l\'agenda illisible ou absent.</p></section>')
    jours = "".join(
        f"<li><div class=\"nom\">{e(jour)}</div>" + "".join(
            f"<div class=\"meta\">{e(x['debut'][11:])}–{e(x['fin'][11:] if x['fin'][:10] == jour else x['fin'])} · "
            f"{e(x['titre'])}{' · ' + e(x['lieu']) if x['lieu'] else ''}</div>" for x in liste) + "</li>"
        for jour, liste in par_jour(donnees["evenements"]).items())
    contenu = f'<ul class="roadmap">{jours}</ul>' if jours else '<p class="vide">Rien à venir.</p>'
    return f"""<section><h2>Agenda professionnel (lecture seule)</h2>
<p class="contexte">Copie non intégrée aux créneaux. Export du {e(donnees['du'] or 'inconnu')} au {e(donnees['au'] or 'inconnu')}, relevé le {e(donnees['releve'])}.</p>
{contenu}</section>"""


def vue_roadmap(cnx, base, lien=None, maintenant=None, atlas=None, agenda=None):
    groupes = roadmap.elements_actifs(cnx, maintenant)
    blocs = ["<h1>Roadmap dynamique</h1>",
             '<p class="contexte">Rangement par échéance, puis ce qui bloque. Tu valides l\'ordre.</p>']
    for nom in roadmap.CRENEAUX:
        liste = groupes[nom]
        valider = ""
        if any(not r["ordre_valide"] for r in liste):
            valider = (f'<form class="valider" method="post" action="roadmap/valider">'
                       f'<input type="hidden" name="creneau" value="{e(nom)}"><button>Valider l\'ordre</button></form>')
        if liste:
            items = "".join(vue_element(r, i == 0, i == len(liste) - 1) for i, r in enumerate(liste))
            contenu = f'<ul class="roadmap">{items}</ul>'
        else:
            contenu = '<p class="vide">Rien.</p>'
        blocs.append(f'<section><div class="creneau"><h2>{LIBELLES_CRENEAUX[nom]} ({len(liste)})</h2>{valider}</div>'
                     f'{contenu}</section>')
    projets = "".join(f'<option value="{e(r[0])}">' for r in cnx.execute("SELECT slug FROM projet ORDER BY slug"))
    blocs.append(f"""<section><h2>Ajouter</h2>
<form class="ajout" method="post" action="roadmap/ajouter">
<input class="large" name="titre" placeholder="Quoi" maxlength="300" required aria-label="Titre">
<input type="date" name="date" aria-label="Échéance">
<input type="time" name="heure" aria-label="Heure">
<input class="large" name="projet" list="projets" placeholder="Projet (facultatif)" aria-label="Projet">
<datalist id="projets">{projets}</datalist>
<label class="large"><input type="checkbox" name="bloquant" value="1"> bloquant</label>
<button class="large" type="submit">Ajouter</button>
</form></section>""")
    termines = cnx.execute("SELECT titre, statut, modifie_le FROM element WHERE statut IN ('fait', 'abandonné') "
                           "ORDER BY modifie_le DESC, id DESC LIMIT 10").fetchall()
    if termines:
        blocs.append("<section><h2>Terminé récemment</h2><ul>" + "".join(
            f"<li>{e(t['titre'])} <span class=\"badge\">{e(t['statut'])}</span></li>" for t in termines)
            + "</ul></section>")
    if agenda is not None:
        blocs.append(vue_agenda(lire_agenda(agenda, maintenant)))
    if atlas is not None:
        blocs.append(vue_atlas(lire_atlas(atlas)))
    return page(base, "OrguIA — roadmap", "".join(blocs), "E05", lien)


def vue_seances(base, chemin_base, fichier_creneaux, dossier, lien=None, maintenant=None):
    maintenant = maintenant or roadmap.maintenant_local()
    avance, creneaux = seances.lire_creneaux(fichier_creneaux)
    a_venir = [c for c in creneaux if c["fin"] > maintenant]
    blocs = ["<h1>Séances de tests manuels</h1>",
             f'<p class="contexte">Liste préparée automatiquement {avance.total_seconds() / 3600:g} h avant chaque séance, '
             "à partir des tests_manuels.md des favoris (lecture seule). Roberto guide la séance au PC.</p>"]
    if not a_venir:
        blocs.append('<p class="vide">Aucune séance prévue.</p>')
    else:
        items = []
        for c in a_venir:
            fichier = Path(dossier) / seances.nom_fichier(c)
            etat = (f"préparée ({e(fichier.name)})" if fichier.exists()
                    else f"préparation le {c['debut'] - avance:%d/%m à %H:%M}")
            items.append(f"<li>{c['debut']:%d/%m %H:%M}–{c['fin']:%H:%M} {e(c['nature'])}"
                         f"<div class=\"meta\">{etat}</div></li>")
        blocs.append(f'<section><h2>Prochaines séances</h2><ul class="roadmap">{"".join(items)}</ul></section>')
    cnx = seances.lecture(chemin_base)
    try:
        elements, illisibles = seances.liste_tests(cnx, maintenant)
    finally:
        cnx.close()
    lignes = "".join(
        f"<li>{e(x['titre'])}<div class=\"meta\"><span class=\"badge\">{e(x['projet'])}</span>"
        f"{' échéance ' + e(x['echeance']) if x['echeance'] else ''}</div></li>" for x in elements)
    blocs.append(f"<section><h2>Tests en attente ({len(elements)})</h2>"
                 + (f'<ol class="roadmap">{lignes}</ol>' if elements else '<p class="vide">Rien.</p>')
                 + (f'<p class="vide">Illisibles : {e(", ".join(illisibles))}</p>' if illisibles else "")
                 + "</section>")
    return page(base, "OrguIA — séances", "".join(blocs), "E06", lien)


def dernier_fichier(dossier, motif):
    try:
        fichiers = sorted(Path(dossier).glob(motif))
    except OSError:
        return None
    return fichiers[-1] if fichiers else None


def dernier_debrief(dossier):
    return dernier_fichier(dossier, "debrief_*.md")


def lire_diapos(texte):
    titre, diapos = "Débrief", []
    for ligne in texte.splitlines():
        ligne = ligne.strip()
        if ligne.startswith("## "):
            diapos.append({"titre": ligne[3:], "lignes": []})
        elif ligne.startswith("# "):
            titre = ligne[2:]
        elif diapos:
            diapos[-1]["lignes"].append(ligne)
    return titre, diapos


def corps_diapo(lignes):
    sortie, items, detail = [], [], None

    def cible():
        return detail["contenu"] if detail is not None else sortie

    def vider_items():
        if items:
            cible().append(f'<ul class="debrief">{"".join(items)}</ul>')
            items.clear()

    def fermer_detail():
        nonlocal detail
        vider_items()
        if detail is not None:
            sortie.append(f'<details><summary>{e(detail["resume"])}</summary>{"".join(detail["contenu"])}</details>')
            detail = None

    for ligne in lignes:
        if not ligne:
            fermer_detail()
        elif ligne.startswith("? "):
            fermer_detail()
            detail = {"resume": ligne[2:], "contenu": []}
        elif ligne.startswith("- "):
            items.append(f"<li>{e(ligne[2:])}</li>")
        else:
            vider_items()
            cible().append(f"<p>{e(ligne)}</p>")
    fermer_detail()
    return "".join(sortie)


def vue_debrief(base, dossier, numero=1):
    fichier = dernier_debrief(dossier)
    if fichier is None:
        return page(base, "OrguIA — débrief", '<p class="vide">Aucun débrief.</p>', "E07")
    try:
        titre, diapos = lire_diapos(fichier.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        diapos = []
    if not diapos:
        return page(base, "OrguIA — débrief", '<p class="vide">Débrief illisible.</p>', "E07")
    total = len(diapos)
    numero = min(max(numero, 1), total)
    diapo = diapos[numero - 1]
    avant = (f'<a class="pas" href="debrief?n={numero - 1}">Précédent</a>' if numero > 1
             else '<span class="pas inactif">Précédent</span>')
    apres = (f'<a class="pas suivant" href="debrief?n={numero + 1}">Suivant</a>' if numero < total
             else '<span class="pas inactif">Fin</span>')
    corps = (f'<p class="contexte">{e(titre)}</p>'
             f'<progress max="{total}" value="{numero}"></progress>'
             f'<section class="diapo"><p class="compte">Étape {numero} sur {total}</p>'
             f'<h1>{e(diapo["titre"])}</h1>{corps_diapo(diapo["lignes"])}</section>'
             f'<nav class="pas">{avant}{apres}</nav>')
    return page(base, "OrguIA — débrief", corps, "E07")


def vue_travail(base, dossier):
    fichier = dernier_fichier(dossier, "cadre_*.md")
    if fichier is None:
        return page(base, "OrguIA — travail du jour", '<p class="vide">Aucun cadre.</p>', "E08")
    try:
        texte = fichier.read_text(encoding="utf-8").replace("`", "")
    except (OSError, UnicodeDecodeError):
        return page(base, "OrguIA — travail du jour", '<p class="vide">Cadre illisible.</p>', "E08")
    titre, sections = lire_diapos(texte)
    preambule = []
    for ligne in texte.splitlines():
        ligne = ligne.strip()
        if ligne.startswith("## "):
            break
        if ligne and not ligne.startswith("# "):
            preambule.append(ligne)
    if not sections:
        return page(base, "OrguIA — travail du jour", '<p class="vide">Cadre illisible.</p>', "E08")
    corps = f'<h1>{e(titre)}</h1>{corps_diapo(preambule)}'
    for s in sections:
        corps += f'<section><h2>{e(s["titre"])}</h2>{corps_diapo(s["lignes"])}</section>'
    return page(base, "OrguIA — travail du jour", corps, "E08")


def contexte_discussion(query):
    q = parse_qs(query)
    brut = {k: q[k][0] for k in ("ecran", "url", "projet") if q.get(k)}
    try:
        m = valider({"texte": "-", **brut})
    except ValueError:
        m = {"ecran": "E03", "url": "", "projet": ""}
    return {k: m[k] for k in ("ecran", "url", "projet")}


def origine_autorisee(entetes):
    origine = entetes.get("Origin")
    if not origine:
        return False
    hote_origine = urlsplit(origine).netloc.lower()
    hotes = {(entetes.get(n) or "").split(",")[0].strip().lower() for n in ("X-Forwarded-Host", "Host")}
    hotes.discard("")
    return bool(hote_origine) and hote_origine in hotes


def base_depuis(prefixe):
    prefixe = (prefixe or "").strip()
    if not prefixe.startswith("/") or prefixe.startswith("//") or any(c in prefixe for c in '"<>\\: \r\n'):
        return "/"
    return prefixe.rstrip("/") + "/"


def identifiant(f):
    ident = f.get("id", "")
    if not ident.isdigit() or len(ident) > 12:
        raise ValueError("élément inconnu")
    return int(ident)


def echeance_formulaire(f):
    jour = f.get("date") or (roadmap.maintenant_local().date().isoformat() if f.get("heure") else "")
    echeance = roadmap.lire_echeance(f"{jour} {f.get('heure', '')}".strip())
    if jour and echeance is None:
        raise ValueError("échéance invalide")
    return echeance


def chemin_notes():
    chemin = Path(FICHIER_NOTES)
    return chemin if chemin.is_absolute() else RACINE / chemin


def creer_gestionnaire(chemin_base, discussion, notes, dossier_atlas=None,
                       fichier_creneaux=seances.FICHIER_CRENEAUX, dossier_seances=seances.DOSSIER_SEANCES,
                       chemin_agenda=None, dossier_debrief=None, dossier_retours=None):
    dossier_debrief = dossier_debrief or RACINE / "data" / "runs"
    dossier_retours = dossier_retours or retours.DOSSIER_RETOURS
    verrou_ecriture = threading.Lock()
    etat_notes = {"signature": None}

    def synchroniser_notes():
        try:
            st = Path(notes).stat()
            signature = (st.st_mtime_ns, st.st_size)
        except OSError:
            return
        with verrou_ecriture:
            if signature == etat_notes["signature"]:
                return
            cnx = None
            try:
                cnx = connecter(chemin_base)
                with cnx:
                    roadmap.importer_notes(cnx, notes)
                etat_notes["signature"] = signature
            except (sqlite3.Error, ValueError) as err:
                print(f"Import des notes impossible : {err}", file=sys.stderr)
            finally:
                if cnx is not None:
                    cnx.close()

    class Gestionnaire(BaseHTTPRequestHandler):
        server_version = "OrguIA"
        sys_version = ""
        timeout = 30

        def log_message(self, format, *args):
            pass

        def hote_refuse(self):
            port = self.server.server_address[1]
            if (self.headers.get("Host") or "").strip().lower() in (f"127.0.0.1:{port}", f"localhost:{port}"):
                return False
            self.envoyer(421, page("/", "Refusé", '<p class="vide">Hôte refusé.</p>'))
            return True

        def envoyer(self, code, corps, type_contenu="text/html; charset=utf-8"):
            donnees = corps.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", type_contenu)
            self.send_header("Content-Length", str(len(donnees)))
            self.send_header("Content-Security-Policy", CSP)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(donnees)

        def do_GET(self):
            if self.hote_refuse():
                return
            url = urlsplit(self.path)
            chemin = url.path
            base = base_depuis(self.headers.get("X-Forwarded-Prefix"))
            if chemin == "/style.css":
                return self.envoyer(200, CSS, "text/css; charset=utf-8")
            if chemin == "/discussion.js":
                return self.envoyer(200, JS, "text/javascript; charset=utf-8")
            if chemin == "/discussion":
                return self.envoyer(200, vue_discussion(base, contexte_discussion(url.query)))
            if chemin == "/api/conversation":
                return self.envoyer(200, json.dumps(discussion.lire(), ensure_ascii=False),
                                    "application/json; charset=utf-8")
            page_courante = chemin + (f"?{url.query}" if url.query else "")
            if chemin == "/debrief":
                brut = (parse_qs(url.query).get("n") or ["1"])[0]
                return self.envoyer(200, vue_debrief(base, dossier_debrief,
                                                     int(brut) if brut.isdigit() and len(brut) < 4 else 1))
            if chemin == "/travail":
                return self.envoyer(200, vue_travail(base, dossier_debrief))
            if chemin == "/seances":
                return self.envoyer(200, vue_seances(base, chemin_base, fichier_creneaux, dossier_seances,
                                                     lien_discussion("E06", page_courante)))
            if chemin == "/roadmap":
                synchroniser_notes()
                cnx = ouvrir_lecture(chemin_base)
                try:
                    return self.envoyer(200, vue_roadmap(cnx, base, lien_discussion("E05", page_courante),
                                                         atlas=dossier_atlas, agenda=chemin_agenda))
                finally:
                    cnx.close()
            cnx = ouvrir_lecture(chemin_base)
            try:
                if chemin == "/":
                    q = parse_qs(url.query)
                    filtres = {k: q[k][0].strip() for k in ("q", *STATUTS_FILTRES) if q.get(k) and q[k][0].strip()}
                    return self.envoyer(200, vue_liste(cnx, base, filtres, lien_discussion("E01", page_courante)))
                if chemin.startswith("/projet/") and chemin.count("/") == 2:
                    slug = unquote(chemin[len("/projet/"):])
                    contenu = vue_projet(cnx, base, slug, lien_discussion("E02", page_courante, slug))
                    if contenu is not None:
                        return self.envoyer(200, contenu)
                self.envoyer(404, page(base, "Introuvable", '<p class="vide">Page introuvable.</p>'))
            finally:
                cnx.close()

        def do_HEAD(self):
            self.do_GET()

        def refuser(self):
            self.send_response(405)
            self.send_header("Allow", "GET, HEAD")
            self.send_header("Content-Length", "0")
            self.end_headers()

        do_PUT = do_PATCH = do_DELETE = refuser

        def json_reponse(self, code, donnees):
            self.envoyer(code, json.dumps(donnees, ensure_ascii=False), "application/json; charset=utf-8")

        def corps_json(self):
            if not origine_autorisee(self.headers):
                self.json_reponse(403, {"erreur": "origine refusée"})
                return None
            if not (self.headers.get("Content-Type") or "").startswith("application/json"):
                self.json_reponse(415, {"erreur": "JSON attendu"})
                return None
            try:
                taille = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                taille = -1
            if taille < 0 or taille > CORPS_MAX:
                self.close_connection = True
                self.json_reponse(413, {"erreur": "message trop gros"})
                return None
            try:
                return json.loads(self.rfile.read(taille).decode("utf-8"))
            except ValueError:
                self.json_reponse(400, {"erreur": "requête invalide"})
                return None

        def corps_formulaire(self):
            if not origine_autorisee(self.headers):
                self.envoyer(403, page("/", "Refusé", '<p class="vide">Origine refusée.</p>'))
                return None
            if not (self.headers.get("Content-Type") or "").startswith("application/x-www-form-urlencoded"):
                self.envoyer(415, page("/", "Refusé", '<p class="vide">Formulaire attendu.</p>'))
                return None
            try:
                taille = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                taille = -1
            if taille < 0 or taille > CORPS_MAX:
                self.close_connection = True
                self.envoyer(413, page("/", "Refusé", '<p class="vide">Requête trop grosse.</p>'))
                return None
            q = parse_qs(self.rfile.read(taille).decode("utf-8", errors="replace"))
            return {k: v[0].strip() for k, v in q.items()}

        def retour_roadmap(self):
            self.send_response(303)
            self.send_header("Location", base_depuis(self.headers.get("X-Forwarded-Prefix")) + "roadmap")
            self.send_header("Content-Length", "0")
            self.end_headers()

        def action_roadmap(self, chemin):
            f = self.corps_formulaire()
            if f is None:
                return
            base = base_depuis(self.headers.get("X-Forwarded-Prefix"))
            verrou_ecriture.acquire()
            cnx = None
            try:
                cnx = connecter(chemin_base)
                with cnx:
                    if chemin == "/roadmap/echeance":
                        if not roadmap.changer_echeance(cnx, identifiant(f), echeance_formulaire(f)):
                            raise ValueError("élément inconnu")
                    elif chemin == "/roadmap/ajouter":
                        echeance = echeance_formulaire(f)
                        projet = f.get("projet") or None
                        roadmap.inserer(cnx, f.get("titre", "")[:300], echeance=echeance,
                                        bloquant=f.get("bloquant") == "1",
                                        projet_id=roadmap.trouver_projet(cnx, projet),
                                        projet_texte=projet)
                    elif chemin == "/roadmap/action":
                        ident = identifiant(f)
                        action = f.get("action", "")
                        if action in ("haut", "bas"):
                            roadmap.deplacer(cnx, ident, action)
                        elif not roadmap.changer_statut(cnx, ident, action):
                            raise ValueError("élément inconnu")
                    else:
                        roadmap.valider_ordre(cnx, f.get("creneau", ""))
            except ValueError as err:
                return self.envoyer(400, page(base, "Refusé", f'<p class="vide">{e(err)} · '
                                                              f'<a href="roadmap">retour</a></p>', "E05"))
            except sqlite3.Error as err:
                return self.envoyer(503, page(base, "Indisponible", f'<p class="vide">Base indisponible ({e(err)}) · '
                                                                    f'<a href="roadmap">retour</a></p>', "E05"))
            finally:
                if cnx is not None:
                    cnx.close()
                verrou_ecriture.release()
            self.retour_roadmap()

        def do_POST(self):
            if self.hote_refuse():
                self.close_connection = True
                return
            chemin = urlsplit(self.path).path
            if chemin in ("/roadmap/ajouter", "/roadmap/action", "/roadmap/valider", "/roadmap/echeance"):
                return self.action_roadmap(chemin)
            if chemin == "/api/message":
                donnees = self.corps_json()
                if donnees is None:
                    return
                try:
                    accepte = discussion.envoyer(donnees)
                except ValueError as err:
                    return self.json_reponse(400, {"erreur": str(err)})
                if not accepte:
                    return self.json_reponse(409, {"erreur": "Claude répond déjà, attends la fin de l'échange"})
                return self.json_reponse(202, {"ok": True})
            if chemin == "/api/retour":
                donnees = self.corps_json()
                if donnees is None:
                    return
                try:
                    identifiant = retours.ajouter(dossier_retours, donnees)
                except ValueError as err:
                    return self.json_reponse(400, {"erreur": str(err)})
                except OSError as err:
                    return self.json_reponse(503, {"erreur": f"enregistrement impossible : {err}"})
                return self.json_reponse(202, {"ok": True, "id": identifiant, "urgent": bool(donnees.get("urgent"))})
            if chemin == "/api/favoris/ordre":
                donnees = self.corps_json()
                if donnees is None:
                    return
                try:
                    ordre = ordonner_favoris(chemin_base, donnees.get("slugs") if isinstance(donnees, dict) else None)
                except ValueError as err:
                    return self.json_reponse(400, {"erreur": str(err)})
                return self.json_reponse(200, {"ordre": ordre})
            if chemin == "/api/favori":
                donnees = self.corps_json()
                if donnees is None:
                    return
                slug = donnees.get("slug") if isinstance(donnees, dict) else None
                if not isinstance(slug, str) or not slug:
                    return self.json_reponse(400, {"erreur": "slug manquant"})
                favori = basculer_favori(chemin_base, slug)
                if favori is None:
                    return self.json_reponse(404, {"erreur": "projet introuvable"})
                return self.json_reponse(200, {"favori": favori})
            self.refuser()

    return Gestionnaire


def creer_serveur(chemin_base=CHEMIN_BASE, hote=HOTE, port=PORT, discussion=None, notes=None,
                  atlas=DOSSIER_ATLAS, creneaux=seances.FICHIER_CRENEAUX, dossier_seances=seances.DOSSIER_SEANCES,
                  agenda=CHEMIN_AGENDA, dossier_retours=None):
    connecter(chemin_base).close()
    if discussion is None:
        discussion = Discussion(Path(chemin_base).parent)
    return ThreadingHTTPServer((hote, port),
                               creer_gestionnaire(chemin_base, discussion, notes or chemin_notes(), atlas,
                                                  creneaux, dossier_seances, agenda,
                                                  dossier_debrief=None, dossier_retours=dossier_retours))


def main():
    discussion = Discussion(Path(CHEMIN_BASE).parent)
    serveur = creer_serveur(discussion=discussion)
    seances.demarrer(CHEMIN_BASE)
    discussion.prechauffer()
    print(f"OrguIA sur http://{HOTE}:{PORT}/ (Ctrl+C pour arrêter)")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        serveur.server_close()


if __name__ == "__main__":
    main()

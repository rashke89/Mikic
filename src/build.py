# -*- coding: utf-8 -*-
"""Generates marta-site/index.html: one hash-routed page with every view of the demo site."""
import sys

OUT = sys.argv[1]


def li(items):
    return "".join("<li>%s</li>" % x for x in items)


SAMPLE = '<span class="chip">Primer</span>'
FILL = '<span class="chip chip-fill">Marta dopunjava</span>'

import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
CSS = open(os.path.join(HERE, "site.css"), encoding="utf-8").read()

JS = r"""
(function(){
  var views=[].slice.call(document.querySelectorAll('.view'));
  var menu=document.getElementById('menu'), burger=document.getElementById('burger');
  function activate(v){
    views.forEach(function(x){x.classList.toggle('active',x===v)});
    var name=v.id.replace('v-','');
    [].forEach.call(document.querySelectorAll('.menu a'),function(a){
      if(a.getAttribute('href')==='#'+name){a.setAttribute('aria-current','page')}else{a.removeAttribute('aria-current')}
    });
    menu.classList.remove('open'); burger.setAttribute('aria-expanded','false');
  }
  function route(){
    var h=(location.hash||'').replace('#','')||'pocetna';
    var v=document.getElementById('v-'+h);
    if(v){activate(v);window.scrollTo(0,0);return}
    var el=document.getElementById(h);
    if(el&&el.closest('.view')){activate(el.closest('.view'));el.scrollIntoView();return}
    activate(document.getElementById('v-pocetna'));
  }
  window.addEventListener('hashchange',route); route();
  burger.addEventListener('click',function(){
    var o=menu.classList.toggle('open'); burger.setAttribute('aria-expanded',o?'true':'false');
  });

  // every form is a demo: nothing leaves the page
  [].forEach.call(document.querySelectorAll('form[data-demo]'),function(f){
    f.addEventListener('submit',function(e){
      e.preventDefault();
      var d=f.querySelector('.done'); d.hidden=false; d.textContent=f.getAttribute('data-demo');
    });
  });

  // assessment questionnaire
  var q=document.getElementById('f-procena');
  if(q){
    var steps=[].slice.call(q.querySelectorAll('.step')), dots=[].slice.call(document.querySelectorAll('#qprog li')), i=0;
    var nav=document.getElementById('q-nav'), prev=document.getElementById('q-prev'), next=document.getElementById('q-next'), send=document.getElementById('q-send');
    nav.hidden=false;
    function go(n){
      i=Math.max(0,Math.min(steps.length-1,n));
      steps.forEach(function(s,k){s.hidden=k!==i});
      dots.forEach(function(d,k){d.classList.toggle('on',k<=i)});
      prev.hidden=i===0; next.hidden=i===steps.length-1; send.hidden=i!==steps.length-1;
    }
    go(0);
    prev.addEventListener('click',function(){go(i-1)});
    next.addEventListener('click',function(){go(i+1)});
    var pain=document.getElementById('q-bol'), out=document.getElementById('q-bol-out');
    pain.addEventListener('input',function(){out.textContent=pain.value});
    var warn=document.getElementById('rf-warn');
    function flags(){return q.querySelectorAll('input[name=rf]:checked').length}
    q.addEventListener('change',function(e){if(e.target.name==='rf'){warn.hidden=flags()===0}});
    q.addEventListener('submit',function(e){
      e.preventDefault();
      var r=document.getElementById('q-result'), ok=q.querySelector('input[name=odobrenje]:checked');
      var msg;
      if(flags()>0){msg='Označen je bar jedan znak upozorenja. Pre bilo kakvog vežbanja javi se lekaru. Marta će ti se javiti samo da dogovorite sledeći korak posle pregleda.'}
      else if(+pain.value>=7){msg='Bol od '+pain.value+'/10 je previsok za početak programa. Prvi korak je razgovor sa Martom i, ako ga još nije bilo, pregled kod lekara.'}
      else if(!ok||ok.value!=='da'){msg='Za početak programa treba ti odobrenje lekara ili fizioterapeuta. Na proceni dobijaš spisak pitanja koja vredi da im postaviš.'}
      else{msg='Na osnovu odgovora, razgovor kreće od programa "Leđa bez straha". Konačnu preporuku Marta daje na proceni.'}
      r.hidden=false;
      r.innerHTML='<b>Demo rezultat upitnika</b><br>'+msg+'<br><span class="fine">U demo verziji se ništa ne šalje i ne čuva.</span>';
      r.scrollIntoView({block:'center'});
    });
  }

  // subtle motion: cards rise in as they enter the screen, program numbers count up once
  var calm=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(!calm&&'IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){
      es.forEach(function(e){
        if(!e.isIntersecting)return;
        var el=e.target; io.unobserve(el);
        var sib=el.parentNode?[].indexOf.call(el.parentNode.children,el):0;
        el.style.animationDelay=Math.min(sib,5)*70+'ms';
        el.classList.add('in');
        if(el.classList.contains('nums')){
          [].forEach.call(el.querySelectorAll('b'),function(b){
            var n=parseInt(b.textContent,10); if(String(n)!==b.textContent.trim())return;
            var t0=null;
            function tick(t){if(!t0)t0=t;var p=Math.min(1,(t-t0)/900);b.textContent=Math.round(n*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(tick)}
            b.textContent='0'; requestAnimationFrame(tick);
          });
        }
      });
    },{threshold:0});
    [].forEach.call(document.querySelectorAll('.sec-head,.card,.gal figure,.duo-photo,.who li,.steps li,.phases li,.strip li,.feature,.nums,.sub,.panel,details,.split>*,.note'),function(el){io.observe(el)});
  }

  // member area demo
  var todo=document.getElementById('todo');
  if(todo){
    var cnt=document.getElementById('todo-count');
    todo.addEventListener('change',function(){
      cnt.textContent=todo.querySelectorAll('input:checked').length+' od '+todo.querySelectorAll('input').length+' urađeno';
    });
  }
})();
"""

# ---------------------------------------------------------------- shared bits
PHASES = """<ol class="phases">
<li><small>Nedelje 1–3</small><b>Smirivanje i kontrola</b><span>Disanje, hodanje, položaji koji rasterećuju leđa i prve vežbe kontrole trupa.</span></li>
<li><small>Nedelje 4–7</small><b>Stabilnost</b><span>Trup, kukovi i gluteus rade zajedno. Učiš da držiš neutralan položaj dok se krećeš.</span></li>
<li><small>Nedelje 8–10</small><b>Snaga</b><span>Pregib u kuku, čučanj, nošenje tereta. Opterećenje raste samo kada telo to dozvoli.</span></li>
<li><small>Nedelje 11–12</small><b>Povratak treningu</b><span>Plan za teretanu, sport ili svakodnevni život i rutina održavanja od 15 minuta.</span></li>
</ol>"""

DISCLAIMER = """<p class="note">Program nije medicinski tretman i ne zamenjuje pregled, dijagnozu ni fizikalnu terapiju. Počinje tek kada imaš odobrenje lekara ili fizioterapeuta za vežbanje. <a class="tlink" href="#odricanje">Medicinsko odricanje</a></p>"""

CTA = """<section class="cta"><div class="wrap">
<div class="stack"><h2>Prvi korak je razgovor od 20 minuta.</h2>
<p class="lead">Popuni kratak upitnik, izaberi termin i Marta ti kaže da li je program za tebe. Procena je besplatna i ne obavezuje te ni na šta.</p>
<div class="row"><a class="btn inv" href="#procena">Zakaži besplatnu procenu</a><a class="btn ghost" href="#kontakt">Pošalji poruku</a></div></div>
<dl><div><dt>Uživo</dt><dd>Teretana Konzulat, Niš</dd></div><div><dt>Online</dt><dd>Srbija i region, video poziv</dd></div><div><dt>Instagram</dt><dd><a href="https://www.instagram.com/marta_fit.coach/">@marta_fit.coach</a></dd></div></dl>
</div></section>"""


def page(slug, eyebrow, h1, lead, body, cta=True):
    b = ""
    return """<div class="view" id="v-%s">
<div class="page-head"><div class="wrap">%s<p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p></div></div>
%s
%s</div>""" % (slug, b, eyebrow, h1, lead, body, CTA if cta else "")


# ---------------------------------------------------------------- home
ICONS = {
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "shield": '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.500-7-4.500-7-9V6l7-3z"/><path d="M9 12l2 2 4-4"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8.500l5 3.500-5 3.500z"/>',
    "pulse": '<path d="M3 12h4l2-6 4 12 2-6h6"/>',
    "dumbbell": '<path d="M6 8v8M3 10v4M18 8v8M21 10v4M6 12h12"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4V5z"/>',
    "pin": '<path d="M12 21s7-6.200 7-11a7 7 0 10-14 0c0 4.800 7 11 7 11z"/><circle cx="12" cy="10" r="2.500"/>',
    "user": '<circle cx="12" cy="8" r="3.500"/><path d="M5 20c1-4 4-6 7-6s6 2 7 6"/>',
    "calendar": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 7 9-7"/>',
}


def icons(html):
    return re.sub(r"\{\{I:(\w+)\}\}", lambda m: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % ICONS[m.group(1)], html)


HOME = open(os.path.join(HERE, "home.html"), encoding="utf-8").read()

def avatar(kind, hair, skin, shirt):
    """Illustrated placeholder avatar: no real person's photo sits next to an invented quote."""
    if kind == "long":
        h = '<ellipse cx="24" cy="23" rx="13" ry="16" fill="%s"/>' % hair
        f = '<path d="M15.500 19c1-6 6-8 12-6 3 1 5 3 5 6-4 0-8-1.500-10-4-1.500 2-4 3.500-7 4z" fill="%s"/>' % hair
    elif kind == "bun":
        h = '<circle cx="24" cy="8.500" r="4.500" fill="%s"/><ellipse cx="24" cy="19" rx="10.500" ry="10" fill="%s"/>' % (hair, hair)
        f = '<path d="M15.500 19.500c2-5 6-7 8.500-7s6.500 2 8.500 7c-3-1.500-5.500-2-8.500-2s-5.500.500-8.500 2z" fill="%s"/>' % hair
    else:
        h = ""
        f = '<path d="M15 20c-.500-6 3.500-10 9-10s9.500 4 9 10c-1.500-3-4-4.500-9-4.500S16.500 17 15 20z" fill="%s"/>' % hair
    return ('<svg class="avatar" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" fill="#e7ecd2"/>%s'
            '<ellipse cx="24" cy="47" rx="17" ry="12" fill="%s"/><rect x="21" y="27" width="6" height="8" rx="3" fill="%s"/>'
            '<circle cx="24" cy="21" r="8.500" fill="%s"/>%s</svg>') % (h, shirt, skin, skin, f)


STORIES = [
    ("„Posle hernije na L5–S1 nisam smela da se sagnem. Posle tri meseca ponovo podižem ćerku bez razmišljanja.“",
     "Ivana S.", "38 godina, Niš · diskus hernija", "7", "2", avatar("long", "#3a2a22", "#e9c3a4", "#0d0f0c")),
    ("„Radim za računarom po ceo dan. Naučio sam kako da sedim, ustajem i treniram, a ukočenost ujutru je nestala.“",
     "Nemanja I.", "44 godine, online · bol od sedenja", "5", "1", avatar("short", "#2b2b2b", "#d9a987", "#56660a")),
    ("„Vratila sam se u teretanu posle godinu dana pauze. Mrtvo dizanje radim sa težinom koju nisam očekivala.“",
     "Tamara K.", "31 godina, Niš · išijas", "6", "2", avatar("bun", "#8a5a2b", "#f0d0b4", "#191c16")),
]


def story_cards():
    out = []
    for q, name, who, a, b, av in STORIES:
        out.append(
            '<article class="card story"><div class="top"><span class="stars" role="img" aria-label="Ocena 5 od 5">★★★★★</span>%s</div>'
            '<p class="q">%s</p><div class="who-line">%s<div><b>%s</b><span>%s</span></div></div>'
            '<p class="meta"><span>Bol pre <b>%s/10</b></span><span>Bol posle <b>%s/10</b></span></p></article>'
            % (SAMPLE, q, av, name, who, a, b)
        )
    return "".join(out)


FAQ = [
    ("Da li smem da vežbam sa diskus hernijom?", "Kod većine ljudi kretanje je deo oporavka, ali tu odluku donosi tvoj lekar. Program počinje tek kada imaš odobrenje za vežbanje."),
    ("Da li mi treba magnetna rezonanca ili novi nalaz?", "Ne moraš da radiš nove snimke zbog programa. Ako nalaz već imaš, pošalji ga uz upitnik da Marta zna šta je lekar zaključio. Marta ne tumači snimke."),
    ("Šta ako me zaboli tokom vežbe?", "Staješ, beležiš šta se desilo i javljaš Marti. Vežba se menja ili izbacuje. Oštar bol ili trnjenje koje se pojačava znače prekid i odlazak lekaru."),
    ("Koja oprema mi treba?", "Za početak prostirka i elastična traka. U kasnijim fazama bučice ili teretana."),
    ("Mogu li da pratim program ako ne živim u Nišu?", "Da. Video program i online vođenje rade se od kuće, a procena ide preko video poziva."),
    ("Kako se plaća?", "Način plaćanja i cene dobijaš u ponudi posle procene. " + FILL),
]


def faq_html():
    return "".join("<details><summary>%s</summary><p>%s</p></details>" % x for x in FAQ)


# ---------------------------------------------------------------- programs
PROGRAMS = [
    dict(slug="program-video", tag="Samostalno · 12 nedelja", name="Leđa bez straha", img="marta-veslanje-2.jpg",
         alt="Marta radi veslanje bučicom na klupi",
         lead="Video program u 4 faze za ljude kojima je lekar odobrio vežbanje posle hernije, išijasa ili dugotrajnog bola u leđima.",
         who=["imaš odobrenje lekara ili fizioterapeuta", "bol ti je trenutno 5/10 ili manji", "možeš da odvojiš 3 puta nedeljno po 40 minuta", "želiš da vežbaš svojim tempom, bez termina"],
         gets=["36 treninga sa snimkom svake vežbe", "lakšu i težu verziju svake vežbe", "dnevnik bola i nedeljni upitnik napretka", "plan održavanja posle 12. nedelje", "pristup programu 12 meseci"],
         extra='<div class="sec-head" style="margin-top:56px"><h2>Plan po nedeljama</h2></div>' + PHASES),
    dict(slug="program-online", tag="Online · mesečno", name="Online vođenje 1 na 1", img="marta-stalak.jpg",
         alt="Marta sa šipkom u stalku za čučanj",
         lead="Plan pravljen prema tvom nalazu i tvojoj nedelji. Marta ga menja kako napreduješ i gleda snimke tvojih vežbi.",
         who=["želiš plan pravljen samo za tebe", "treba ti neko ko proverava tehniku", "tvoj raspored se menja iz nedelje u nedelju", "ne živiš u Nišu ili ti online više odgovara"],
         gets=["procenu pokreta preko video poziva", "individualni plan u aplikaciji", "nedeljni pregled i izmene plana", "pregled snimaka tvojih vežbi", "odgovor na poruke radnim danima"],
         extra='<div class="sec-head" style="margin-top:56px"><h2>Kako izgleda jedan mesec</h2></div><ol class="phases">'
               '<li><small>Nedelja 1</small><b>Procena i plan</b><span>Video poziv, pregled nalaza koji imaš i prvi plan.</span></li>'
               '<li><small>Nedelja 2</small><b>Tehnika</b><span>Šalješ snimke vežbi, dobijaš ispravke.</span></li>'
               '<li><small>Nedelja 3</small><b>Opterećenje</b><span>Plan se pojačava ili olakšava prema dnevniku bola.</span></li>'
               '<li><small>Nedelja 4</small><b>Pregled meseca</b><span>Šta se promenilo i šta radimo sledećeg meseca.</span></li></ol>'),
    dict(slug="program-uzivo", tag="Uživo · Niš", name="Trening uživo", img="marta-veslanje-1.jpg",
         alt="Marta radi veslanje bučicom i gleda u kameru",
         lead="Rad jedan na jedan u teretani Konzulat. Za one kojima je najvažnije da neko stoji pored njih dok ponovo uče da podižu.",
         who=["živiš u Nišu ili okolini", "strah od pokreta ti je veća prepreka od bola", "treba ti ispravka tehnike na licu mesta", "želiš da se vratiš tegovima"],
         gets=["procenu pokreta na prvom terminu", "2 do 3 termina nedeljno", "plan za dane bez treninga", "merenje napretka jednom mesečno", "dogovor sa tvojim fizioterapeutom, ako ga imaš"],
         extra=""),
]


# back helper above needs slug + label; keep it simple instead
def page_back(slug, eyebrow, h1, lead, body, back_slug, back_label, cta=True):
    html = page(slug, eyebrow, h1, lead, body, cta=cta)
    return html.replace('<div class="wrap"><p class="eyebrow">', '<div class="wrap"><a class="back" href="#%s">← %s</a><p class="eyebrow">' % (back_slug, back_label), 1)


def program_page(p):
    body = """<section class="page-body"><div class="wrap">
<div class="split"><div class="stack">
<h2>Za koga je</h2><ul class="ticks">%s</ul>
<h2 style="margin-top:18px">Šta dobijaš</h2><ul class="ticks">%s</ul>
<p class="price" style="margin-top:18px">— RSD %s</p>
<div class="row"><a class="btn" href="#procena">Zakaži besplatnu procenu</a><a class="tlink" href="#pitanja">Česta pitanja</a></div>
</div><img src="img/%s" alt="%s"></div>
%s
<div style="margin-top:40px">%s</div>
</div></section>""" % (li(p["who"]), li(p["gets"]), FILL, p["img"], p["alt"], p["extra"], DISCLAIMER)
    return page_back(p["slug"], p["tag"], p["name"], p["lead"], body, "programi", "Svi programi")


PROGRAMS_LIST = page(
    "programi", "Programi", "Izaberi kako želiš da radiš.",
    "Sva tri programa prate isti redosled: prvo kontrola, zatim stabilnost, pa snaga. Razlikuju se po tome koliko je Marta uz tebe.",
    """<section class="page-body"><div class="wrap">
<div class="grid g3">%s</div>
<div class="sec-head" style="margin-top:64px"><p class="eyebrow">Zajedničko za sve programe</p><h2>Četiri faze, 12 nedelja.</h2></div>
%s
<div style="margin-top:32px">%s</div>
</div></section>""" % (
        "".join(
            '<article class="card prog%s"><p class="tag">%s</p><h3>%s</h3><p>%s</p><p class="price">— RSD %s</p><a class="btn small" href="#%s">Detalji programa</a></article>'
            % (" best" if p["slug"] == "program-online" else "", p["tag"], p["name"], p["lead"], FILL, p["slug"])
            for p in PROGRAMS
        ),
        PHASES, DISCLAIMER,
    ),
)

# ---------------------------------------------------------------- problem pages
PROBLEMS = [
    dict(slug="diskus-hernija", eyebrow="Diskus hernija", h1="Vežbanje posle diskus hernije",
         lead="Dijagnoza nije kraj kretanja. Kada lekar dozvoli vežbanje, dobar program vraća snagu i poverenje u sopstvena leđa.",
         feel=["bol u donjem delu leđa koji se pojačava pri sedenju ili saginjanju", "bol, trnjenje ili žarenje koje se spušta niz nogu", "strah od podizanja, čučnja ili vezivanja pertli", "fizikalna terapija je završena, a ne znaš šta dalje"],
         do=["razgovor o nalazu koji imaš i proceni pokreta", "disanje i kontrola trupa bez provociranja bola", "postepeno jačanje kukova, leđa i trupa", "bezbedno podizanje, sedenje i ustajanje", "plan povratka teretani ili sportu"]),
    dict(slug="isijas", eyebrow="Išijas", h1="Išijas: do kretanja bez žarenja niz nogu",
         lead="Bol koji ide od leđa ka stopalu plaši više nego što mora. Kada lekar isključi hitna stanja, vežbanje se uvodi oprezno i u malim dozama.",
         feel=["oštar ili žareći bol od zadnjice niz zadnju stranu noge", "trnjenje ili mravinjanje u potkolenici ili stopalu", "bol jači pri dugom sedenju ili vožnji", "nesigurnost koje istezanje pomaže, a koje odmaže"],
         do=["položaji i pokreti koji smiruju simptome", "hodanje u dozama koje telo podnosi", "jačanje gluteusa i trupa bez pritiska na nerv", "praćenje gde se bol oseća iz nedelje u nedelju", "povratak sedenju, vožnji i treningu"]),
    dict(slug="bol-u-ledjima", eyebrow="Bol od sedenja", h1="Bol u leđima od sedenja",
         lead="Leđa retko boli jedan pogrešan pokret. Češće ih boli osam sati bez pokreta. Rešenje je više kretanja i više snage, raspoređeno kroz dan.",
         feel=["ukočenost kada ustaneš posle dugog sedenja", "tup bol u donjem delu leđa do kraja radnog dana", "olakšanje kada hodaš, pogoršanje kada sediš", "bol se vraća čim preskočiš nedelju vežbanja"],
         do=["pauze od 2 minuta koje staju u radni dan", "snaga trupa, kukova i gornjeg dela leđa", "podešavanje radnog mesta bez skupe opreme", "trening od 30 minuta, 3 puta nedeljno", "rutina održavanja kada bol prođe"]),
]

DONT = ["ne postavljamo dijagnozu i ne tumačimo snimke", "ne zamenjujemo fizikalnu terapiju ni lekove", "ne radimo kroz oštar bol"]


def problem_page(p):
    body = """<section class="page-body"><div class="wrap">
<div class="grid g3">
<div class="card"><h3>Kako se obično oseća</h3><ul class="ticks">%s</ul></div>
<div class="card"><h3>Šta radimo</h3><ul class="ticks">%s</ul></div>
<div class="card"><h3>Šta ne radimo</h3><ul class="ticks no">%s</ul><p>Znaci upozorenja zbog kojih prvo ideš lekaru nalaze se u <a class="tlink" href="#odricanje">medicinskom odricanju</a>.</p></div>
</div>
<div class="sec-head" style="margin-top:64px"><p class="eyebrow">Put kroz program</p><h2>Od smirivanja do snage.</h2></div>
%s
<div class="row" style="margin-top:32px"><a class="btn" href="#procena">Zakaži besplatnu procenu</a><a class="btn ghost" href="#program-video">Program „Leđa bez straha“</a></div>
<div style="margin-top:32px">%s</div>
</div></section>""" % (li(p["feel"]), li(p["do"]), li(DONT), PHASES, DISCLAIMER)
    return page(p["slug"], p["eyebrow"], p["h1"], p["lead"], body)


# ---------------------------------------------------------------- other pages
TRENING = page(
    "trening", "Lični i online trening", "Trening za telo koje želiš.",
    "Pored programa za leđa, Marta vodi klijente kroz mršavljenje, izgradnju mišićne mase i definiciju. Uživo u Konzulatu ili online.",
    """<section class="page-body"><div class="wrap">
<div class="grid g3">
<article class="card"><h3>Mršavljenje</h3><p>Trening snage i plan kretanja koji možeš da držiš mesecima, bez iscrpljujućih dijeta.</p></article>
<article class="card"><h3>Mišićna masa</h3><p>Progresivno opterećenje, dovoljno oporavka i plan koji se menja kada napredak stane.</p></article>
<article class="card"><h3>Definicija</h3><p>Zadržavanje snage dok se smanjuje procenat masti, sa jasnim merenjima svake dve nedelje.</p></article>
</div>
<div class="split" style="margin-top:56px"><div class="stack">
<h2>Uživo ili online</h2>
<ul class="ticks"><li>lični trening u teretani Konzulat u Nišu</li><li>online plan sa nedeljnim pregledom</li><li>analiza telesne kompozicije na početku</li><li>program prilagođen povredama koje imaš</li></ul>
<p class="price">— RSD mesečno %s</p>
<div class="row"><a class="btn" href="#kontakt">Pošalji upit</a></div></div>
<img src="img/marta-cucanj.jpg" alt="Marta radi čučanj sa šipkom"></div>
</div></section>""" % FILL,
)

O_MENI = page(
    "o-meni", "O meni", "Marta Mikić, personalni trener.",
    "Sertifikovani personalni trener iz Niša. Radim u teretani Konzulat, uživo i online.",
    icons("""<section class="page-body"><div class="wrap split about">
<div class="duo-photo">
<img class="main" src="img/marta-bucice.jpg" alt="Marta Mikić pored stalka sa bučicama">
<img class="small" src="img/marta-teg.jpg" alt="Marta drži bučicu od 5 kg">
<p class="badge"><b>Sertifikovani trener</b><span>Konzulat, Niš</span></p>
</div>
<div class="stack">
<p class="eyebrow">Zdravo, ja sam Marta</p>
<h2>Leđa posle povrede traže snagu i strpljenje.</h2>
<p>U Konzulatu vodim klijente kroz mršavljenje, izgradnju mišićne mase i definiciju. Poslednjih godina sve češće radim sa ljudima koji dolaze sa nalazom diskus hernije i strahom od svakog saginjanja.</p>
<p>Zato moji programi kreću od disanja i hodanja, a završavaju se sa tegovima. Bez preskakanja koraka i bez rada kroz bol.</p>
<blockquote>„Radi ono što voliš i svaki dan će imati smisla.“</blockquote>
<div class="row"><a class="btn" href="#procena">Zakaži besplatnu procenu {{I:arrow}}</a><a class="tlink" href="#programi">Pogledaj programe</a></div>
</div>
</div></section>

<section class="strip"><div class="wrap"><ul class="three">
<li><span class="tile">{{I:pin}}</span><div><b>Gde radim</b><span>Teretana Konzulat u Nišu i online, preko video poziva i aplikacije.</span></div></li>
<li><span class="tile">{{I:user}}</span><div><b>Sa kim radim</b><span>Ljudi posle hernije i išijasa, sedelački posao, mršavljenje i snaga.</span></div></li>
<li><span class="tile">{{I:layers}}</span><div><b>Kako radim</b><span>Četiri faze, od smirivanja simptoma do povratka punom treningu.</span></div></li>
</ul></div></section>

<section class="tint"><div class="wrap">
<div class="sec-head"><p class="eyebrow">Moj pristup</p><h2>Tri pravila kojih se držim sa svakim klijentom</h2></div>
<ol class="grid g3 steps">
<li><b>Prvo pitam šta boli</b><span>Svaka saradnja počinje upitnikom i razgovorom. Plan pravim tek kada znam nalaz, bol i cilj.</span></li>
<li><b>Snaga se gradi polako</b><span>Opterećenje raste kada telo to dozvoli. Dnevnik bola odlučuje o sledećem koraku.</span></li>
<li><b>Lekar ima prvu reč</b><span>Ne postavljam dijagnoze. Ako nešto nije za trening, kažem to i uputim te dalje.</span></li>
</ol>
</div></section>

<section class="dark"><div class="wrap">
<div class="sec-head"><p class="eyebrow">Stručnost</p><h2>Edukacija i saradnja</h2></div>
<div class="grid g3">
<div class="card"><span class="tile solid">{{I:shield}}</span><h3>Edukacija i sertifikati</h3><ul class="ticks"><li>Sertifikovani personalni trener</li><li>Naziv škole i godina %(fill)s</li><li>Edukacija iz korektivnog vežbanja %(fill)s</li></ul></div>
<div class="card"><span class="tile solid">{{I:pulse}}</span><h3>Zašto baš leđa</h3><p>Lična priča ili prvi klijent sa hernijom koji je promenio način rada. %(fill)s</p></div>
<div class="card"><span class="tile solid">{{I:chat}}</span><h3>Sa kim sarađujem</h3><p>Fizioterapeut ili fizijatar kome upućujem klijente kada trening nije prvi korak. %(fill)s</p></div>
</div>
</div></section>

<section><div class="wrap">
<div class="sec-head"><p class="eyebrow">U teretani</p><h2>Kako izgleda moj radni dan</h2></div>
<div class="gal">
<figure><img src="img/marta-veslanje-1.jpg" alt="Marta radi veslanje bučicom na klupi"><figcaption>Veslanje bučicom</figcaption></figure>
<figure><img src="img/marta-sipka.jpg" alt="Marta sa šipkom na leđima"><figcaption>Rad sa šipkom</figcaption></figure>
<figure><img src="img/marta-cucanj.jpg" alt="Marta radi čučanj"><figcaption>Čučanj</figcaption></figure>
<figure><img src="img/marta-klupa.jpg" alt="Marta pored klupe u teretani"><figcaption>Priprema za seriju</figcaption></figure>
</div>
</div></section>""" % dict(fill=FILL)),
)

REZULTATI = page(
    "rezultati", "Rezultati klijenata", "Šta klijenti ponovo mogu.",
    "Svaka priča ima tri podatka: bol na početku, bol na kraju i jednu stvar koju klijent ponovo radi.",
    """<section class="page-body"><div class="wrap">
<p class="note">Imena, likovi i izjave na karticama su izmišljeni primeri izgleda. Prave priče, fotografije i snimci objavljuju se samo uz pisanu saglasnost klijenta.</p>
<div class="grid g3" style="margin-top:28px">%s</div>
<div class="sec-head" style="margin-top:64px"><h2>Kako merimo napredak</h2></div>
<div class="grid g3">
<div class="card"><h3>Skala bola 0–10</h3><p>Beležiš je jednom nedeljno, uvek u isto vreme, za prethodnih sedam dana.</p></div>
<div class="card"><h3>Svakodnevni pokreti</h3><p>Sedenje 30 minuta, vezivanje pertli, podizanje kese od 5 kg. Šta možeš bez bola.</p></div>
<div class="card"><h3>Snaga</h3><p>Koliko dugo držiš izdržaj i koju težinu podižeš na kraju svake faze.</p></div>
</div>
</div></section>""" % story_cards(),
)

ARTICLES = [
    dict(slug="clanak-pocetak", title="Diskus hernija i vežbanje: odakle početi", min="4 min",
         lead="Tri pitanja koja treba da postaviš lekaru i tri navike sa kojima možeš da kreneš čim dobiješ odobrenje.",
         body="""<p>Kada dobiješ nalaz, prva reakcija je mirovanje. Kratak odmor u akutnoj fazi ima smisla, ali dugo ležanje obično ne pomaže. Većina stručnih preporuka danas savetuje da se ostane u pokretu koliko bol dozvoljava.</p>
<h2>Pitaj lekara tri stvari</h2>
<ul class="ticks"><li>Da li smem da vežbam i od kada?</li><li>Koje pokrete za sada da izbegavam?</li><li>Koji simptomi znače da odmah treba da se javim?</li></ul>
<h2>Sa čime se obično kreće</h2>
<ul class="ticks"><li>Hodanje u kratkim deonicama, više puta dnevno.</li><li>Disanje i blaga aktivacija trupa u ležećem položaju.</li><li>Česta promena položaja umesto dugog sedenja.</li></ul>
<p>Opterećenje se dodaje tek kada ove stvari prolaze bez pogoršanja simptoma. Plan za tebe pravi se posle procene.</p>"""),
    dict(slug="clanak-sedenje", title="Pet navika za leđa ako sediš osam sati", min="3 min",
         lead="Stolica od 500 evra pomaže manje nego tajmer na telefonu.",
         body="""<p>Ne postoji savršen položaj sedenja. Najbolji položaj je sledeći, pa je cilj da ih menjaš što češće.</p>
<ul class="ticks"><li>Ustani na svakih 30 do 45 minuta, makar na jedan minut.</li><li>Telefonske razgovore vodi u hodu.</li><li>Ekran podigni tako da gledaš pravo, a stopala drži na podu.</li><li>Posle posla prošetaj 15 minuta pre nego što sedneš ponovo.</li><li>Dva do tri puta nedeljno radi trening snage za trup i kukove.</li></ul>
<p>Ako bol traje duže od nekoliko nedelja ili se širi niz nogu, javi se lekaru pre nego što kreneš sa programom.</p>"""),
    dict(slug="clanak-lekar", title="Kada bol u leđima traži lekara, a ne trenera", min="3 min",
         lead="Znaci upozorenja koje svaki trener treba da zna i zbog kojih trening čeka.",
         body="""<p>Većina bolova u leđima prolazi uz kretanje i vreme. Postoje, ipak, znaci zbog kojih se prvo ide na pregled.</p>
<ul class="ticks warn"><li>Utrnulost u predelu prepona ili sedalnog dela.</li><li>Novi problemi sa mokrenjem ili stolicom.</li><li>Slabost u nozi koja se pogoršava.</li><li>Bol posle pada, udarca ili saobraćajne nezgode.</li><li>Temperatura, neobjašnjiv gubitak težine ili noćni bol koji ne popušta.</li></ul>
<p>Prva dva znaka su hitna i traže odlazak u hitnu službu istog dana. Ako se prepoznaješ u bilo kom, trening čeka dok lekar ne kaže da je bezbedno.</p>"""),
]

COVERS = [("Hernija", "marta-sipka.jpg"), ("Sedenje", "marta-klupa.jpg"), ("Lekar", "marta-bucice.jpg")]


def blog_cards():
    return "".join(
        '<article class="card pcard"><div class="cover"><img src="img/%s" alt=""><span></span><b>%s</b></div>'
        '<div class="body" style="padding-top:20px"><p class="meta-line">%s · čitanje %s</p><h3>%s</h3><p>%s</p>'
        '<a class="tlink" href="#%s">Pročitaj</a></div></article>'
        % (img, key, SAMPLE, a["min"], a["title"], a["lead"], a["slug"])
        for (key, img), a in zip(COVERS, ARTICLES)
    )


BLOG = page(
    "blog", "Blog", "Saveti za leđa koja rade.",
    "Kratki tekstovi o vežbanju posle hernije, išijasu i sedenju. Bez obećanja i bez čarobnih vežbi.",
    """<section class="page-body"><div class="wrap">
<p class="note">Tekstovi su primeri. Pre objave ih pregleda Marta, a medicinske tvrdnje fizioterapeut ili lekar.</p>
<div class="grid g3" style="margin-top:28px">%s</div>
</div></section>""" % blog_cards(),
)


def article_page(a):
    body = '<section class="page-body"><div class="wrap"><div class="prose">%s%s</div></div></section>' % (a["body"], DISCLAIMER)
    return page_back(a["slug"], "Blog · " + a["min"] + " čitanja", a["title"], a["lead"], body, "blog", "Svi tekstovi")


PROCENA = page(
    "procena", "Besplatna procena", "Upitnik i zakazivanje.",
    "Četiri kratka koraka, oko 3 minuta. Na osnovu odgovora Marta zna odakle da krene razgovor.",
    """<section class="page-body"><div class="wrap split">
<div class="panel">
<ol class="qprog" id="qprog" aria-hidden="true"><li class="on"></li><li></li><li></li><li></li></ol>
<form id="f-procena" novalidate>
<fieldset class="step"><legend>1. O tebi</legend>
<label for="q-ime">Ime i prezime<input id="q-ime" type="text" autocomplete="name"></label>
<label for="q-god">Godine<input id="q-god" type="number" min="16" max="90" inputmode="numeric"></label>
<label for="q-nacin">Kako želiš da radiš<select id="q-nacin"><option>Još ne znam</option><option>Samostalno, uz video program</option><option>Online, uz vođenje</option><option>Uživo u Nišu</option></select></label>
</fieldset>
<fieldset class="step"><legend>2. Tvoja leđa</legend>
<label for="q-dg">Šta ti je rečeno na pregledu<select id="q-dg"><option>Bez pregleda do sada</option><option>Diskus hernija ili protruzija</option><option>Išijas</option><option>Bol u leđima bez jasnog uzroka</option><option>Stanje posle operacije</option><option>Nešto drugo</option></select></label>
<label for="q-traje">Koliko dugo traje<select id="q-traje"><option>Manje od 6 nedelja</option><option>6 nedelja do 3 meseca</option><option>Duže od 3 meseca</option></select></label>
<label for="q-bol">Najjači bol u poslednjih 7 dana (0 = bez bola, 10 = najjači mogući)
<span class="pain"><input id="q-bol" type="range" min="0" max="10" value="4"><output id="q-bol-out" for="q-bol">4</output></span></label>
</fieldset>
<fieldset class="step"><legend>3. Bezbednost</legend>
<p>Označi sve što važi za tebe u poslednjih mesec dana.</p>
<label class="check" for="rf1"><input id="rf1" type="checkbox" name="rf"><span>Utrnulost u predelu prepona ili sedalnog dela</span></label>
<label class="check" for="rf2"><input id="rf2" type="checkbox" name="rf"><span>Teškoće sa mokrenjem ili stolicom</span></label>
<label class="check" for="rf3"><input id="rf3" type="checkbox" name="rf"><span>Slabost u nozi koja se pogoršava</span></label>
<label class="check" for="rf4"><input id="rf4" type="checkbox" name="rf"><span>Bol je počeo posle pada ili udarca</span></label>
<label class="check" for="rf5"><input id="rf5" type="checkbox" name="rf"><span>Temperatura ili noćni bol koji ne popušta</span></label>
<p class="note" id="rf-warn" hidden>Ovo su znaci zbog kojih prvo treba da te pregleda lekar. Upitnik možeš da pošalješ, ali program ne počinje pre pregleda.</p>
<p style="font-weight:600">Da li imaš odobrenje lekara ili fizioterapeuta za vežbanje?</p>
<div class="slots"><label for="od1"><input id="od1" type="radio" name="odobrenje" value="da"><span>Da</span></label><label for="od2"><input id="od2" type="radio" name="odobrenje" value="ne"><span>Ne</span></label><label for="od3"><input id="od3" type="radio" name="odobrenje" value="nisam"><span>Nije bilo reči o tome</span></label></div>
</fieldset>
<fieldset class="step"><legend>4. Termin i kontakt</legend>
<p>Izaberi termin za razgovor od 20 minuta.</p>
<div class="slots"><label for="t1"><input id="t1" type="radio" name="termin"><span>Pon 18:00</span></label><label for="t2"><input id="t2" type="radio" name="termin"><span>Uto 09:30</span></label><label for="t3"><input id="t3" type="radio" name="termin"><span>Sre 19:00</span></label><label for="t4"><input id="t4" type="radio" name="termin"><span>Čet 12:00</span></label><label for="t5"><input id="t5" type="radio" name="termin"><span>Sub 10:00</span></label></div>
<label for="q-tel">Telefon (Viber ili WhatsApp)<input id="q-tel" type="tel" autocomplete="tel"></label>
<label for="q-mail">Mejl<input id="q-mail" type="email" autocomplete="email"></label>
<label class="check" for="q-ok"><input id="q-ok" type="checkbox"><span>Izričito pristajem da Marta obradi moje odgovore o zdravlju radi procene. <a href="#privatnost">Politika privatnosti</a></span></label>
</fieldset>
<div class="row" id="q-nav" hidden><button class="btn ghost small" type="button" id="q-prev">Nazad</button><button class="btn small" type="button" id="q-next">Dalje</button></div>
<button class="btn" type="submit" id="q-send">Pošalji upitnik</button>
<p class="done" id="q-result" hidden></p>
</form></div>
<div class="stack">
<h2>Šta se dešava posle</h2>
<ul class="ticks"><li>Marta čita odgovore pre razgovora.</li><li>Na pozivu prolazite kroz nalaz, bol i ciljeve.</li><li>Dobijaš preporuku programa ili savet da prvo odeš lekaru.</li><li>Nema obaveze kupovine.</li></ul>
<p class="note">Termini su primeri. U pravoj verziji povlače se iz Martinog kalendara.</p>
<img src="img/marta-stalak.jpg" alt="Marta sa šipkom u stalku za čučanj" style="border-radius:22px">
</div>
</div></section>""",
    cta=False,
)

KONTAKT = page(
    "kontakt", "Kontakt", "Piši Marti.",
    "Za pitanja o programima, saradnji ili terminima u Nišu.",
    """<section class="page-body"><div class="wrap split">
<div class="panel"><form data-demo="Demo: poruka bi stigla Marti na mejl. U demo verziji se ništa ne šalje.">
<label for="k-ime">Ime<input id="k-ime" type="text" autocomplete="name" required></label>
<label for="k-mail">Mejl<input id="k-mail" type="email" autocomplete="email" required></label>
<label for="k-tema">Tema<select id="k-tema"><option>Programi za leđa</option><option>Lični trening u Nišu</option><option>Online trening</option><option>Nešto drugo</option></select></label>
<label for="k-poruka">Poruka<textarea id="k-poruka" rows="5" required></textarea></label>
<button class="btn" type="submit">Pošalji poruku</button><p class="done" hidden></p></form></div>
<div class="stack">
<h2>Gde me možeš naći</h2>
<p><b>Teretana Konzulat</b><br>Cara Dušana 54, Niš<br><span class="fine">Tačna lokacija i radni dani: %(fill)s</span></p>
<p><b>Instagram</b><br><a class="tlink" href="https://www.instagram.com/marta_fit.coach/">@marta_fit.coach</a></p>
<p><b>Telefon, Viber, WhatsApp</b><br>06x xxx xx xx %(fill)s</p>
<p><b>Mejl</b><br>adresa@domen.rs %(fill)s</p>
</div>
</div></section>""" % dict(fill=FILL),
    cta=False,
)

DRAFT = '<p class="note">Nacrt teksta. Pre objave ga usklađuje pravnik sa podacima Martine firme.</p>'

LEGAL = [
    ("odricanje", "Medicinsko odricanje", "Šta programi jesu, šta nisu i kada se prvo ide lekaru.",
     """<h2>Programi nisu medicinska usluga</h2><p>Sadržaj sajta i svi programi služe vežbanju i edukaciji. Marta Mikić je personalni trener. Ne postavlja dijagnoze, ne tumači snimke i ne propisuje terapiju.</p>
<h2>Odobrenje lekara</h2><p>Ako imaš dijagnozu diskus hernije, išijasa ili drugo stanje kičme, program počinješ tek kada ti lekar ili fizioterapeut odobri vežbanje.</p>
<h2>Kada prekidaš i javljaš se lekaru</h2><ul class="ticks warn"><li>utrnulost u predelu prepona ili sedalnog dela</li><li>teškoće sa mokrenjem ili stolicom</li><li>slabost u nozi koja se pogoršava</li><li>bol posle pada ili udarca</li><li>temperatura, neobjašnjiv gubitak težine ili noćni bol koji ne popušta</li></ul>
<h2>Tvoja odgovornost</h2><p>Vežbaš prema uputstvima i u granicama koje ti je lekar postavio. Rezultati se razlikuju od osobe do osobe i ne mogu se garantovati.</p>"""),
    ("uslovi", "Uslovi korišćenja", "Pravila kupovine i korišćenja programa.",
     """<h2>Ko pruža uslugu</h2><p>Naziv firme, PIB, matični broj i adresa. """ + FILL + """</p>
<h2>Šta kupuješ</h2><p>Pristup video programu na određeno vreme, mesečno online vođenje ili termine uživo. Opis i trajanje stoje na strani svakog programa.</p>
<h2>Pristup i nalog</h2><p>Pristup je ličan. Snimci i planovi se ne dele i ne preprodaju.</p>
<h2>Plaćanje</h2><p>Cene su u dinarima. Načini plaćanja navode se u ponudi i na strani za naplatu.</p>
<h2>Zdravstveni uslovi</h2><p>Kupovinom potvrđuješ da znaš sadržaj medicinskog odricanja i da su odgovori u upitniku tačni.</p>"""),
    ("privatnost", "Politika privatnosti", "Koje podatke prikupljamo i zašto.",
     """<h2>Podaci koje prikupljamo</h2><ul class="ticks"><li>ime, mejl i telefon iz formulara</li><li>odgovore iz upitnika o bolu, nalazu i ciljevima</li><li>dnevnik bola i napretka u članskom delu</li></ul>
<h2>Podaci o zdravlju</h2><p>Odgovori iz upitnika su podaci o zdravlju, koje Zakon o zaštiti podataka o ličnosti svrstava u posebne vrste podataka. Obrađujemo ih samo uz tvoj izričit pristanak i samo radi procene i vođenja programa.</p>
<h2>Ko ima pristup</h2><p>Marta i, uz tvoju saglasnost, fizioterapeut sa kojim sarađuje. Podatke ne prodajemo i ne delimo sa oglašivačima.</p>
<h2>Koliko čuvamo</h2><p>Dok traje saradnja i 12 meseci posle. Rok se usklađuje pre objave.</p>
<h2>Tvoja prava</h2><p>Možeš da tražiš uvid, ispravku, brisanje i povlačenje pristanka u svakom trenutku, porukom na kontakt mejl.</p>"""),
    ("povracaj", "Povraćaj novca", "Kada i kako možeš da odustaneš od kupovine.",
     """<h2>Odustanak od kupovine</h2><p>Kod kupovine na daljinu potrošač po pravilu ima 14 dana da odustane od ugovora. Za digitalni sadržaj čije je korišćenje počelo važe izuzeci koje propisuje Zakon o zaštiti potrošača.</p>
<h2>Video program</h2><p>Predlog: povraćaj u roku od 14 dana ako nije otvoreno više od prve nedelje programa.</p>
<h2>Online vođenje i treninzi uživo</h2><p>Predlog: otkazuješ do kraja tekućeg meseca, neiskorišćeni termini uživo se prenose ili vraćaju.</p>
<h2>Kako tražiš povraćaj</h2><p>Porukom na kontakt mejl, sa imenom i datumom kupovine. Odgovor stiže u roku od 5 radnih dana.</p>"""),
]


def legal_page(slug, title, lead, body):
    return page(slug, "Pravne informacije", title, lead,
                '<section class="page-body"><div class="wrap"><div class="prose">%s%s</div></div></section>' % (DRAFT, body), cta=False)


MOJ = page(
    "moj-program", "Članski deo · faza 2", "Moj program",
    "Prikaz članskog dela posle prijave. Podaci na ovoj strani su izmišljeni za potrebe demoa.",
    """<section class="page-body"><div class="wrap">
<div class="grid g2">
<div class="panel stack">
<div class="row" style="justify-content:space-between"><h2 style="font-size:1.6rem">Leđa bez straha</h2><span class="chip">Primer podataka</span></div>
<p>Nedelja 3 od 12 · Faza 1: Smirivanje i kontrola</p>
<div class="bar" role="img" aria-label="Urađeno 25 procenata programa"><i></i></div>
<h3 style="margin-top:10px">Današnji trening · 32 minuta</h3>
<ul class="todo" id="todo">
<li><input id="td1" type="checkbox" checked><label for="td1" style="font-weight:400"><b>Disanje u ležećem položaju</b><span>3 minuta</span></label></li>
<li><input id="td2" type="checkbox" checked><label for="td2" style="font-weight:400"><b>Mačka i krava</b><span>2 serije po 8 ponavljanja</span></label></li>
<li><input id="td3" type="checkbox"><label for="td3" style="font-weight:400"><b>Ptica i pas (bird dog)</b><span>3 serije po 6 po strani</span></label></li>
<li><input id="td4" type="checkbox"><label for="td4" style="font-weight:400"><b>Most za gluteus</b><span>3 serije po 10 ponavljanja</span></label></li>
<li><input id="td5" type="checkbox"><label for="td5" style="font-weight:400"><b>Hodanje</b><span>15 minuta laganim tempom</span></label></li>
</ul>
<p class="fine" id="todo-count">2 od 5 urađeno</p>
</div>
<div class="stack">
<div class="panel stack"><h3>Bol po nedeljama (0–10)</h3>
<ol class="painlog" aria-label="Bol po nedeljama: 6, 5, 4"><li><i style="height:60%"></i>N1 · 6</li><li><i style="height:50%"></i>N2 · 5</li><li><i style="height:40%"></i>N3 · 4</li></ol>
<p class="fine">Upisuješ jednom nedeljno. Marta vidi isti grafikon.</p></div>
<div class="panel"><form data-demo="Demo: poruka bi stigla Marti u aplikaciju."><label for="m-poruka">Poruka treneru<textarea id="m-poruka" rows="3" placeholder="Kako je prošao trening?"></textarea></label><button class="btn small" type="submit" style="align-self:flex-start">Pošalji</button><p class="done" hidden></p></form></div>
</div>
</div>
</div></section>""",
    cta=False,
)

# ---------------------------------------------------------------- assemble
home = icons(HOME.replace("{{FILL}}", FILL).replace("{{STORIES}}", story_cards()).replace("{{FAQ}}", faq_html()).replace("{{CTA}}", CTA).replace("{{BLOGCARDS}}", blog_cards()))

views = [home, PROGRAMS_LIST] + [program_page(p) for p in PROGRAMS] + [problem_page(p) for p in PROBLEMS] + \
        [TRENING, O_MENI, REZULTATI, BLOG] + [article_page(a) for a in ARTICLES] + [PROCENA, KONTAKT] + \
        [legal_page(*x) for x in LEGAL] + [MOJ]

HTML = """<!DOCTYPE html>
<html lang="sr-Latn">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Marta Mikić sajt demo</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700;800&family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>%(css)s</style>
</head>
<body>
<div class="demo"><div class="wrap"><b>Demo predlog sajta</b> · MSD Web Studio za Martu Mikić · Cene, iskustva i delovi tekstova su primeri dok ih Marta ne potvrdi. Formulari ništa ne šalju.</div></div>
<header class="nav"><div class="wrap">
<a class="brand" href="#pocetna"><span class="mark"><i></i><i></i><i></i></span><span><b>Marta Mikić</b><span>trening za leđa</span></span></a>
<button class="burger" id="burger" aria-expanded="false" aria-controls="menu">Meni</button>
<nav class="menu" id="menu" aria-label="Glavna navigacija">
<a href="#programi">Programi</a><a href="#diskus-hernija">Diskus hernija</a><a href="#trening">Trening</a><a href="#o-meni">O meni</a><a href="#rezultati">Rezultati</a><a href="#blog">Blog</a><a href="#kontakt">Kontakt</a>
<a class="btn small" href="#procena">Besplatna procena</a>
</nav></div></header>
<main>
%(views)s
</main>
<footer class="site"><div class="wrap">
<div><a class="brand" href="#pocetna"><span class="mark"><i></i><i></i><i></i></span><span><b>Marta Mikić</b><span>trening za leđa</span></span></a><p>Sertifikovani personalni trener.<br>Niš i online.</p><p style="margin-top:14px"><a href="https://www.instagram.com/marta_fit.coach/">Instagram @marta_fit.coach</a></p></div>
<div><h4>Programi</h4><ul><li><a href="#program-video">Leđa bez straha</a></li><li><a href="#program-online">Online vođenje</a></li><li><a href="#program-uzivo">Trening uživo</a></li><li><a href="#trening">Lični i online trening</a></li><li><a href="#moj-program">Moj program (demo)</a></li></ul></div>
<div><h4>Leđa</h4><ul><li><a href="#diskus-hernija">Diskus hernija</a></li><li><a href="#isijas">Išijas</a></li><li><a href="#bol-u-ledjima">Bol od sedenja</a></li><li><a href="#blog">Blog</a></li><li><a href="#vodic">Besplatan vodič</a></li></ul></div>
<div><h4>Informacije</h4><ul><li><a href="#o-meni">O meni</a></li><li><a href="#rezultati">Rezultati</a></li><li><a href="#kontakt">Kontakt</a></li><li><a href="#odricanje">Medicinsko odricanje</a></li><li><a href="#uslovi">Uslovi korišćenja</a></li><li><a href="#privatnost">Privatnost</a></li><li><a href="#povracaj">Povraćaj novca</a></li></ul></div>
</div></footer>
<script>%(js)s</script>
</body>
</html>
""" % dict(css=CSS, views="\n".join(views), js=JS)

with open(OUT, "w", encoding="utf-8") as f:
    f.write(HTML)
print("views:", len(views), "bytes:", len(HTML.encode("utf-8")))

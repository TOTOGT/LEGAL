#!/usr/bin/env python3
"""Generate the LEGAL site pages: landing, study page, shared css/js, and the AI4 Immigration tool page
(from the preserved demonstrator, with only navigation and stale-text edits)."""
import json, sys
from pathlib import Path
OUT = Path(sys.argv[1]); (OUT/"assets").mkdir(parents=True, exist_ok=True)
(OUT/"estudar").mkdir(exist_ok=True); (OUT/"ai4").mkdir(exist_ok=True)
SRC_TOOL = Path(sys.argv[2]).read_text(encoding="utf-8")

# ------------------------------------------------------------------ shared css
CSS = r"""
:root{--brand:#0f4c81;--brand2:#1d6fb5;--onb:#fff;--ink:#14212e;--mut:#55677a;--bg:#f6f8fb;--card:#fff;--line:#dbe3ea;--gold:#b7791f;--goldbg:#fff4d8;--ok:#176a40;--okbg:#e4f4ec}
@media (prefers-color-scheme:dark){:root{--brand:#7db6ec;--brand2:#a9d0f5;--onb:#0b1722;--ink:#eaf0f6;--mut:#a7b6c6;--bg:#0d1620;--card:#14212e;--line:#27384a;--gold:#e5b567;--goldbg:#3a2f14;--ok:#7fd4a6;--okbg:#12301f}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}
h1,h2,h3{font-family:Georgia,'Times New Roman',serif;line-height:1.15;margin:0;letter-spacing:-.01em}
a{color:var(--brand)}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px}
.top{background:var(--card);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20}
.top .wrap{display:flex;align-items:center;gap:16px;flex-wrap:wrap;padding-block:10px}
.logo{font:700 20px Georgia,serif;color:var(--brand);text-decoration:none;display:flex;align-items:center;gap:9px}
.logo i{width:26px;height:26px;border-radius:8px;background:var(--brand);display:inline-block;position:relative}
.logo i:after{content:"";position:absolute;left:7px;top:7px;width:12px;height:12px;border:3px solid var(--onb);border-radius:50%;border-right-color:transparent}
.top nav{display:flex;flex-wrap:wrap;gap:4px 18px;flex:1}
.top nav a{color:var(--mut);text-decoration:none;font:600 14px system-ui;padding:4px 0;border-bottom:2px solid transparent}
.top nav a:hover,.top nav a[aria-current=page]{color:var(--brand);border-bottom-color:var(--brand)}
.lang{display:flex}.lang button{font:600 13px system-ui;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:5px 11px;cursor:pointer}
.lang button:first-child{border-radius:6px 0 0 6px}.lang button:last-child{border-radius:0 6px 6px 0;margin-left:-1px}
.lang button[aria-pressed=true]{background:var(--brand);color:var(--onb);border-color:var(--brand)}
.hero{padding-block:64px 44px}
.hero h1{font-size:clamp(34px,6vw,60px);max-width:16ch}
.hero .sub{font-size:clamp(19px,2.6vw,24px);color:var(--mut);max-width:34ch;margin:18px 0 8px}
.hero .small{color:var(--mut);max-width:60ch;margin:6px 0 0;font-size:16px}
.hero .visa{font-size:14px;color:var(--mut);max-width:64ch;margin:18px 0 0;border-left:3px solid var(--line);padding-left:12px}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
.btn{display:inline-block;font:600 16px system-ui;text-decoration:none;padding:12px 20px;border-radius:9px;background:var(--brand);color:var(--onb);border:1px solid var(--brand)}
.btn.alt{background:transparent;color:var(--brand)}
.steps{list-style:none;counter-reset:st;margin:22px 0 0;padding:0;display:grid;gap:14px;max-width:760px}
.steps>li{counter-increment:st;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px 14px 64px;position:relative}
.steps>li:before{content:counter(st);position:absolute;left:16px;top:16px;width:34px;height:34px;border-radius:50%;background:var(--brand);color:var(--onb);display:grid;place-items:center;font:700 16px system-ui}
.steps h3{font-size:20px;margin-bottom:4px}.steps p{margin:6px 0}
.grid4{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:16px}
.grid4>div{margin:0}.grid4 .free{display:block;font:400 15px/1.5 system-ui}.grid4 .free b{font-weight:700}
.paid{background:var(--goldbg);border:1px solid var(--gold);border-radius:9px;padding:10px 14px;font-size:15px}
.path{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;padding:6px 0 40px;counter-reset:p}
.path a{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;text-decoration:none;color:var(--ink)}
.path a:before{counter-increment:p;content:counter(p);display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;background:var(--brand);color:var(--onb);font:700 13px system-ui;margin-bottom:8px}
.path b{display:block;font:700 17px Georgia,serif}.path span{color:var(--mut);font-size:15px}
section.blk{padding:46px 0;border-top:1px solid var(--line)}
.kick{font:700 12px system-ui;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);margin-bottom:10px}
section.blk h2{font-size:clamp(26px,4vw,38px)}
section.blk p{max-width:62ch}
.free{display:inline-block;background:var(--okbg);color:var(--ok);border:1px solid var(--ok);border-radius:10px;padding:10px 16px;font:700 17px system-ui;margin:12px 0 6px}
.note{color:var(--mut);font-size:15px}
.fern{display:grid;grid-template-columns:auto 1fr;gap:22px;align-items:start;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:24px;margin-top:18px}
.avatar{width:96px;height:96px;border-radius:50%;background:var(--brand);color:var(--onb);display:grid;place-items:center;font:700 38px Georgia,serif;overflow:hidden}
.avatar img{width:100%;height:100%;object-fit:cover}
.fern h3{font-size:24px}.fern .role{color:var(--gold);font:600 14px system-ui;margin:4px 0 10px}
.card3{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}.card3 b{display:block;font:700 17px Georgia,serif;margin-bottom:6px}.card3 span{color:var(--mut);font-size:15px}
.path>.card3:before{display:none}
.sep{background:var(--goldbg);border:1px solid var(--gold);border-radius:10px;padding:10px 14px;font-size:15px;margin:14px 0 0;max-width:62ch}
ul.clean{padding-left:20px;max-width:62ch}ul.clean li{margin:6px 0}
footer{border-top:1px solid var(--line);padding:26px 0 44px;color:var(--mut);font-size:14px}
:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
@media (max-width:620px){.fern{grid-template-columns:1fr}.hero{padding-top:40px}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""
(OUT/"assets/legal.css").write_text(CSS.strip()+"\n", encoding="utf-8")

# ------------------------------------------------------------------ shared js (i18n)
COMMON = {
 "pt": {"nav_home":"Início","nav_ai4":"AI4 Immigration","nav_study":"Estudar com IA","nav_fern":"Fernanda",
        "foot":"LEGAL é um projeto da G6 LLC (Pablo Nogueira Grossi). AI4 © 2026 G6 LLC. Todos os direitos reservados.",
        "foot2":"Informação geral; não é aconselhamento jurídico."},
 "en": {"nav_home":"Home","nav_ai4":"AI4 Immigration","nav_study":"Study with AI","nav_fern":"Fernanda",
        "foot":"LEGAL is a G6 LLC project (Pablo Nogueira Grossi). AI4 © 2026 G6 LLC. All rights reserved.",
        "foot2":"General information; not legal advice."}}
JS = r"""
(function(){
var KEY="legal.lang",C=%s,D=window.LEGAL_I18N||{pt:{},en:{}};
function get(){var q=/[?&]lang=(pt|en)/.exec(location.search);if(q)return q[1];try{var s=localStorage.getItem(KEY);if(s==="pt"||s==="en")return s}catch(e){}return"pt"}
function apply(l){
  try{localStorage.setItem(KEY,l)}catch(e){}
  document.documentElement.lang=l==="pt"?"pt-BR":"en";
  var t=Object.assign({},C[l],D[l]||{});
  document.querySelectorAll("[data-i]").forEach(function(e){var v=t[e.getAttribute("data-i")];if(v!==undefined)e.textContent=v});
  document.querySelectorAll("[data-h]").forEach(function(e){var v=t[e.getAttribute("data-h")];if(v!==undefined)e.innerHTML=v});
  if(t.title)document.title=t.title;
  document.querySelectorAll(".lang button").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.l===l)});
}
document.querySelectorAll(".lang button").forEach(function(b){b.addEventListener("click",function(){apply(b.dataset.l)})});
apply(get());
})();
""" % json.dumps(COMMON, ensure_ascii=False)
(OUT/"assets/legal.js").write_text(JS.strip()+"\n", encoding="utf-8")

def header(depth, current):
    p = "../"*depth
    def a(href, key, name):
        cur = ' aria-current="page"' if current == name else ""
        return f'<a href="{p}{href}"{cur} data-i="{key}"></a>'
    return f'''<header class="top"><div class="wrap">
  <a class="logo" href="{p}"><i></i>LEGAL</a>
  <nav aria-label="LEGAL">{a("", "nav_home", "home")}{a("ai4/", "nav_ai4", "ai4")}{a("estudar/", "nav_study", "study")}{a("fernanda/", "nav_fern", "fern")}</nav>
  <div class="lang" role="group" aria-label="Idioma / Language"><button data-l="pt" aria-pressed="true">PT</button><button data-l="en" aria-pressed="false">EN</button></div>
</div></header>'''

def footer():
    return '<footer><div class="wrap"><div data-i="foot"></div><div data-i="foot2"></div></div></footer>'

def page(title, depth, current, i18n, body, robots="index,follow"):
    p = "../"*depth
    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="{robots}">
<title>{title}</title>
<link rel="stylesheet" href="{p}assets/legal.css"></head><body>
{header(depth, current)}
<main>
{body}
</main>
{footer()}
<script>window.LEGAL_I18N={json.dumps(i18n, ensure_ascii=False)};</script>
<script src="{p}assets/legal.js"></script>
</body></html>
'''

VISA_URL = "https://travel.state.gov/content/travel/en/us-visas/study/student-visa.html"

# ------------------------------------------------------------------ landing
SCHOOL_URL = "https://studyinthestates.dhs.gov/school-search"
LAND = {
 "pt": {
  "title":"LEGAL · Quero estudar nos Estados Unidos. Por onde começo?",
  "h":"Quer estudar nos Estados Unidos?",
  "sub":"Você escolhe o que estudar. Nós queremos ajudar você a entender o caminho.",
  "small":"Estudantes podem seguir qualquer área de estudo na instituição que escolherem.",
  "visa":f'Muitos estudantes internacionais precisam de um visto de estudante, mas existem exceções oficiais. A fonte oficial é o <a href="{VISA_URL}" rel="noopener">Departamento de Estado dos EUA</a>.',
  "cta1":"Ver o caminho, passo a passo","cta2":"Buscar escolas autorizadas",
  "h_j":"Quero estudar nos Estados Unidos. Por onde começo?",
  "s1":"Escolha o que deseja estudar","s1t":"Inglês, matemática, direito, tecnologia, administração, artes ou qualquer outra área de interesse. Você escolhe seu caminho.",
  "s2":"Encontre uma instituição de ensino","s2t":"Pesquise escolas, universidades e programas autorizados a receber estudantes internacionais.",
  "school":"Busca oficial de escolas (DHS, Study in the States)",
  "s3":"Entre em contato com a instituição","s3t":"Converse com o departamento de admissões internacionais. Informe-se sobre requisitos, prazos, mensalidades, bolsas, documentação e comprovação financeira.",
  "s4":"Solicite sua admissão","s4t":"Após a aceitação, a escola autorizada emite o formulário I-20 para os programas F-1 ou M-1. Em intercâmbios J-1, o patrocinador do programa emite o DS-2019.",
  "s5":"Prepare seu pedido de visto","s5t":"Verifique as taxas aplicáveis, organize seus documentos, preencha o DS-160 e siga as orientações do consulado americano. A ordem e os detalhes podem variar conforme o consulado.",
  "s6":"Conheça o AI4 Immigration","s6t":"Nossa ferramenta de preparação está disponível gratuitamente neste momento. A demonstração usa somente dados fictícios: não digite dados reais.",
  "open_ai4":"Abrir o AI4 Immigration",
  "s7":"Aprenda com inteligência artificial","s7t":"Explore maneiras de usar modelos de linguagem como parceiros de estudo, qualquer que seja a sua área de formação.",
  "more":"Saiba mais",
  "fees":"Taxas de governos e de instituições são separadas e não são cobradas por nós.",
  "k_free":"Gratuito e pago, separados","h_free":"O que é gratuito e o que é serviço profissional",
  "f1":"AI4 Immigration","f1t":"Gratuito neste momento. Não cobramos nada pelo uso.",
  "f2":"Estudo com IA","f2t":"Participação gratuita na nossa iniciativa. Provedores de IA de terceiros podem ter cobranças próprias.",
  "f3":"Materiais publicados do Pablo","f3t":"Gratuitos para ler online.",
  "f4":"Serviços profissionais","f4t":"Consultoria pessoal do Pablo e atendimento jurídico da Dra. Fernanda são contratados e cobrados de forma independente.",
  "k_fern":"Prática profissional independente","h_fern":"Fernanda Nogueira Grossi Maia",
  "role":"Advogada · Belo Horizonte · Minas Gerais · Brasil",
  "t_fern":"Atendimento jurídico claro e responsável para pessoas e famílias, com explicação de cada etapa.",
  "sep":"A Dra. Fernanda tem prática profissional própria. Consultas e honorários são tratados diretamente com ela, separadamente do AI4 Immigration e do estudo com IA.",
  "profile":"Ver o perfil profissional"},
 "en": {
  "title":"LEGAL · I want to study in the United States. Where do I start?",
  "h":"Want to study in the United States?",
  "sub":"You choose what to study. We want to help you understand the path.",
  "small":"Students may pursue any field of study at their chosen institution.",
  "visa":f'Many international students need a student visa, but official exceptions exist. The official source is the <a href="{VISA_URL}" rel="noopener">US Department of State</a>.',
  "cta1":"See the path, step by step","cta2":"Search authorised schools",
  "h_j":"I want to study in the United States. Where do I start?",
  "s1":"Choose what you want to study","s1t":"English, mathematics, law, technology, business, the arts or any other field of interest. You choose your path.",
  "s2":"Find an educational institution","s2t":"Search for schools, universities and programmes authorised to enrol international students.",
  "school":"Official school search (DHS, Study in the States)",
  "s3":"Contact the institution","s3t":"Talk to the international admissions office. Ask about requirements, deadlines, tuition, scholarships, documents and proof of funds.",
  "s4":"Apply for admission","s4t":"After acceptance, the authorised school issues Form I-20 for F-1 or M-1 programmes. In J-1 exchanges, the programme sponsor issues the DS-2019.",
  "s5":"Prepare your visa application","s5t":"Check the applicable fees, organise your documents, complete the DS-160 and follow the US consulate's instructions. Order and details can vary by consulate.",
  "s6":"Meet AI4 Immigration","s6t":"Our preparation tool is free at this point. The demonstration uses fictitious data only: do not type real data.",
  "open_ai4":"Open AI4 Immigration",
  "s7":"Learn with artificial intelligence","s7t":"Explore ways to use language models as study partners, whatever your field of study.",
  "more":"Learn more",
  "fees":"Government and institutional fees are separate and are not charged by us.",
  "k_free":"Free and paid, kept apart","h_free":"What is free and what is professional service",
  "f1":"AI4 Immigration","f1t":"Free at this point. We charge nothing for its use.",
  "f2":"Study with AI","f2t":"Free participation in our initiative. Third-party AI providers may have their own charges.",
  "f3":"Pablo's published materials","f3t":"Free to read online.",
  "f4":"Professional services","f4t":"Pablo's personal consulting and Dr. Fernanda's legal services are independently contracted and charged.",
  "k_fern":"Independent professional practice","h_fern":"Fernanda Nogueira Grossi Maia",
  "role":"Lawyer · Belo Horizonte · Minas Gerais · Brazil",
  "t_fern":"Clear, responsible legal help for individuals and families, with each step explained.",
  "sep":"Dr. Fernanda has her own professional practice. Consultations and fees are handled directly with her, separately from AI4 Immigration and from the AI study.",
  "profile":"View the professional profile"}}

LAND_BODY = f'''<div class="wrap hero">
  <h1 data-i="h"></h1>
  <p class="sub" data-i="sub"></p>
  <p class="small" data-i="small"></p>
  <div class="btns"><a class="btn" href="#caminho" data-i="cta1"></a><a class="btn alt" href="{SCHOOL_URL}" rel="noopener" data-i="cta2"></a></div>
  <p class="visa" data-h="visa"></p>
</div>
<section class="blk" id="caminho"><div class="wrap">
  <h2 data-i="h_j"></h2>
  <ol class="steps">
    <li><h3 data-i="s1"></h3><p data-i="s1t"></p></li>
    <li><h3 data-i="s2"></h3><p data-i="s2t"></p><p><a class="btn" href="{SCHOOL_URL}" rel="noopener" data-i="school"></a></p></li>
    <li><h3 data-i="s3"></h3><p data-i="s3t"></p></li>
    <li><h3 data-i="s4"></h3><p data-i="s4t"></p></li>
    <li><h3 data-i="s5"></h3><p data-i="s5t"></p><p class="note" data-i="fees"></p></li>
    <li id="ai4"><h3 data-i="s6"></h3><p data-i="s6t"></p><p><a class="btn alt" href="ai4/" data-i="open_ai4"></a></p></li>
    <li id="estudar"><h3 data-i="s7"></h3><p data-i="s7t"></p><p><a class="btn alt" href="estudar/" data-i="more"></a></p></li>
  </ol>
</div></section>
<section class="blk"><div class="wrap">
  <div class="kick" data-i="k_free"></div><h2 data-i="h_free"></h2>
  <div class="grid4">
    <div class="free"><b data-i="f1"></b><br><span data-i="f1t"></span></div>
    <div class="free"><b data-i="f2"></b><br><span data-i="f2t"></span></div>
    <div class="free"><b data-i="f3"></b><br><span data-i="f3t"></span></div>
    <div class="paid"><b data-i="f4"></b><br><span data-i="f4t"></span></div>
  </div>
</div></section>
<section class="blk" id="fernanda"><div class="wrap">
  <div class="kick" data-i="k_fern"></div>
  <div class="fern">
    <div class="avatar" id="av" aria-hidden="true">F</div>
    <div><h3 data-i="h_fern"></h3><div class="role" data-i="role"></div>
      <p data-i="t_fern"></p>
      <div class="btns" style="margin-top:12px"><a class="btn alt" href="fernanda/" data-i="profile"></a></div>
      <div class="sep" data-i="sep"></div></div>
  </div>
</div></section>
<script>
/* A photograph appears here automatically when assets/fernanda.jpg is added to the site. */
(function(){{var im=new Image();im.alt="";im.onload=function(){{var a=document.getElementById("av");a.textContent="";a.appendChild(im)}};im.src="assets/fernanda.jpg"}})();
</script>'''
(OUT/"index.html").write_text(page(LAND["pt"]["title"], 0, "home", LAND, LAND_BODY), encoding="utf-8")

# ------------------------------------------------------------------ study page
STUDY = {
 "pt": {
  "title": "Estude com Inteligência Artificial · LEGAL",
  "h": "Estude com Inteligência Artificial",
  "sub": "Você escolhe o que quer aprender.",
  "t1": "A inteligência artificial pode ser sua parceira de estudos, ajudando você a compreender conceitos, explorar ideias, desenvolver projetos e aprender no seu próprio ritmo.",
  "t2": "Queremos tornar essa oportunidade acessível também a estudantes que não podem pagar por orientação profissional individual.",
  "h_three": "Três coisas distintas",
  "o1": "AI4 Immigration",
  "o1t": "Gratuito para usar neste momento. Taxas de governos e de instituições são separadas.",
  "o2": "Estudo colaborativo com IA",
  "o2t": "Participação gratuita na nossa iniciativa. Provedores de IA de terceiros podem ter cobranças próprias.",
  "o3": "Serviços profissionais",
  "o3t": "A consultoria pessoal do Pablo e o atendimento jurídico da Dra. Fernanda são contratados e cobrados de forma independente.",
  "h_how": "Como participar",
  "how": "Para saber como participar da iniciativa, escreva para a G6 LLC, pelo site da empresa ou por e-mail:",
  "site": "Site da G6 LLC",
  "h_clear": "Para esclarecer",
  "c1": "É colaboração educacional e de pesquisa com IA. Não é um curso com credencial.",
  "c2": "Participar não concede visto, admissão em instituição de ensino nem status migratório. Isso depende do seu plano de estudos e dos órgãos oficiais.",
  "c3": "Não é serviço jurídico e não cria relação advogado-cliente. A Dra. Fernanda Nogueira Grossi Maia tem prática profissional própria, tratada diretamente com ela.",
  "c4": "A participação na iniciativa não inclui instrução, disponibilidade ou mentoria pessoal do Pablo. Isso, quando existir, é serviço profissional à parte.",
  "c5": "Os materiais publicados do Pablo estão disponíveis gratuitamente online, para ler e estudar. O que é pago é o tempo pessoal dele, não o acesso aos materiais."
 },
 "en": {
  "title": "Study with Artificial Intelligence · LEGAL",
  "h": "Study with Artificial Intelligence",
  "sub": "You choose what you want to learn.",
  "t1": "Artificial intelligence can be your study partner, helping you understand concepts, explore ideas, develop projects and learn at your own pace.",
  "t2": "We want this opportunity to be accessible also to students who cannot pay for individual professional guidance.",
  "h_three": "Three distinct things",
  "o1": "AI4 Immigration",
  "o1t": "Free to use at this point. Government and institutional fees are separate.",
  "o2": "AI-assisted collaborative study",
  "o2t": "Free participation in our initiative. Third-party AI providers may have their own charges.",
  "o3": "Professional services",
  "o3t": "Pablo's personal consulting and Dr. Fernanda's legal services are independently contracted and charged.",
  "h_how": "How to take part",
  "how": "To find out how to take part in the initiative, write to G6 LLC, through the company site or by email:",
  "site": "G6 LLC site",
  "h_clear": "To be clear",
  "c1": "This is educational and research collaboration with AI. It is not a credentialed course.",
  "c2": "Taking part does not grant a visa, admission to an educational institution or immigration status. Those depend on your study plans and the official bodies.",
  "c3": "It is not legal service and creates no lawyer-client relationship. Dr. Fernanda Nogueira Grossi Maia has her own professional practice, handled directly with her.",
  "c4": "Taking part in the initiative does not include Pablo's personal instruction, availability or mentorship. That, where it exists, is a separate professional service.",
  "c5": "Pablo's published materials are free to read and study online. What is paid is his personal time, not access to the materials."
 }
}
STUDY_BODY = '''<div class="wrap hero">
  <div class="kick" data-i="h"></div>
  <h1 data-i="sub"></h1>
  <p class="sub" data-i="t1"></p>
  <p class="small" data-i="t2"></p>
</div>
<section class="blk"><div class="wrap">
  <h2 data-i="h_three"></h2>
  <div class="path" style="padding-top:18px">
    <div class="card3"><b data-i="o1"></b><span data-i="o1t"></span></div>
    <div class="card3"><b data-i="o2"></b><span data-i="o2t"></span></div>
    <div class="card3"><b data-i="o3"></b><span data-i="o3t"></span></div>
  </div>
</div></section>
<section class="blk"><div class="wrap">
  <h2 data-i="h_how"></h2><p data-i="how"></p>
  <div class="btns"><a class="btn" href="https://g6llc.github.io/" rel="noopener" data-i="site"></a><a class="btn alt" href="mailto:g6llc@proton.me">g6llc@proton.me</a></div>
</div></section>
<section class="blk"><div class="wrap">
  <h2 data-i="h_clear"></h2>
  <ul class="clean"><li data-i="c1"></li><li data-i="c2"></li><li data-i="c3"></li><li data-i="c4"></li><li data-i="c5"></li></ul>
</div></section>'''
(OUT/"estudar/index.html").write_text(page(STUDY["pt"]["title"], 1, "study", STUDY, STUDY_BODY), encoding="utf-8")

# ------------------------------------------------------------------ tool page (preserved demonstrator)
s = SRC_TOOL
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
rep("<title>AI4 Immigration · Demonstração</title>", "<title>AI4 Immigration · Demonstração · LEGAL</title>")
rep('<div class="banner" id="banner">', '<div class="banner" id="banner" style="position:relative">')
rep('<a class="logo" href="#/" id="logo">', '<a class="back" href="../" style="font:600 13px system-ui;color:var(--brand);text-decoration:none;margin-right:6px">&larr; LEGAL</a><a class="logo" href="#/" id="logo">')
rep('<span class="chip">Demonstração · Brasil</span>', '<span class="chip">Demonstração · Brasil · Gratuito neste momento</span>')
rep("A planilha em inglês é só um apoio.", "A planilha em inglês é só um apoio.") if False else None
# free note directly under the home lead
marker = "'<p class=\"lead\">A AI4 faz perguntas uma de cada vez"
assert s.count(marker) == 1
i = s.index(marker); j = s.index("</p>' +", i) + len("</p>' +")
s = s[:j] + "\n      '<p class=\"note\"><b>Sem cobrança pelo uso, neste momento.</b> Taxas de governos e de instituições são separadas e não são cobradas por nós.</p>' +" + s[j:]
# stale draft-profile wording about Fernanda
rep('PERFIL EM RASCUNHO · SUJEITO À APROVAÇÃO DELA', 'PERFIL APROVADO POR ELA · VEJA A <a href="../fernanda/" style="color:inherit">PÁGINA DEDICADA</a>')
rep('Áreas de atuação, número da OAB, formação e experiência: <b>a serem informados e aprovados por ela</b>. Esta página não inventa credenciais.',
    'Áreas de atuação, formação e demais informações estão na <a href="../fernanda/">página dedicada dela</a>, como ela aprovou. Esta página não inventa credenciais.')
rep('Contato de atendimento: a ser informado e confirmado pela Dra. Fernanda antes de qualquer divulgação.', 'Contato de atendimento: na página dedicada da Dra. Fernanda.')
(OUT/"ai4/index.html").write_text(s, encoding="utf-8")
print("generated", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()))

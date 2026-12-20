(function(){
var KEY="legal.lang",C={"pt": {"nav_home": "Início", "nav_ai4": "AI4 Immigration", "nav_study": "Estudar com IA", "nav_fern": "Fernanda", "foot": "LEGAL é um projeto da G6 LLC (Pablo Nogueira Grossi). AI4 © 2026 G6 LLC. Todos os direitos reservados.", "foot2": "Informação geral; não é aconselhamento jurídico."}, "en": {"nav_home": "Home", "nav_ai4": "AI4 Immigration", "nav_study": "Study with AI", "nav_fern": "Fernanda", "foot": "LEGAL is a G6 LLC project (Pablo Nogueira Grossi). AI4 © 2026 G6 LLC. All rights reserved.", "foot2": "General information; not legal advice."}},D=window.LEGAL_I18N||{pt:{},en:{}};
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

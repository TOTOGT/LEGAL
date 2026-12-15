/* AI4 Legal core: shared default config, loader and the AI4 Immigration date rules. No network except fetching ./config.json. */
(function(){
var KEY="ai4.legal.preview.v1";
var DEFAULT={
  name:"Fernanda Nogueira Grossi Maia",
  oab:"", credentials:{pt:"",en:""},
  bio:{pt:"",en:""},
  areas:[
    {pt:["Área de atuação","Descrição curta, escrita por ela."],en:["Practice area","Short description, written by her."]},
    {pt:["Área de atuação","Descrição curta, escrita por ela."],en:["Practice area","Short description, written by her."]},
    {pt:["Área de atuação","Descrição curta, escrita por ela."],en:["Practice area","Short description, written by her."]}],
  languages:["Português"],
  availability:{pt:"A confirmar.",en:"To confirm."},
  formats:{pt:"Presencial, vídeo ou telefone (a confirmar).",en:"In person, video or phone (to confirm)."},
  whatsapp:"",email:"",phone:"",instagram:"",linkedin:"",address:"",privacyPolicyUrl:""
};
var PRICE=/R\$|\breais\b|\bBRL\b|\d\s*%|honor[aá]rios?\s*(de|:)|\bUS\$|\$\s*\d|\bcobro\b|\bpre[cç]o\b.*\d/i;
function clone(o){return JSON.parse(JSON.stringify(o))}
function merge(base,over){var o=clone(base);for(var k in over){if(over[k]!==undefined&&over[k]!==null)o[k]=over[k]}return o}
function preview(){try{var s=localStorage.getItem(KEY);return s?JSON.parse(s):null}catch(e){return null}}
function setPreview(c){try{localStorage.setItem(KEY,JSON.stringify(c));return true}catch(e){return false}}
function clearPreview(){try{localStorage.removeItem(KEY)}catch(e){}}
function load(usePreview){
  return fetch("config.json",{cache:"no-store"}).then(function(r){return r.ok?r.json():{}}).catch(function(){return {}})
   .then(function(j){var c=merge(DEFAULT,j);var p=usePreview?preview():null;return p?merge(c,p):c});
}
/* ---- AI4 Immigration date rules (ported from prototype schemas i751.json / i829.json; informational only) ---- */
function parse(s){var m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(s||"");if(!m)return null;var d=new Date(Date.UTC(+m[1],+m[2]-1,+m[3]));return d.getUTCMonth()===+m[2]-1?d:null}
function fmt(d){return d.toISOString().slice(0,10)}
function addDays(d,n){return new Date(d.getTime()+n*86400000)}
function anniversary(d,y){var t=new Date(Date.UTC(d.getUTCFullYear()+y,d.getUTCMonth(),d.getUTCDate()));
  if(t.getUTCMonth()!==d.getUTCMonth())t=new Date(Date.UTC(d.getUTCFullYear()+y,d.getUTCMonth(),28)); /* Feb 29 -> Feb 28 placeholder, flagged */
  return t}
function windows(kind,dateStr,todayStr){
  var d=parse(dateStr),t=parse(todayStr);if(!d||!t)return null;
  var ref,note="";
  if(kind==="i751"){ref=d}
  else if(kind==="i829"){ref=anniversary(d,2);if(d.getUTCMonth()===1&&d.getUTCDate()===29)note="feb29"}
  else return null;
  var opens=addDays(ref,-90);
  return {kind:kind,opens:fmt(opens),ref:fmt(ref),daysToOpen:Math.round((opens-t)/86400000),daysToRef:Math.round((ref-t)/86400000),note:note};
}
window.AI4={DEFAULT:DEFAULT,KEY:KEY,PRICE:PRICE,clone:clone,merge:merge,preview:preview,setPreview:setPreview,clearPreview:clearPreview,load:load,windows:windows};
})();

// Run: node tests/test.js  (no dependencies)
global.window={};global.localStorage={};require("../ai4-core.js");
const A=window.AI4,fs=require("fs");let n=0,f=0;
function ok(c,m){n++;if(!c){f++;console.log("FAIL",m)}}
// date rules (ported from the AI4 Immigration prototype; independent hand-computed expectations)
let w=A.windows("i751","2027-03-10","2026-12-15");ok(w.opens==="2026-12-10"&&w.ref==="2027-03-10"&&w.daysToRef===85,"i751");
w=A.windows("i829","2024-06-01","2026-12-15");ok(w.ref==="2026-06-01"&&w.opens==="2026-03-03","i829 anniversary");
w=A.windows("i829","2024-02-29","2026-12-15");ok(w.ref==="2026-02-28"&&w.note==="feb29","feb29 flagged");
ok(A.windows("i751","2027-02-30","2026-12-15")===null,"invalid date rejected");
ok(A.windows("ar11","2026-01-01","2026-01-02")===null,"AR-11 rule intentionally not ported (unverified)");
// fee guard
["Consulta R$ 300","honorários de 20%","cobro US$ 50","preço 100"].forEach(s=>ok(A.PRICE.test(s),"blocks: "+s));
["Atendimento por vídeo","Seg a sex, 9h às 17h"].forEach(s=>ok(!A.PRICE.test(s),"allows: "+s));
// no price/fee field in the config schema; fee sentence fixed in the page
const html=fs.readFileSync("index.html","utf8");
ok(html.includes("Os honorários advocatícios e as condições de atendimento são tratados diretamente com a Dra. Fernanda Nogueira Grossi Maia."),"fee sentence");
ok(/RX\.fee\.test\(u\)\)return say\(t\.r_fee\)/.test(html),"fee check precedes every other reply");
ok(!/stripe|checkout|mercadopago|pagseguro|\bpix\b|paypal|commission|comiss[aã]o/i.test(html),"no payment/commission code");
ok(/<meta name="robots" content="index,follow">/.test(html)&&!/noindex/.test(html.replace(/<!--[\s\S]*?-->/g,"")),"approved public page is indexable (approved 2026-12-19); private tools keep noindex in the private repository");
ok(/Falar pelo WhatsApp/.test(html)&&/Falar pelo Telegram/.test(html),"contact buttons: WhatsApp and Telegram");
ok(!/t\.phn|href="tel:/.test(html),"phone number is not displayed as text and has no tel: link");
const m=html.match(/function isBR\(u\)\{[^\n]*\}/)[0];const isBR=eval("("+m.replace("function isBR","function")+")");
ok(isBR("Quero imigrar para o Brasil"),"BR yes");ok(!isBR("Quero imigrar para os Estados Unidos"),"US not BR");ok(!isBR("Preciso de visto para os EUA"),"US visa not BR");
// config must not contain litigation data, client names, case numbers or an unverified OAB number
const cfg=JSON.stringify(JSON.parse(fs.readFileSync("config.json","utf8")));
ok(!/\d{7}-\d{2}\.\d{4}\.\d\.\d{2}/.test(cfg)&&!/REsp/i.test(cfg),"no case numbers in config");
ok(JSON.parse(cfg).oab===undefined,"OAB not pre-filled");
// catalogue honesty
const v=JSON.parse(fs.readFileSync("catalogue/visa-categories.json","utf8"));ok(v.services.every(s=>s.verified===false),"catalogue marked unverified");
const s=JSON.parse(fs.readFileSync("reference-library/SOURCES.json","utf8"));ok(s.sources.every(x=>x.content_hash===null),"no fabricated hashes");
console.log(n+" checks, "+f+" failed");process.exit(f?1:0);

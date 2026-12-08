(function(){
"use strict";
// Conversa com a Marta Siqueira e recomendação de serviços do PMO (estação Aula ao vivo, Etapa 1)
var raiz=document.querySelector("[data-marta]");if(!raiz)return;
var API=raiz.getAttribute("data-api")||"";
var PROF=/[?&]professor\b/.test(location.search);
var CHAVE="";try{CHAVE=localStorage.getItem("vmo:painel.chave")||""}catch(e){}
var EST={marta:false,servicos:false,etapa3:false,lido:false,falhou:false};
window.VMO_ESTADO=EST;
function lerEstado(){
 if(!API)return;
 fetch(API+(API.indexOf("?")<0?"?":"&")+"acao=estado").then(function(r){return r.json()}).then(function(o){
  if(!o||!o.ok)throw 0;var mud=!EST.lido||o.marta!==EST.marta||o.servicos!==EST.servicos||o.etapa3!==EST.etapa3;
  EST.marta=!!o.marta;EST.servicos=!!o.servicos;EST.etapa3=!!o.etapa3;EST.lido=true;EST.falhou=false;
  if(mud){desenhar(false);document.dispatchEvent(new CustomEvent("vmo-estado"))}
 }).catch(function(){if(!EST.falhou){EST.falhou=true;document.dispatchEvent(new CustomEvent("vmo-estado"))}});
}
function martaAberta(){return PROF||EST.marta}
function servicosAbertos(){return PROF||EST.servicos}
var pag=document.querySelector("[data-av]")||document;
function campo(k){return pag.querySelector('[data-k="'+k+'"]')}
function val(k){var c=campo(k);return c?String(c.value||"").trim():""}
function gravar(k,v){var c=campo(k);if(!c)return;c.value=v;c.dispatchEvent(new Event("input",{bubbles:true}))}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function hora(){return new Date().toLocaleTimeString("pt-BR",{hour:"2-digit",minute:"2-digit"})}
function chamar(d){if(PROF&&CHAVE)d.chave=CHAVE;return fetch(API,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify(d)}).then(function(r){return r.json()})}
var ABERTURA="Boa noite. Sou a Marta Siqueira, presidente da Rota Azul. Vocês são a equipe do novo Escritório de Gestão de Valor. O que precisam saber de mim?";
var lista=raiz.querySelector("[data-marta-lista]"),form=raiz.querySelector("[data-marta-form]"),txt=form.querySelector("textarea"),bt=form.querySelector("button"),chips=raiz.querySelector("[data-marta-chips]"),st=raiz.querySelector("[data-marta-status]");
function hist(){try{return JSON.parse(val("av.marta")||"[]")||[]}catch(e){return[]}}
function balao(m){
 var de=m.de==="marta";
 return'<div class="zap__msg zap__msg--'+(de?"mentor":"pessoa")+'"><p>'+esc(m.texto).replace(/\n+/g,"</p><p>")+'</p><div class="zap__meta"><span>'+esc(m.h||"")+'</span>'+(de?"":'<span class="zap__visto">✓✓</span>')+'</div></div>';
}
function desenhar(esperando){
 var h=hist();
 lista.innerHTML=balao({de:"marta",texto:ABERTURA,h:""})+h.map(balao).join("")+
  (esperando?'<div class="zap__msg zap__msg--mentor zap__digitando"><span></span><span></span><span></span></div>':"")+
  (API&&martaAberta()?"":'<div class="zap__aviso">A conversa com a Marta abre quando o professor liberar.</div>');
 txt.disabled=!(API&&martaAberta());bt.disabled=ocupado||!(API&&martaAberta());
 lista.scrollTop=lista.scrollHeight;
}
var ocupado=false;
function enviar(t){
 t=String(t||"").trim();if(!t||ocupado)return;
 if(!API||!martaAberta()){desenhar(false);return}
 var h=hist();h.push({de:"grupo",texto:t,h:hora()});gravar("av.marta",JSON.stringify(h));
 txt.value="";ocupado=true;bt.disabled=true;st.textContent="digitando...";desenhar(true);
 chamar({acao:"marta",sala:val("av.sala"),integrantes:val("av.integrantes"),mensagens:h.slice(-24)}).then(function(r){
  if(!r||!r.ok)throw new Error((r&&r.erro)||"sem resposta");
  var h2=hist();h2.push({de:"marta",texto:r.texto,h:hora()});gravar("av.marta",JSON.stringify(h2));
 }).catch(function(e){
  var h2=hist();h2.push({de:"marta",texto:"(A mensagem não chegou: "+e.message+" Tente de novo.)",h:hora(),erro:1});gravar("av.marta",JSON.stringify(h2));
 }).then(function(){ocupado=false;bt.disabled=false;st.textContent="on-line · presidente da Rota Azul";desenhar(false)});
}
form.addEventListener("submit",function(ev){ev.preventDefault();enviar(txt.value)});
txt.addEventListener("keydown",function(ev){if(ev.key==="Enter"&&!ev.shiftKey){ev.preventDefault();enviar(txt.value)}});
txt.addEventListener("input",function(){txt.style.height="auto";txt.style.height=Math.min(txt.scrollHeight,140)+"px"});
chips.addEventListener("click",function(ev){var b=ev.target.closest("[data-chip]");if(b)enviar(b.getAttribute("data-chip"))});
raiz.querySelector("[data-marta-limpar]").addEventListener("click",function(){if(confirm("Apagar a conversa desta página? A Marta recomeça do zero."))gravar("av.marta","[]"),desenhar(false)});

// ---------- recomendação de serviços ----------
var sv=document.querySelector("[data-sv]");
function desenharSv(){
 if(!sv)return;var box=sv.querySelector("[data-sv-res]"),o=null;
 try{o=JSON.parse(val("av.recom")||"null")}catch(e){}
 if(!o||!o.recomendacoes){box.innerHTML="";return}
 var si=o.sintese||null;
 box.innerHTML=(si?'<div class="sv-sint"><b>O que a IA entendeu do grupo</b>'+(si.trabalho?'<p><i>Trabalho:</i> '+esc(si.trabalho)+'</p>':"")+(si.dores?'<p><i>Dores:</i> '+esc(si.dores)+'</p>':"")+(si.ganhos?'<p><i>Ganhos:</i> '+esc(si.ganhos)+'</p>':"")+'</div>':"")+'<div class="sv-recs">'+o.recomendacoes.map(function(x,i){
  return'<div class="sv-rec"><span class="sv-rec__n">'+(i+1)+'</span><div><b>'+esc(x.n+". "+x.funcao)+'</b><p><i>Por quê:</i> '+esc(x.porque||"")+'</p><p><i>Medida de sucesso:</i> '+esc(x.medida||"")+'</p></div></div>'}).join("")+'</div>'+
  (o.melhorar?'<p class="dica"><b>Para deixar a dor mais precisa:</b> '+esc(o.melhorar)+'</p>':"");
}
if(sv){
 var bsv=sv.querySelector("[data-sv-pedir]"),msg=sv.querySelector("[data-sv-msg]");
 bsv.addEventListener("click",function(){
  if(!API||!servicosAbertos()){msg.textContent="A recomendação abre quando o professor liberar.";return}
  if(!val("av.dores")){msg.textContent="Escrevam primeiro as dores da Marta (passo 3).";return}
  bsv.disabled=true;msg.textContent="A IA está lendo o trabalho, as dores e os ganhos do grupo...";
  chamar({acao:"servicos",sala:val("av.sala"),integrantes:val("av.integrantes"),job:val("av.job"),dores:val("av.dores"),ganhos:val("av.ganhos")}).then(function(r){
   if(!r||!r.ok)throw new Error((r&&r.erro)||"sem resposta");
   delete r.ok;gravar("av.recom",JSON.stringify(r));msg.textContent="Recomendação pronta. O grupo decide: escolham o serviço e escrevam a medida de sucesso.";desenharSv();
  }).catch(function(e){msg.textContent="Não foi possível agora: "+e.message}).then(function(){bsv.disabled=false});
 });
}
var antes=window.VMOWB_atualizar;window.VMOWB_atualizar=function(){if(antes)antes();desenhar(false);desenharSv()};
desenhar(false);desenharSv();lerEstado();setInterval(lerEstado,15000);
})();

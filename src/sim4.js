(function(){
"use strict";
var raiz=document.querySelector("[data-sim]");if(!raiz)return;
var P=[["P1","Aplicativo do Passageiro",8.5,-0.62,-7.3,10.0,-1.67,[],null],["P2","Telemetria da Frota",14.0,5.72,40.8,6.9,-0.93,[],null],["P3","Painel Integrado de Indicadores",5.2,2.48,47.7,7.9,-0.45,["P2"],null],["P4","Capacitação Digital dos Motoristas",2.8,0.76,27.1,4.4,-0.68,["P2"],null],["P5","Redesenho de Linhas com Base em Dados",3.4,1.86,54.6,8.1,-0.38,["P3"],null],["P6","Sistema de Manutenção Preditiva",4.8,2.78,58.0,9.4,-0.64,["P2"],null],["P7","Bilhetagem por Reconhecimento Facial",9.2,3.12,34.0,8.4,-2.65,["P1"],null],["P8","Ônibus Elétricos, Piloto Linha Verde",52.0,-12.71,-24.4,7.4,-6.15,[],"P15"],["P9","Wi-Fi Gratuito na Frota",4.1,1.53,37.4,9.0,-0.18,["P2"],null],["P10","Central de Atendimento Omnichannel",3.6,1.10,30.5,7.6,-0.53,[],null],["P11","Programa de Segurança Viária com IA",7.8,1.84,23.7,8.3,-1.48,["P2"],null],["P12","Integração Multimodal",6.5,2.21,34.0,7.9,-1.35,["P1"],null],["P13","Plataforma de Dados Abertos",1.8,0.80,44.3,9.0,-0.29,[],null],["P14","Programa de Bem-Estar do Motorista",3.2,1.37,42.8,7.8,-0.23,[],null],["P15","Automação do Back-Office (RPA)",2.1,1.07,51.1,9.3,0.0,[],"P8"]]
 .map(function(r){return{c:r[0],n:r[1],inv:r[2],vpl:r[3],roi:r[4],vc:r[5],vme:r[6],dep:r[7],exc:r[8]}});
var CAIXA=25,K=["cliente","financeiro","capital","risco"],SIG=["Cliente","VPL","ROI","Risco"];
function nota(p){var x=Math.abs(p.vme)/p.inv*100;return[p.vc>8.5?5:(p.vc>=7?3:1),p.vpl>2?5:(p.vpl>=0?3:1),p.roi>45?5:(p.roi>=25?3:1),x<10?5:(x<=20?3:1)]}
P.forEach(function(p){p.nt=nota(p)});
function ach(c){for(var i=0;i<P.length;i++)if(P[i].c===c)return P[i]}
function f(v,d){return v.toLocaleString("pt-BR",{minimumFractionDigits:d===undefined?1:d,maximumFractionDigits:d===undefined?1:d})}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var campo=function(k){return document.querySelector('[data-k="'+k+'"]')};
var hEsc=campo("a4.escolha"),hCri=campo("a4.criterios"),hCmp=campo("a4.comparacao");
var sel=[],aviso="";
function totais(l){var inv=0,vpl=0,vc=0;l.forEach(function(c){var p=ach(c);inv+=p.inv;vpl+=p.vpl;vc+=p.vc});return{inv:Math.round(inv*10)/10,vpl:vpl,vc:l.length?vc/l.length:0}}
function motivo(p){
 if(sel.indexOf(p.c)>=0)return"";
 var falta=p.dep.filter(function(d){return sel.indexOf(d)<0});
 if(falta.length){var d=ach(falta[0]);return"Depende de "+d.c+", "+d.n+", que ainda não está no portfólio."}
 if(p.exc&&sel.indexOf(p.exc)>=0)return"Exclui "+p.exc+", "+ach(p.exc).n+", que já está no portfólio.";
 var sobra=CAIXA-totais(sel).inv;if(p.inv>sobra+1e-9)return"Não cabe: custa R$ "+f(p.inv)+" mi e sobram R$ "+f(Math.max(sobra,0))+" mi.";
 return"";
}
function gravar(el,v){if(!el||el.value===v)return;el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}))}
function txt(l){var t=totais(l);return l.length?l.join(", ")+" · R$ "+f(t.inv)+" mi · VPL R$ "+f(t.vpl)+" mi":""}
function pesos(){return K.map(function(k){var v=parseFloat(String((campo("a4.pesos."+k)||{}).value||"").replace(",","."));return isNaN(v)?null:v})}
function criterios(w){
 var esco={};P.forEach(function(p){esco[p.c]=p.nt.reduce(function(a,n,i){return a+n*w[i]},0)/100});
 var idx={};P.forEach(function(p,i){idx[p.c]=i});
 var N=P.length,best=-1,bs=-1,bv=-1e9;
 for(var m=1;m<(1<<N);m++){
  var inv=0,sc=0,v=0,ok=true;
  for(var i=0;i<N&&ok;i++){if(!(m>>i&1))continue;var p=P[i];inv+=p.inv;if(inv>CAIXA+1e-9){ok=false;break}
   for(var k=0;k<p.dep.length;k++)if(!(m>>idx[p.dep[k]]&1)){ok=false;break}
   if(ok&&p.exc&&(m>>idx[p.exc]&1))ok=false;sc+=esco[p.c];v+=p.vpl}
  if(!ok)continue;
  if(sc>bs+1e-9||(Math.abs(sc-bs)<1e-9&&v>bv+1e-9)){best=m;bs=sc;bv=v}
 }
 var s=[];for(var i=0;i<N;i++)if(best>>i&1)s.push(P[i].c);
 s.sort(function(a,b){return esco[b]-esco[a]||ach(b).vc-ach(a).vc});
 return{s:s,esc:esco,soma:bs};
}
function pill(n){return'<i class="sim-n sim-n'+n+'">'+n+'</i>'}
function desenhar(){
 var t=totais(sel),sobra=CAIXA-t.inv;
 // régua do caixa
 var cores=["#35608F","#4F7AA8","#6B93BE","#2F6B6F","#5E7D52","#B5781E","#8E3B50","#7A4E6D"];
 raiz.querySelector("[data-sim-barra]").innerHTML=sel.map(function(c,i){var p=ach(c);return'<span style="width:'+(p.inv/CAIXA*100)+'%;background:'+cores[i%cores.length]+'" title="'+c+' · R$ '+f(p.inv)+' mi">'+(p.inv>=1.5?c:"")+'</span>'}).join("");
 raiz.querySelector("[data-sim-kpi]").innerHTML=
  '<div><small>Investimento</small><b>R$ '+f(t.inv)+' mi</b><span>de R$ 25,0 milhões</span></div>'+
  '<div><small>Sobra no caixa</small><b>R$ '+f(Math.max(sobra,0))+' mi</b><span>'+(sobra<0.05?"caixa completo":"ainda disponível")+'</span></div>'+
  '<div><small>VPL do portfólio</small><b>R$ '+f(t.vpl)+' mi</b><span>cinco anos, a 12% ao ano</span></div>'+
  '<div><small>Valor percebido</small><b>'+(sel.length?f(t.vc):"–")+'</b><span>média, de 0 a 10</span></div>';
 raiz.querySelector("[data-sim-aviso]").textContent=aviso;
 raiz.querySelector("[data-sim-cards]").innerHTML=P.map(function(p){
  var on=sel.indexOf(p.c)>=0,m=on?"":motivo(p),cls="sim-card"+(on?" on":"")+(m?" bloq":"");
  return'<button type="button" class="'+cls+'" data-c="'+p.c+'"'+(m?' aria-disabled="true"':'')+'>'+
   '<span class="sim-card__cab"><b class="sim-cod">'+p.c+'</b><span class="sim-inv">R$ '+f(p.inv)+' mi</span></span>'+
   '<span class="sim-card__n">'+esc(p.n)+'</span>'+
   '<span class="sim-card__d">VPL R$ '+f(p.vpl,2)+' mi · valor percebido '+f(p.vc)+'</span>'+
   '<span class="sim-card__notas">'+p.nt.map(function(n,i){return'<span>'+SIG[i]+' '+pill(n)+'</span>'}).join("")+'</span>'+
   (p.dep.length?'<span class="sim-card__dep">Depende de '+p.dep.join(", ")+'</span>':'')+(p.exc?'<span class="sim-card__dep">Excludente de '+p.exc+'</span>':'')+
   '<span class="sim-card__st">'+(on?"No portfólio · clique para retirar":(m?esc(m):"Clique para incluir"))+'</span></button>'}).join("");
 gravar(hEsc,txt(sel));
 // critérios e comparação
 var w=pesos(),soma=w.reduce(function(a,b){return a+(b||0)},0),box=raiz.querySelector("[data-sim-comp]");
 if(w.some(function(x){return x===null})||soma!==100){box.innerHTML='<p class="sim-vazio">O portfólio dos critérios aparece aqui quando os quatro pesos somarem 100.</p>';return}
 var r=criterios(w),cs=r.s,ct=totais(cs);
 var amb=sel.filter(function(c){return cs.indexOf(c)>=0}),soM=sel.filter(function(c){return cs.indexOf(c)<0}),soC=cs.filter(function(c){return sel.indexOf(c)<0});
 function lista(l){return l.map(function(c){var p=ach(c);return'<li class="'+(amb.indexOf(c)>=0?"amb":"dif")+'"><b>'+c+'</b> '+esc(p.n)+' <span>R$ '+f(p.inv)+' mi · escore '+f(r.esc[c],2)+'</span></li>'}).join("")||'<li class="sim-vazio">Nenhuma iniciativa escolhida.</li>'}
 box.innerHTML='<div class="sim-cols"><div class="sim-col"><h5>O meu portfólio</h5><p class="sim-tot">R$ '+f(t.inv)+' mi · VPL R$ '+f(t.vpl)+' mi · valor percebido '+(sel.length?f(t.vc):"–")+'</p><ul>'+lista(sel)+'</ul></div>'+
  '<div class="sim-col sim-col--c"><h5>O portfólio dos critérios</h5><p class="sim-tot">R$ '+f(ct.inv)+' mi · '+f(r.soma,2)+' pontos · VPL R$ '+f(ct.vpl)+' mi · valor percebido '+f(ct.vc)+'</p><ul>'+lista(cs)+'</ul></div></div>'+
  fora(r,cs)+'<p class="sim-dif"><b>Coincidem:</b> '+(amb.join(", ")||"nenhuma")+' · <b>Só no meu:</b> '+(soM.join(", ")||"nenhuma")+' · <b>Só nos critérios:</b> '+(soC.join(", ")||"nenhuma")+' · <b>VPL:</b> o meu, R$ '+f(t.vpl)+' mi; o dos critérios, R$ '+f(ct.vpl)+' mi</p>';
 gravar(hCri,txt(cs));
 gravar(hCmp,"Coincidem: "+(amb.join(", ")||"nenhuma")+" · só no meu: "+(soM.join(", ")||"nenhuma")+" · só nos critérios: "+(soC.join(", ")||"nenhuma")+" · VPL: o meu, R$ "+f(t.vpl)+" mi; o dos critérios, R$ "+f(ct.vpl)+" mi");
}
function fora(r,cs){
 var piso=Math.min.apply(null,cs.map(function(c){return r.esc[c]}));
 var g={},ord=[];
 P.forEach(function(p){
  if(cs.indexOf(p.c)>=0||!(r.esc[p.c]>piso+1e-9))return;
  var falta=p.dep.filter(function(d){return cs.indexOf(d)<0}),k,t;
  if(falta.length){var d=ach(falta[0]);k="d"+d.c;t="porque dependem de "+d.c+", "+d.n+", que tem escore "+f(r.esc[d.c],2)+" com esses pesos e não entrou"}
  else if(p.exc&&cs.indexOf(p.exc)>=0){k="e"+p.exc;t="porque excluem "+p.exc+", "+ach(p.exc).n+", que já está no portfólio"}
  else{k="c";t="porque, no mesmo caixa, a combinação escolhida soma mais pontos"}
  if(!g[k]){g[k]={t:t,l:[]};ord.push(k)}g[k].l.push(p.c+" ("+f(r.esc[p.c],2)+")");
 });
 if(!ord.length)return"";
 return'<p class="sim-fora"><b>Ficaram de fora com escore maior que o de iniciativas escolhidas:</b> '+ord.map(function(k){var x=g[k];var t=x.l.length>1?x.t:x.t.replace("porque dependem","porque depende").replace("porque excluem","porque exclui");var l=x.l;return(l.length>1?l.slice(0,-1).join(", ")+" e "+l[l.length-1]:l[0])+", "+t}).join("; ")+'.</p>';
}
function retirar(c){var saiu=[];(function tira(x){var i=sel.indexOf(x);if(i<0)return;sel.splice(i,1);if(x!==c)saiu.push(x);P.forEach(function(p){if(p.dep.indexOf(x)>=0)tira(p.c)})})(c);return saiu}
raiz.addEventListener("click",function(ev){
 var b=ev.target.closest(".sim-card");if(!b)return;var c=b.getAttribute("data-c"),p=ach(c);aviso="";
 if(sel.indexOf(c)>=0){var s=retirar(c);if(s.length)aviso=(s.length>1?"Saíram também "+s.join(", ")+", que dependem de ":"Saiu também "+s[0]+", que depende de ")+c+".";}
 else{var m=motivo(p);if(m){aviso=c+" bloqueada. "+m}else sel.push(c)}
 desenhar();
});
raiz.querySelector("[data-sim-limpar]").addEventListener("click",function(){sel=[];aviso="";desenhar()});
K.forEach(function(k){var el=campo("a4.pesos."+k);if(el)el.addEventListener("input",desenhar)});
function carregar(){var v=(hEsc&&hEsc.value)||"",m=v.split("·")[0].match(/P\d+/g)||[];sel=m.filter(function(c){return!!ach(c)});desenhar()}
var antes=window.VMOWB_atualizar;window.VMOWB_atualizar=function(){if(antes)antes();carregar()};
carregar();
})();

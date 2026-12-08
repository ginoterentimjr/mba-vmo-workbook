(function(){
"use strict";
var raiz=document.querySelector("[data-av]");if(!raiz)return;
// Dados do caso Rota Azul, idênticos aos do 7scollab e da Calculadora MPT (Fronteira Eficiente).
// [código, nome, investimento (R$), VPL (R$), valor do cliente, pré-requisitos, excludente]
var P=[["P1","Aplicativo do Passageiro",8500000,-617277,10.00,[],null],
["P2","Telemetria da Frota",14000000,5715389,6.91,[],null],
["P3","Painel Integrado de Indicadores",5200000,2480072,7.90,["P2"],null],
["P4","Capacitação Digital dos Motoristas",2800000,758386,4.40,["P2"],null],
["P5","Redesenho de Linhas com Base em Dados",3400000,1855144,8.06,["P3"],null],
["P6","Sistema de Manutenção Preditiva",4800000,2783896,9.43,["P2"],null],
["P7","Bilhetagem por Reconhecimento Facial",9200000,3123835,8.44,["P1"],null],
["P8","Ônibus Elétricos, Piloto Linha Verde",52000000,-12706610,7.41,[],"P15"],
["P9","Wi-Fi Gratuito na Frota",4100000,1532967,9.01,["P2"],null],
["P10","Central de Atendimento Omnichannel",3600000,1098720,7.64,[],null],
["P11","Programa de Segurança Viária com IA",7800000,1844740,8.27,["P2"],null],
["P12","Integração Multimodal",6500000,2207057,7.93,["P1"],null],
["P13","Plataforma de Dados Abertos",1800000,796661,9.01,[],null],
["P14","Programa de Bem-Estar do Motorista",3200000,1373399.85,7.77,[],null],
["P15","Automação do Back-Office (RPA Financeiro)",2100000,1073699,9.34,[],"P8"]]
 .map(function(r){return{c:r[0],n:r[1],inv:r[2],vpl:r[3],vc:r[4],dep:r[5],exc:r[6]}});
// [código, descrição, probabilidade, impactos por iniciativa (R$)]
var R=[["R1","Atraso na licitação de telecomunicações (5G e fibra)",.35,{P1:-1200000,P2:-3500000,P7:-2000000,P9:-1800000,P11:-1000000}],
["R2","Mudança de gestão municipal, com descontinuidade de políticas",.25,{P1:-2000000,P5:-1500000,P8:-15000000,P12:-3000000,P13:-800000}],
["R3","Resistência sindical à automação e ao monitoramento",.45,{P2:-2000000,P4:-1500000,P6:-1200000,P11:-2500000,P14:-500000}],
["R4","Falha na integração com sistemas legados de bilhetagem",.30,{P1:-3000000,P3:-1500000,P7:-2500000,P10:-1000000,P12:-2000000}],
["R5","Aumento do custo da energia elétrica para a frota elétrica",.20,{P6:-500000,P8:-12000000}],
["R6","Vazamento de dados pessoais, com multa e dano à reputação",.15,{P1:-5000000,P7:-8000000,P9:-2000000,P10:-1500000,P13:-3000000}],
["R7","Parceria com grande empresa de tecnologia (oportunidade)",.30,{P1:3000000,P2:4000000,P9:2500000,P13:1200000}]]
 .map(function(r){return{c:r[0],n:r[1],p:r[2],im:r[3]}});
var CAIXA=25000000,DIM=["cliente","financeiro","capital","risco"],DIMN=["Valor do cliente","Valor financeiro","Eficiência do capital","Exposição a risco"],SIG=["Cliente","VPL","ROI","Risco"];
P.forEach(function(p){
 p.vme=R.reduce(function(a,r){return a+r.p*(r.im[p.c]||0)},0);
 p.roi=p.vpl/p.inv*100;p.perda=-p.vme/p.inv*100;
 p.nt=[p.vc>8.5?5:(p.vc>=7?3:1),p.vpl<0?1:(p.vpl<=2000000?3:5),p.roi<25?1:(p.roi<=45?3:5),p.perda>20?1:(p.perda>=10?3:5)];
});
function ach(c){for(var i=0;i<P.length;i++)if(P[i].c===c)return P[i]}
function mi(v,d){return(v/1e6).toLocaleString("pt-BR",{minimumFractionDigits:d===undefined?2:d,maximumFractionDigits:d===undefined?2:d})}
function rs(v,d){return(v<0?"−":"")+"R$ "+mi(Math.abs(v),d)}
function nf(v,d){return v.toLocaleString("pt-BR",{minimumFractionDigits:d,maximumFractionDigits:d})}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function campo(k){return raiz.querySelector('[data-k="'+k+'"]')}
function gravar(k,v){var el=campo(k);if(!el||el.value===v)return;el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}))}
function $(s){return Array.prototype.slice.call(raiz.querySelectorAll(s))}

// ---------- fórmulas: o grupo escolhe, o sistema calcula ----------
var F={
 vme:{t:"VME de cada iniciativa",q:"Como se calcula a perda esperada com os riscos que atingem a iniciativa?",
  op:[["Soma dos impactos dos riscos que atingem a iniciativa",0,"Assim, todos os riscos aconteceriam ao mesmo tempo. Falta ponderar cada impacto pela chance de o risco acontecer."],
      ["Soma de probabilidade × impacto de cada risco que atinge a iniciativa",1,""],
      ["Maior impacto × maior probabilidade entre os riscos da iniciativa",0,"Assim, só um risco entra na conta. O VME soma todos os riscos, cada um ponderado pela própria probabilidade."]]},
 roi:{t:"ROI de cada iniciativa",q:"Quanto retorna cada real investido?",
  op:[["Investimento ÷ VPL",0,"A divisão está invertida: o ROI mostra quanto volta para cada real que sai."],
      ["(VPL − investimento) ÷ investimento",0,"O VPL já desconta o investimento. Subtrair de novo conta o investimento duas vezes."],
      ["VPL ÷ investimento",1,""]]},
 perda:{t:"Perda esperada, em %",q:"Qual a perda esperada (VME) em relação ao que se investe?",
  op:[["VME ÷ investimento, em valor absoluto",1,""],
      ["VME ÷ VPL, em valor absoluto",0,"Com VPL negativo ou perto de zero, essa conta perde o sentido. A régua da Aula 4 compara a perda com o investimento."],
      ["VME ÷ caixa do ciclo (R$ 25 milhões)",0,"Assim, toda iniciativa parece pequena. A régua da Aula 4 compara a perda com o investimento da própria iniciativa."]]},
 escore:{t:"Escore de cada iniciativa",q:"Como os pesos do comitê entram na pontuação?",
  op:[["Média simples das quatro notas",0,"Assim, os pesos não entram, e a estratégia do comitê some da conta."],
      ["Soma das quatro notas",0,"Assim, os pesos não entram, e a estratégia do comitê some da conta."],
      ["Soma de nota × peso, dividida por 100",1,""]]},
 retorno:{t:"Retorno esperado do portfólio",q:"Quanto o portfólio deve gerar, já descontada a perda esperada com os riscos?",
  op:[["Soma dos VPL + soma dos VME",1,""],
      ["Soma dos VPL − soma dos investimentos",0,"O VPL já desconta o investimento. Falta descontar a perda esperada com os riscos (VME)."],
      ["Soma dos VPL",0,"Assim, os riscos ficam de fora. O retorno esperado soma o VPL e o VME, que é negativo quando há ameaças."]]},
 risco:{t:"Risco do portfólio",q:"Como medir o quanto o retorno do portfólio pode variar com os riscos?",
  op:[["Soma dos riscos de cada iniciativa",0,"Assim, a combinação não conta. Quando dois projetos dependem de riscos diferentes, um compensa o outro, e o risco do conjunto é menor que a soma."],
      ["Desvio-padrão do retorno do portfólio nos 128 cenários de risco",1,""],
      ["Soma dos VME do portfólio",0,"O VME é a perda média. O risco mede o quanto o retorno se afasta dessa média, para mais ou para menos."]]}
};
var EST={};
function lerEst(){try{EST=JSON.parse((campo("av.formulas")||{}).value||"{}")||{}}catch(e){EST={}}}
function ok(id){return EST[id]&&EST[id].ok}
function cardFormula(id){
 var f=F[id],st=EST[id]||{},feito=st.ok;
 return'<div class="av-f'+(feito?" av-f--ok":"")+'" data-f="'+id+'"><div class="av-f__cab"><span class="av-f__ic">'+(feito?"✓":"ƒ")+'</span><div><b>'+esc(f.t)+'</b><i>'+esc(f.q)+'</i></div></div>'+
  '<div class="av-f__ops">'+f.op.map(function(o,i){var marca=feito&&o[1]?" av-op--ok":((st.err||[]).indexOf(i)>=0?" av-op--err":"");
   return'<button type="button" class="av-op'+marca+'" data-op="'+i+'"'+(feito?" disabled":"")+'>'+esc(o[0])+'</button>'}).join("")+'</div>'+
  '<p class="av-f__msg" aria-live="polite">'+(feito?"Fórmula certa. O workbook calculou para as 15 iniciativas.":(st.dica?esc(st.dica):""))+'</p></div>';
}
raiz.addEventListener("click",function(ev){
 var b=ev.target.closest(".av-op");if(!b||b.disabled)return;
 var id=b.closest("[data-f]").getAttribute("data-f"),i=+b.getAttribute("data-op"),o=F[id].op[i],st=EST[id]||{tent:0,err:[]};
 st.tent=(st.tent||0)+1;
 if(o[1]){st.ok=true;st.dica=""}else{if(st.err.indexOf(i)<0)st.err.push(i);st.dica="Ainda não. "+o[2]}
 EST[id]=st;gravar("av.formulas",JSON.stringify(EST));desenhar();
});

// ---------- pesos ----------
function pesos(){return DIM.map(function(k){var v=parseFloat(String((campo("av.pesos."+k)||{}).value||"").replace(",","."));return isNaN(v)?null:v})}
function pesosOk(){var w=pesos();return!w.some(function(x){return x===null})&&w.reduce(function(a,b){return a+b},0)===100}
function escore(p){var w=pesos();return p.nt.reduce(function(a,n,i){return a+n*w[i]},0)/100}

// ---------- portfólios: estatísticas exatas nos 128 cenários ----------
var CEN=[];(function(){for(var m=0;m<128;m++){var pr=1,im={};R.forEach(function(r,j){var on=m>>j&1;pr*=on?r.p:1-r.p;if(on)Object.keys(r.im).forEach(function(c){im[c]=(im[c]||0)+r.im[c]})});CEN.push({p:pr,im:im})}})();
function stats(l){
 var inv=0,vpl=0,vme=0;l.forEach(function(c){var p=ach(c);inv+=p.inv;vpl+=p.vpl;vme+=p.vme});
 var er=vpl+vme,v=0;CEN.forEach(function(s){var x=vpl;l.forEach(function(c){x+=s.im[c]||0});v+=s.p*(x-er)*(x-er)});
 return{inv:inv,vpl:vpl,vme:vme,er:er,sd:Math.sqrt(Math.max(v,0))};
}
function valido(l){var s={};l.forEach(function(c){s[c]=1});return l.every(function(c){var p=ach(c);return p.dep.every(function(d){return s[d]})&&!(p.exc&&s[p.exc])})}
var TODOS=null,FRONT=null;
function todos(){
 if(TODOS)return TODOS;TODOS=[];
 for(var m=1;m<(1<<15);m++){var l=[],inv=0;for(var i=0;i<15;i++)if(m>>i&1){l.push(P[i].c);inv+=P[i].inv}
  if(inv>CAIXA||!valido(l))continue;var s=stats(l);s.l=l;TODOS.push(s)}
 var ord=TODOS.slice().sort(function(a,b){return a.sd-b.sd||b.er-a.er}),best=-1e18;FRONT=[];
 ord.forEach(function(s){if(s.er>best+1){FRONT.push(s);best=s.er;s.front=true}});
 return TODOS;
}
function rotulo(l){return l.length?l.slice().sort(function(a,b){return+a.slice(1)-+b.slice(1)}).join(" + "):"nenhuma iniciativa"}

// ---------- construtor de portfólio (Etapa 1 e ajuste da Etapa 2) ----------
function motivo(sel,p){
 if(sel.indexOf(p.c)>=0)return"";
 var falta=p.dep.filter(function(d){return sel.indexOf(d)<0});
 if(falta.length){var d=ach(falta[0]);return"Depende de "+d.c+", "+d.n+", que ainda não está no portfólio."}
 if(p.exc&&sel.indexOf(p.exc)>=0)return"Exclui "+p.exc+", "+ach(p.exc).n+", que já está no portfólio.";
 var sobra=CAIXA-stats(sel).inv;if(p.inv>sobra+1)return"Não cabe: custa "+rs(p.inv,1)+" mi e sobram "+rs(Math.max(sobra,0),1)+" mi.";
 return"";
}
function retirar(sel,c){var saiu=[];(function tira(x){var i=sel.indexOf(x);if(i<0)return;sel.splice(i,1);if(x!==c)saiu.push(x);P.forEach(function(p){if(p.dep.indexOf(x)>=0)tira(p.c)})})(c);return saiu}
function ler(k){var v=(campo(k)||{}).value||"";return(v.split("·")[0].match(/P\d+/g)||[]).filter(function(c){return!!ach(c)})}
function txt(l){var s=stats(l);return l.length?rotulo(l)+" · investimento "+rs(s.inv,1)+" mi · VPL "+rs(s.vpl)+" mi · VME "+rs(s.vme)+" mi · retorno esperado "+rs(s.er)+" mi · risco "+rs(s.sd)+" mi":""}
var aviso={p1:"",p2:""};
function construtor(k,ordem){
 var sel=ler(k),s=stats(sel),sobra=CAIXA-s.inv,cores=["#35608F","#4F7AA8","#2F6B6F","#5E7D52","#B5781E","#8E3B50","#7A4E6D","#6B93BE"];
 var lista=ordem?P.slice().sort(function(a,b){return escore(b)-escore(a)}):P;
 return'<div class="sim-regua"><div class="sim-regua__t"><span>RÉGUA DO CAIXA</span><span>'+rs(s.inv,1)+' mi de R$ 25,0 mi</span></div><div class="sim-barra">'+
  sel.map(function(c,i){var p=ach(c);return'<span style="width:'+(p.inv/CAIXA*100)+'%;background:'+cores[i%cores.length]+'">'+(p.inv>=1500000?c:"")+'</span>'}).join("")+'</div></div>'+
  '<p class="sim-aviso" aria-live="polite">'+esc(aviso[k.slice(3)]||"")+'</p>'+
  '<div class="sim-cards" data-cons="'+k+'">'+lista.map(function(p){
   var on=sel.indexOf(p.c)>=0,m=on?"":motivo(sel,p);
   return'<button type="button" class="sim-card'+(on?" on":"")+(m?" bloq":"")+'" data-c="'+p.c+'"'+(m?' aria-disabled="true"':"")+'>'+
    '<span class="sim-card__cab"><b class="sim-cod">'+p.c+'</b><span class="sim-inv">'+rs(p.inv,1)+' mi</span></span>'+
    '<span class="sim-card__n">'+esc(p.n)+'</span>'+
    (ordem?'<span class="av-esc">Escore '+nf(escore(p),2)+'</span>':"")+
    '<span class="sim-card__d">VPL '+rs(p.vpl)+' mi · VME '+rs(p.vme)+' mi</span>'+
    (p.dep.length?'<span class="sim-card__dep">Depende de '+p.dep.join(", ")+'</span>':"")+(p.exc?'<span class="sim-card__dep">Excludente de '+p.exc+'</span>':"")+
    '<span class="sim-card__st">'+(on?"No portfólio · clique para retirar":(m?esc(m):"Clique para incluir"))+'</span></button>'}).join("")+'</div>'+
  '<button type="button" class="btn btn--sec" data-recomecar="'+k+'">Recomeçar este portfólio</button>';
}
raiz.addEventListener("click",function(ev){
 var r=ev.target.closest("[data-recomecar]");if(r){var k0=r.getAttribute("data-recomecar");gravar(k0,"");aviso[k0.slice(3)]="";desenhar();return}
 var b=ev.target.closest(".sim-card");if(!b)return;
 var k=b.closest("[data-cons]").getAttribute("data-cons"),sel=ler(k),c=b.getAttribute("data-c"),p=ach(c),a="";
 if(sel.indexOf(c)>=0){var s=retirar(sel,c);if(s.length)a=(s.length>1?"Saíram também "+s.join(", ")+", que dependem de ":"Saiu também "+s[0]+", que depende de ")+c+"."}
 else{var m=motivo(sel,p);if(m)a=c+" bloqueada. "+m;else sel.push(c)}
 aviso[k.slice(3)]=a;gravar(k,txt(sel));desenhar();
});

// ---------- gráfico risco × retorno ----------
function grafico(p1,p2){
 var T=todos(),W=760,H=430,ml=70,mr=20,mt=20,mb=56,x0=0,x1=7.5e6,y0=-3e6,y1=10e6;
 function X(v){return ml+(v-x0)/(x1-x0)*(W-ml-mr)}function Y(v){return mt+(y1-v)/(y1-y0)*(H-mt-mb)}
 var g='<svg viewBox="0 0 '+W+' '+H+'" class="av-graf" role="img" aria-label="Risco e retorno esperado dos portfólios que cabem no caixa">';
 for(var t=-2e6;t<=10e6;t+=2e6)g+='<line x1="'+ml+'" x2="'+(W-mr)+'" y1="'+Y(t)+'" y2="'+Y(t)+'" class="av-grade"/><text x="'+(ml-8)+'" y="'+(Y(t)+4)+'" text-anchor="end" class="av-eixo">'+nf(t/1e6,0)+'</text>';
 for(t=0;t<=7e6;t+=1e6)g+='<text x="'+X(t)+'" y="'+(H-mb+20)+'" text-anchor="middle" class="av-eixo">'+nf(t/1e6,0)+'</text>';
 g+='<line x1="'+ml+'" x2="'+(W-mr)+'" y1="'+Y(0)+'" y2="'+Y(0)+'" class="av-zero"/>';
 g+='<text x="'+((ml+W-mr)/2)+'" y="'+(H-10)+'" text-anchor="middle" class="av-tit">Risco: desvio-padrão do retorno (R$ milhões)</text>';
 g+='<text transform="translate(16,'+((mt+H-mb)/2)+') rotate(-90)" text-anchor="middle" class="av-tit">Retorno esperado: VPL + VME (R$ milhões)</text>';
 T.forEach(function(s){if(!s.front)g+='<circle cx="'+X(s.sd)+'" cy="'+Y(s.er)+'" r="4" class="av-pt"><title>'+rotulo(s.l)+'</title></circle>'});
 g+='<polyline points="'+FRONT.map(function(s){return X(s.sd)+","+Y(s.er)}).join(" ")+'" class="av-fr"/>';
 FRONT.forEach(function(s){g+='<circle cx="'+X(s.sd)+'" cy="'+Y(s.er)+'" r="6" class="av-ptf"><title>'+rotulo(s.l)+'</title></circle>'});
 function marca(s,cls,txt0){if(!s)return"";var x=X(s.sd),y=Y(s.er),dir=x>W-220?-1:1;return'<circle cx="'+x+'" cy="'+y+'" r="10" class="'+cls+'"/><text x="'+(x+16*dir)+'" y="'+(y-12)+'" text-anchor="'+(dir>0?"start":"end")+'" class="av-rot '+cls+'t">'+txt0+'</text>'}
 g+=marca(p1,"av-m1","Etapa 1")+marca(p2,"av-m2","Ajustado");
 return g+'</svg><p class="av-leg"><span class="av-leg__f"></span> Fronteira eficiente &nbsp; <span class="av-leg__p"></span> Outros portfólios que cabem no caixa &nbsp; <span class="av-leg__1"></span> Etapa 1 &nbsp; <span class="av-leg__2"></span> Ajustado</p>';
}
function diagnostico(l){
 if(!l.length)return"";var s=stats(l);todos();
 var dom=FRONT.filter(function(f){return f.sd<=s.sd+1&&f.er>=s.er-1&&(f.sd<s.sd-1||f.er>s.er+1)}).sort(function(a,b){return b.er-a.er})[0];
 var naF=FRONT.some(function(f){return rotulo(f.l)===rotulo(l)});
 if(naF)return'<div class="av-diag av-diag--ok"><b>O portfólio está na fronteira eficiente.</b> Nenhum outro portfólio do caixa tem mais retorno com risco igual ou menor.</div>';
 if(!dom)return"";
 return'<div class="av-diag"><b>O portfólio fica abaixo da fronteira.</b> '+rotulo(dom.l)+' custa '+rs(dom.inv,1)+' mi, tem retorno esperado de '+rs(dom.er)+' mi ('+(dom.er>=s.er?"+":"")+mi(dom.er-s.er)+') e risco de '+rs(dom.sd)+' mi ('+(dom.sd<=s.sd?"−":"+")+mi(Math.abs(s.sd-dom.sd))+').</div>';
}

// ---------- tela ----------
function trava(t){return'<p class="av-trava">'+t+'</p>'}
function desenhar(){
 lerEst();
 var c3=ok("vme")&&ok("roi")&&ok("perda"),pw=pesosOk(),esOk=pw&&ok("escore"),p1=ler("av.p1"),aberta=(campo("av.etapa2")||{}).value==="aberta";
 // passo 2: tabela e fórmulas
 $("[data-av-f1]").forEach(function(el){el.innerHTML=cardFormula("vme")+cardFormula("roi")+cardFormula("perda")});
 $("[data-av-tab]").forEach(function(el){
  el.innerHTML='<div class="av-tab"><table><thead><tr><th>Iniciativa</th><th>Investimento</th><th>VPL</th><th>Valor do cliente</th><th>VME</th><th>ROI</th><th>Perda esperada</th>'+(c3?'<th class="av-nt">Nota<br>cliente</th><th class="av-nt">Nota<br>VPL</th><th class="av-nt">Nota<br>ROI</th><th class="av-nt">Nota<br>risco</th>':'')+(esOk?'<th>Escore</th>':'')+'</tr></thead><tbody>'+
   P.map(function(p){return'<tr><td><b>'+p.c+'</b> '+esc(p.n)+'</td><td>'+rs(p.inv,1)+' mi</td><td>'+rs(p.vpl)+' mi</td><td>'+nf(p.vc,2)+'</td>'+
    '<td>'+(ok("vme")?rs(p.vme)+" mi":'<i class="av-q">?</i>')+'</td><td>'+(ok("roi")?nf(p.roi,1)+"%":'<i class="av-q">?</i>')+'</td><td>'+(ok("perda")?nf(Math.abs(p.perda)<0.05?0:p.perda,1)+"%":'<i class="av-q">?</i>')+'</td>'+
    (c3?p.nt.map(function(n,i){return'<td class="av-nt" title="'+DIMN[i]+'"><i class="sim-n sim-n'+n+'">'+n+'</i></td>'}).join(""):"")+
    (esOk?'<td><b>'+nf(escore(p),2)+'</b></td>':"")+'</tr>'}).join("")+'</tbody></table></div>';
 });
 $("[data-av-riscos]").forEach(function(el){if(el.innerHTML)return;
  el.innerHTML='<div class="av-tab"><table><thead><tr><th>Risco</th><th>Probabilidade</th><th>Impacto por iniciativa</th></tr></thead><tbody>'+R.map(function(r){
   return'<tr><td><b>'+r.c+'</b> '+esc(r.n)+'</td><td>'+nf(r.p*100,0)+'%</td><td style="white-space:normal">'+Object.keys(r.im).map(function(c){return c+": "+rs(r.im[c],1)+" mi"}).join(" · ")+'</td></tr>'}).join("")+'</tbody></table></div><p class="dica">Exemplo de leitura: a P6 é atingida pelo R3, com probabilidade de 45% e impacto de −R$ 1,2 mi, e pelo R5, com 20% e −R$ 0,5 mi.</p>'});
 $("[data-av-notas]").forEach(function(el){el.hidden=!c3});
 $("[data-av-notas-trava]").forEach(function(el){el.innerHTML=c3?"":trava("As notas aparecem quando as três fórmulas do passo 2 estiverem certas.")});
 $("[data-av-f2]").forEach(function(el){el.innerHTML=c3?cardFormula("escore"):trava("Termine o passo 2 para abrir este passo.");});
 $("[data-av-pesos]").forEach(function(el){el.hidden=!c3});
 // passo 4: portfólio
 var b4=raiz.querySelector("[data-av-cons1]");
 if(b4)b4.innerHTML=esOk?construtor("av.p1",true):trava("Com os pesos somando 100 e a fórmula do escore certa, as iniciativas aparecem aqui, da maior para a menor pontuação.");
 var s1=stats(p1);
 $("[data-av-tot1]").forEach(function(el){
  if(!esOk){el.innerHTML="";return}
  el.innerHTML='<div class="sim-kpi av-kpi"><div><small>Investimento</small><b>'+rs(s1.inv,1)+' mi</b><span>sobram '+rs(Math.max(CAIXA-s1.inv,0),1)+' mi</span></div>'+
   '<div><small>Soma dos VPL</small><b>'+rs(s1.vpl)+' mi</b><span>cinco anos, a 12% ao ano</span></div>'+
   '<div><small>Soma dos VME</small><b>'+rs(s1.vme)+' mi</b><span>perda esperada com os riscos</span></div>'+
   '<div><small>Retorno esperado</small><b>'+(ok("retorno")?rs(s1.er)+" mi":'<i class="av-q">?</i>')+'</b><span>'+(ok("retorno")?"VPL + VME":"escolha a fórmula abaixo")+'</span></div></div>'+cardFormula("retorno");
 });
 // etapa 2
 $("[data-av-e2]").forEach(function(el){el.hidden=!aberta});
 $("[data-av-e2-abrir]").forEach(function(el){el.hidden=aberta});
 if(aberta){
  $("[data-av-f3]").forEach(function(el){el.innerHTML=cardFormula("risco")});
  var rOk=ok("risco"),p2=ler("av.p2");if(!p2.length&&p1.length&&rOk){p2=p1.slice();gravar("av.p2",txt(p2))}
  $("[data-av-graf]").forEach(function(el){el.innerHTML=rOk?(p1.length?'<div class="av-kpi2"><div><small>Etapa 1</small><b>'+esc(rotulo(p1))+'</b><span>retorno '+rs(s1.er)+' mi · risco '+rs(s1.sd)+' mi</span></div>'+
    (p2.length?'<div class="av-kpi2__aj"><small>Ajustado</small><b>'+esc(rotulo(p2))+'</b><span>retorno '+rs(stats(p2).er)+' mi · risco '+rs(stats(p2).sd)+' mi</span></div>':"")+'</div>':trava("Monte o portfólio da Etapa 1 para vê-lo no gráfico."))+
    grafico(p1.length?s1:null,p2.length&&rotulo(p2)!==rotulo(p1)?stats(p2):null)+diagnostico(p1):trava("Com a fórmula do risco certa, o gráfico da fronteira aparece aqui.")});
  var b8=raiz.querySelector("[data-av-cons2]");if(b8)b8.innerHTML=rOk?construtor("av.p2",false)+diagnostico(p2).replace("O portfólio","O portfólio ajustado"):"";
 }
 gravar("av.p1",p1.length?txt(p1):"");
}
raiz.addEventListener("click",function(ev){var b=ev.target.closest("[data-av-abrir2]");if(!b)return;gravar("av.etapa2","aberta");desenhar();var e2=raiz.querySelector("[data-av-e2]");if(e2)e2.scrollIntoView({behavior:"smooth"})});
DIM.forEach(function(k){var el=campo("av.pesos."+k);if(el)el.addEventListener("input",desenhar)});
var antes=window.VMOWB_atualizar;window.VMOWB_atualizar=function(){if(antes)antes();desenhar()};
window.VMOWB_AV={P:P,R:R,stats:stats,todos:todos,front:function(){todos();return FRONT}};
// visão do professor: aovivo.html?professor abre as duas etapas já resolvidas
if(/[?&]professor\b/.test(location.search)){
 lerEst();Object.keys(F).forEach(function(id){if(!ok(id))EST[id]={ok:true,tent:1,err:[]}});gravar("av.formulas",JSON.stringify(EST));
 DIM.forEach(function(k){var el=campo("av.pesos."+k);if(el&&!el.value)gravar("av.pesos."+k,"25")});
 if(!ler("av.p1").length)gravar("av.p1","P2 + P10 + P13 + P14 + P15");
 gravar("av.etapa2","aberta");
 var fx=document.createElement("p");fx.className="av-prof";fx.textContent="Visão do professor: as duas etapas abertas, fórmulas certas, pesos iguais (25 cada) e, na Etapa 1, o portfólio de maior escore da Aula 4. Clique nas iniciativas para testar outras combinações.";raiz.insertBefore(fx,raiz.firstChild);
}
desenhar();
})();

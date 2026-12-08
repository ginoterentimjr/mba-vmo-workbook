# -*- coding: utf-8 -*-
"""Gera o workbook digital da disciplina Escritório de Gestão de Valor (VMO), MBA Gestão Estratégica de Valor.
   python3 build.py            -> site da turma em docs/
   python3 build.py professor  -> arquivo único da versão do professor em professor/
O conteúdo das atividades vem de conteudo.json, exportado das mesmas fontes dos slides (workbook_export.py)."""
import sys, os, base64, html, json, shutil, re

RAIZ = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(RAIZ, "conteudo.json"), encoding="utf-8"))
CAMINHO, ESTACOES, DOSSIE = C["caminho"], C["estacoes"], C["dossie"]
_n = os.path.join(RAIZ, "professor_notas.json")
NOTAS = json.load(open(_n, encoding="utf-8")) if os.path.exists(_n) else {}
PROF = len(sys.argv) > 1 and sys.argv[1] == "professor"
VERSAO = "v6"
MOSTRA_AOVIVO = False   # True para mostrar a estação da aula ao vivo no menu
CSS = open(os.path.join(RAIZ, "src", "estilo.css"), encoding="utf-8").read() + open(os.path.join(RAIZ, "src", "vmo.css"), encoding="utf-8").read() + open(os.path.join(RAIZ, "src", "sim4.css"), encoding="utf-8").read() + open(os.path.join(RAIZ, "src", "aovivo.css"), encoding="utf-8").read()
JS = "\n".join(open(os.path.join(RAIZ, "src", f), encoding="utf-8").read() for f in ("app.js", "conta.js", "duvidas.js", "sim4.js", "aovivo.js", "marta.js"))
PAINEL_JS = open(os.path.join(RAIZ, "src", "painel.js"), encoding="utf-8").read()
API = open(os.path.join(RAIZ, "api.txt"), encoding="utf-8").read().strip() if os.path.exists(os.path.join(RAIZ, "api.txt")) else ""
ICON_DIR = os.path.join(RAIZ, "src", "icons")
e = html.escape

# Abertura das estações: vazio = todas abertas. Para liberar por data, preencha {n: "AAAA-MM-DD"}.
ABRE_ISO = {}
# Slides de cada aula (PDF em src/materiais), na versão em uso.
SLIDES = {1: "VMO_Aula1_Do_PMO_ao_VMO_v10.pdf", 2: "VMO_Aula2_Governanca_da_realizacao_de_valor_v9.pdf",
          3: "VMO_Aula3_Estrutura_de_medicao_v10.pdf", 4: "VMO_Aula4_Portfolio_orientado_a_valor_v11.pdf",
          5: "VMO_Aula5_Cultura_de_medicao_v11.pdf", 6: "VMO_Aula6_Implantacao_gradual_v10.pdf"}
CASO = "VMO_Rota_Azul_O_Caso_da_Disciplina_v2.pdf"
GUIA_TF = "VMO_Guia_do_Metodo_do_Trabalho_Final_v1.pdf"
FOLHAS = ["VMO_Aula2_Folha_de_Autocompletar_v1.pdf", "VMO_Aula2_Folha_de_Respostas_v1.pdf"]
IC_EST = {0: "book-open", 1: "building-2", 2: "scale", 3: "gauge", 4: "chart-scatter", 5: "sprout", 6: "route", 7: "briefcase-business"}
UNIDADES = ["Fundamentos, modelos e serviços do VMO", "Governança e mensuração da realização de valor",
            "Portfólio orientado a valor e decisões com evidências", "Cultura de medição e implantação do escritório"]
FASES = (("Antes", 1), ("Unidade 1", 1), ("Unidade 2", 2), ("Unidade 3", 1), ("Unidade 4", 2), ("Depois", 1))
PAG = {0: "antes", 7: "trabalho-final"}
def pag(n): return PAG.get(n, f"aula{n}")


def img_url(nome):
    if PROF:
        return "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(RAIZ, "src", "img", nome), "rb").read()).decode()
    return f"img/{nome}"


def icone(nome, cor="#FFFFFF", tam=28, sw=1.8):
    t = open(os.path.join(ICON_DIR, nome + ".svg"), encoding="utf-8").read()
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = t.replace('width="24"', f'width="{tam}"', 1).replace('height="24"', f'height="{tam}"', 1)
    return t.replace('stroke="currentColor"', f'stroke="{cor}"').replace('stroke-width="2"', f'stroke-width="{sw}"').replace("\n", "")


# ----------------------------------------------------------------- campos do registro
def campo(c):
    k, tipo = c["k"], c.get("tipo", "area")
    rot = f'<label for="{k}"><b>{e(c["rotulo"])}</b></label>' if c.get("rotulo") else ""
    if tipo == "area":
        corpo = f'<textarea id="{k}" data-k="{k}" rows="{c.get("linhas", 3)}" placeholder="{e(c.get("ph", ""))}"></textarea>'
    elif tipo == "texto":
        corpo = f'<input type="text" id="{k}" data-k="{k}" placeholder="{e(c.get("ph", ""))}">'
    elif tipo == "escolha":
        corpo = f'<select id="{k}" data-k="{k}">' + "".join(f"<option>{e(o)}</option>" for o in [""] + c["opcoes"]) + "</select>"
    elif tipo == "notas":
        corpo = '<div class="notas">' + "".join(
            f'<div class="nota"><label for="{k}.{d}"><b>{e(n)}</b></label><select id="{k}.{d}" data-k="{k}.{d}">'
            + "".join(f"<option>{o}</option>" for o in ["", "1", "2", "3", "4", "5"]) + "</select></div>" for d, n in c["dims"]) + "</div>"
    elif tipo == "pesos":
        corpo = ('<div class="notas pesos">' + "".join(
            f'<div class="nota"><label for="{k}.{d}"><b>{e(n)}</b></label><input type="text" inputmode="numeric" id="{k}.{d}" data-k="{k}.{d}" data-peso placeholder="pontos"></div>'
            for d, n in c["dims"]) + f'</div><p class="dica" data-soma="{k}">Os pesos somam 100.</p>')
    elif tipo == "checklist":
        corpo = '<ol class="checklist">' + "".join(
            f'<li><span><b>{e(a)}</b><i>{e(t)}</i></span><select data-k="{k}.{i}" aria-label="{e(a)}"><option></option><option>Cumpre</option><option>Ajustei</option><option>Ainda não</option></select></li>'
            for i, (a, t) in enumerate(c["itens"], 1)) + "</ol>"
    elif tipo == "autocompletar":
        banco = "".join(f'<span class="chip-b">{e(t)}</span>' for t in c["banco"])
        ops = "".join(f"<option>{e(t)}</option>" for t in [""] + c["banco"])
        pars = ""
        for par in c["paragrafos"]:
            t = e(par)
            for i, r in enumerate(c["resp"], 1):
                sel = f'<span class="lac"><b class="lac__n">{i}</b><select data-k="{k}.{i}" data-gab="{e(r)}" aria-label="lacuna {i}">{ops}</select></span>'
                t = t.replace("{" + str(i) + "}", sel)
            pars += f"<p>{t}</p>"
        corpo = (f'<div class="banco-p"><span class="banco-p__k">BANCO DE PALAVRAS · 15 TERMOS, TRÊS SOBRAM</span>{banco}</div>'
                 f'<div class="autocompletar">{pars}</div><button type="button" class="btn btn--sec" data-conferir>Conferir as respostas</button>')
    elif tipo == "simulador":
        regua = "".join(f'<div class="sim-reg"><b>{e(n)}</b><span>{e(q)}</span><i>{e(r)}</i></div>' for n, q, r in c["reguas"])
        pes = "".join(f'<div class="nota"><label for="a4.pesos.{d}"><b>{e(n)}</b></label><input type="text" inputmode="numeric" id="a4.pesos.{d}" data-k="a4.pesos.{d}" data-peso placeholder="pontos"></div>' for d, n in c["dims"])
        corpo = ('<div class="sim" data-sim>'
                 '<div class="sim-passo"><span class="sim-passo__n">1</span><div><b>Monte o seu portfólio</b><span>Clique nas iniciativas. A régua do caixa enche até R$ 25 milhões, e o workbook bloqueia o que não cabe, o que depende de outra iniciativa ainda fora e o que exclui uma já escolhida.</span></div></div>'
                 '<div class="sim-regua"><div class="sim-regua__t"><span>RÉGUA DO CAIXA</span><span>R$ 25,0 milhões</span></div><div class="sim-barra" data-sim-barra></div></div>'
                 '<div class="sim-kpi" data-sim-kpi></div><p class="sim-aviso" data-sim-aviso aria-live="polite"></p>'
                 '<div class="sim-cards" data-sim-cards></div>'
                 '<button type="button" class="btn btn--sec" data-sim-limpar>Recomeçar o portfólio</button>'
                 '<input type="hidden" data-k="a4.escolha" aria-label="O Meu Portfólio">'
                 '<div class="sim-passo"><span class="sim-passo__n">2</span><div><b>Distribua os 100 pontos de peso</b><span>Cada iniciativa recebe nota 1, 3 ou 5 em cada critério, pela régua abaixo. Com a soma em 100, o workbook testa todas as combinações que cabem no caixa e respeitam as dependências, escolhe a de maior pontuação e a compara com o seu portfólio.</span></div></div>'
                 f'<div class="sim-regs">{regua}</div>'
                 f'<div class="notas pesos">{pes}</div><p class="dica" data-soma="a4.pesos">Os pesos somam 100.</p>'
                 f'<p class="dica">{c["dica"]}</p>'
                 '<div class="sim-comp" data-sim-comp></div>'
                 '<input type="hidden" data-k="a4.criterios" aria-label="O Portfólio dos Critérios">'
                 '<input type="hidden" data-k="a4.comparacao" aria-label="A Comparação">'
                 '<div class="sim-passo"><span class="sim-passo__n">3</span><div><b>Escreva a frase para a diretoria</b><span>O que entra, o que fica de fora e qual critério decidiu. O portfólio, os pesos e a comparação já estão gravados.</span></div></div>'
                 '</div>')
        return f'<div class="campo campo--sim">{corpo}</div>'
    else:
        raise ValueError(tipo)
    dica = f'<p class="dica">{c["dica"]}</p>' if c.get("dica") else ""
    return f'<div class="campo">{rot}{corpo}{dica}</div>'


# ----------------------------------------------------------------- mapa do caminho
def _rota_path(xs, ys):
    d = f"M{xs[0]:.0f},{ys[0]}"
    for i in range(1, len(xs)):
        dx = xs[i] - xs[i - 1]
        d += (f" C{xs[0] + 0.35 * dx:.0f},{ys[0]} {xs[1] - 0.4 * dx:.0f},{ys[1]} {xs[1]:.0f},{ys[1]}" if i == 1
              else f" S{xs[i] - 0.35 * dx:.0f},{ys[i]} {xs[i]:.0f},{ys[i]}")
    return d


def caminho_html(atual, grande=False):
    N = len(CAMINHO)
    xs = [(i + 0.5) * 1000 / N for i in range(N)]
    ys = [62 if i % 2 == 0 else 138 for i in range(N)]
    o = f'<div class="rota rota--oito{" rota--grande" if grande else ""}">'
    o += f'<svg class="rota__linha" viewBox="0 0 1000 200" preserveAspectRatio="none" aria-hidden="true"><path d="{_rota_path(xs, ys)}"/></svg>'
    for n, nome, k, tom, prod, _ in CAMINHO:
        cls = "aqui" if n == atual else ("feito" if 0 <= n < atual else "")
        tag = "span" if PROF else "a"
        href = "" if PROF else f' href="{pag(n)}.html"'
        if n in ABRE_ISO and not PROF:
            dd = ABRE_ISO[n].split("-")
            href += f' data-abre="{ABRE_ISO[n]}" data-abre-txt="Abre em {dd[2]}/{dd[1]}"'
        o += (f'<{tag} class="parada {cls}" data-parada="{n}" style="--tom:{tom}"{href}>'
              f'<span class="parada__foto" style="background-image:url({img_url(f"p{n}.jpg")})">'
              f'<span class="parada__n">{n if 0 < n < 7 else ("•" if n == 0 else "TF")}</span><span class="parada__ic">{icone(IC_EST[n], tam=20)}</span></span>'
              f'<span class="parada__k">{e(k.upper())}</span><b>{e(nome)}</b><em>{e(prod)}</em>'
              f'<small class="parada__c" data-cont>{"Você está aqui" if n == atual else ""}</small></{tag}>')
    o += '<div class="rota__fases">' + "".join(f'<span style="grid-column:span {c}">{e(f)}</span>' for f, c in FASES) + "</div>"
    return o + "</div>"


def menu_estacoes():
    o = '<details class="nav-enc" data-nav-enc><summary>Aulas</summary><div class="nav-enc__lista">'
    for n, nome, k, tom, prod, _ in CAMINHO:
        rot = "Antes da primeira aula" if n == 0 else ("Trabalho final" if n == 7 else f"Aula {n}")
        sub = "O caso Rota Azul e o caderno" if n == 0 else ("Estudo de caso" if n == 7 else nome)
        ic = icone(IC_EST[n], tam=16, sw=2)
        o += f'<a href="{pag(n)}.html"><span class="nav-enc__n" style="--tom:{tom}">{n if 0 < n < 7 else ic}</span><span><b>{e(rot)}</b><i>{e(sub)}</i></span></a>'
    if MOSTRA_AOVIVO:
      o += '<span class="nav-enc__sep">AULA AO VIVO</span>'
      o += (f'<a href="aovivo.html"><span class="nav-enc__n" style="--tom:#E5662C">{icone("users", tam=16, sw=2)}</span>'
            '<span><b>O comitê de portfólio</b><i>Aula ao vivo · 08/12</i></span></a>')
    o += '<span class="nav-enc__sep">SIMULAÇÃO</span>'
    o += (f'<a href="diretor-financeiro.html"><span class="nav-enc__n" style="--tom:#5E7D52">{icone("coins", tam=16, sw=2)}</span>'
          '<span><b>Conversa com o diretor financeiro</b><i>Aula 5</i></span></a>')
    return o + "</div></details>"


# ----------------------------------------------------------------- página
def pagina(titulo, corpo, pg, fontes_css, extra_js="", n=0):
    nav = "" if PROF else ('<nav class="nav"><a href="index.html">Meu mapa</a>' + menu_estacoes() +
                           '<a href="mentoria.html">Mentoria</a></nav><span class="conta" data-conta></span>')
    cfg = "" if PROF else f'<script>window.VMOWB={{api:{json.dumps(API)},encontro:{n}}};</script>'
    selo = '<span class="selo-prof">VERSÃO DO PROFESSOR</span>' if PROF else ""
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title><meta name="robots" content="noindex">
<style>{fontes_css}{CSS}</style></head>
<body data-pg="{pg}">
<header class="topo"><a class="marca" href="{'#' if PROF else 'index.html'}"><img src="{MARCA}" alt=""><span><b>MBA GESTÃO ESTRATÉGICA DE VALOR</b><i>ESCRITÓRIO DE GESTÃO DE VALOR (VMO)</i></span></a>{selo}{nav}</header>
<main>{corpo}</main>
<footer class="rodape"><span>Escritório de Gestão de Valor (VMO) · MBA Gestão Estratégica de Valor</span><span>Gino Terentim</span></footer>
{cfg}<script>{JS}{extra_js}</script></body></html>"""


def caixa_duvida(atividade, rotulo="Perguntar ao Gino Terentim sobre esta atividade"):
    return (f'<div class="duvidas" data-duvida="{e(atividade)}"><p class="mentor"><button type="button" class="btn btn--mentor" data-duvida-abrir>{rotulo}</button></p>'
            '<div class="duvidas__form" hidden><label class="duvidas__l">A sua dúvida para o Gino Terentim<textarea rows="4" placeholder="Escreva a dúvida com o contexto. Use o papel das pessoas, e não o nome."></textarea></label>'
            '<div class="duvidas__acoes"><button type="button" class="btn" data-duvida-enviar>Enviar a dúvida</button><button type="button" class="btn btn--sec" data-duvida-cancelar>Cancelar</button></div></div>'
            '<p class="duvidas__msg" aria-live="polite"></p><div class="duvidas__lista"></div></div>')


def barra():
    return ('<div class="aviso-conta" data-aviso-conta hidden><b>Entre com o seu e-mail para gravar as respostas na sua página da disciplina.</b> Sem entrar, elas ficam só neste navegador. <a class="btn" href="index.html">Entrar</a></div>'
            '<div class="barra"><span class="barra__s" data-salvo>As respostas ficam gravadas na sua página da disciplina.</span>'
            '<button type="button" class="btn btn--sec" data-exportar>Exportar as minhas respostas</button>'
            '<button type="button" class="btn btn--sec" data-imprimir>Imprimir ou salvar em PDF</button></div>')


def mat(href, ic, tom, k, b_, i_, novo=True, baixar=False):
    alvo = ' download' if baixar else (' target="_blank" rel="noopener"' if novo else "")
    tag = "a" if href else "div"
    h = f' href="{href}"{alvo}' if href else ""
    return (f'<{tag} class="mat{"" if href else " mat--info"}"{h}><span class="disco" style="--tom:{tom}">{icone(ic)}</span>'
            f'<span><span class="mat__k">{e(k)}</span><b>{e(b_)}</b><i>{e(i_)}</i></span></{tag}>')


def materiais_html(s):
    n, tom = s["n"], s["tom"]
    o = [mat("", "circle-play", tom, f"VÍDEO DA AULA {n} · PIONIRA", "Assistir ao vídeo na Pionira",
             "O vídeo fica na Pionira, na disciplina Escritório de Gestão de Valor")]
    if not PROF:
        o.append(mat(f"materiais/{SLIDES[n]}", "presentation", tom, f"SLIDES DA AULA {n} · PDF", "Baixar os slides",
                     "O arquivo completo da aula, para consulta e estudo", baixar=True))
    if n == 1:
        o.append(mat(s["miro"], "layout-grid", tom, "QUADRO DA TURMA · MIRO", "Abrir o quadro do Miro", "As Áreas 1 e 2, com as instruções da atividade"))
    if n == 2 and not PROF:
        o.append(mat(f"materiais/{FOLHAS[0]}", "file-text", tom, "PARA IMPRIMIR · PDF", "Folha de autocompletar",
                     "A mesma atividade, para quem prefere o papel; a folha de respostas está no botão ao lado", baixar=True))
        o.append(mat(f"materiais/{FOLHAS[1]}", "file-text", tom, "PARA IMPRIMIR · PDF", "Folha de respostas", "Para conferir a folha impressa", baixar=True))
    if n == 5 and not PROF:
        o.append(mat("diretor-financeiro.html", "coins", tom, "SIMULAÇÃO COM IA", "Conversar com o diretor financeiro",
                     "Irineu Carvalhal, da Rota Azul, faz três perguntas sobre o valor do escritório", novo=False))
    if n == 6:
        o.append(mat("", "messages-square", tom, "ESPAÇO DE DISCUSSÃO · PIONIRA", "Publicar o post na Pionira",
                     "Escreva o rascunho aqui e publique no espaço de discussão da disciplina"))
    o.append(mat("", "book-open", "#2A211C", f"CADERNO CONCEITUAL · CAPÍTULO {n}", "Ler no Perusall, pela Pionira",
                 "A leitura comentada do capítulo desta aula, com a turma"))
    return '<h3>Materiais da aula</h3><div class="mats">' + "".join(o) + "</div>"


COMO_AULA = [("circle-play", "Assista ao vídeo", "Na Pionira. No começo, o Gino Terentim mostra esta estação e o que a turma vai fazer."),
             ("hourglass", "Pare na pausa", "Quando o vídeo pedir, pause e faça a atividade abaixo, com o tempo indicado."),
             ("pencil-line", "Registre aqui", "As respostas ficam gravadas na sua página da disciplina, em qualquer aparelho."),
             ("circle-check", "Confira no vídeo", "Volte ao vídeo: logo depois da pausa vem a resposta comentada.")]


def atividade_html(s):
    a, tom = s["atividade"], s["tom"]
    o = f'<article class="atividade" id="{a["id"]}">'
    o += f'<div class="atividade__cab"><span class="selo">ATIVIDADE · {e(a["tempo"])}</span>'
    if a.get("area"):
        o += f'<a class="selo selo--miro" href="{s["miro"]}" target="_blank" rel="noopener">Miro · {e(a["area"])}</a>'
    if s["n"] == 5 and not PROF:
        o += '<a class="selo selo--mentor" href="diretor-financeiro.html">Conversar com o diretor financeiro</a>'
    o += f'</div><h3>{e(a["titulo"])}</h3><p class="pergunta pergunta--at">{e(a["perg"])}</p>'
    o += '<ol class="passos">' + "".join(f"<li>{p}</li>" for p in a["passos"]) + "</ol>"
    o += '<div class="meta">' + "".join(f"<div><span>{e(x)}</span><b>{e(v)}</b></div>" for x, v in a["meta"]) + "</div>"
    if a.get("aviso"):
        o += f'<p class="aviso-at">{e(a["aviso"])}</p>'
    o += f'<div class="exemplo"><span>EXEMPLO, APENAS ILUSTRATIVO</span>{a["exemplo"]}</div>'
    o += '<div class="registro"><span class="registro__t">O SEU REGISTRO</span>' + "".join(campo(c) for c in a["campos"]) + "</div>"
    if a.get("pontos"):
        o += '<details class="pontos"><summary>Os pontos que não podem faltar</summary><ul>' + "".join(f"<li>{p}</li>" for p in a["pontos"]) + "</ul></details>"
    if PROF:
        nt = NOTAS.get(a["id"], {})
        o += '<div class="prof"><span>VERSÃO DO PROFESSOR · CONDUÇÃO</span><ul>' + "".join(f"<li>{p}</li>" for p in nt.get("conducao", [])) + "</ul>"
        if nt.get("resposta"):
            o += f'<div class="prof__resp"><b>Resposta</b>{nt["resposta"]}</div>'
        o += "</div>"
    else:
        o += caixa_duvida(a["titulo"])
    return o + "</article>"


def dossie_html():
    cards = "".join(f'<div class="dos"><b>{e(n)}</b><span>{e(t)}</span>{f"<i>{e(x)}</i>" if x else ""}</div>' for n, t, x in DOSSIE)
    return ('<article class="conceito"><h3>O dossiê do primeiro ano do VMO da Rota Azul</h3>'
            '<p>Os dados que você pode usar na conversa com o diretor financeiro. O caso e os números são fictícios.</p>'
            f'<div class="dossie">{cards}</div><p class="fonte">Fonte: caso Rota Azul, fictício. Perspectivas da devolutiva: Aubry, Hobbs e Thuillier (2009).</p></article>')


def estacao_html(s):
    n, tom = s["n"], s["tom"]
    o = (f'<section class="capa capa--foto" style="--tom:{tom};--foto:url({img_url(f"e{n}.jpg")})">'
         f'<p class="capa__k">AULA {n} DE 6 · VÍDEO {n} · UNIDADE {s["unidade"] + 1}</p><h1>{s["titulo"]}</h1>'
         f'<p class="capa__l">{e(s["pergunta"])}</p></section>')
    o += '<section class="bloco bloco--abre">' + materiais_html(s)
    o += '<div class="capaz"><b>Ao término desta aula, você será capaz de:</b><ol>' + "".join(f"<li>{e(x)}</li>" for x in s["capaz"]) + "</ol></div>"
    o += "<h3>Onde estamos no caminho</h3>" + caminho_html(n)
    o += '<h3>Como esta aula funciona</h3><ol class="como">' + "".join(
        f'<li><span class="disco" style="--tom:{tom}">{icone(ic, tam=22)}</span><span><b>{e(t)}</b>{e(x)}</span></li>' for ic, t, x in COMO_AULA) + "</ol>"
    if not PROF:
        o += barra()
    o += "</section>"
    o += f'<section class="bloco" id="b{n}" style="--tom:{tom}"><div class="eyebrow"><span>{n:02d} · {e(UNIDADES[s["unidade"]].upper())}</span><i></i></div>'
    o += f'<div class="bloco__t"><span class="disco">{icone(IC_EST[n])}</span><h2>A atividade <em>da aula</em></h2></div>'
    if n == 5:
        o += dossie_html()
    o += atividade_html(s) + "</section>"
    if not PROF:
        o += '<section class="bloco">' + barra() + "</section>"
    return o


def antes_html():
    tom = "#4A3F37"
    o = (f'<section class="capa capa--foto" style="--tom:{tom};--foto:url({img_url("e0.jpg")})"><p class="capa__k">ANTES DA PRIMEIRA AULA</p>'
         '<h1>A Rota Azul <em>e o caderno</em></h1><p class="capa__l">O caso que acompanha as seis aulas e o caderno conceitual da disciplina. '
         'Leia os capítulos 01 a 03 do caso antes da Aula 1.</p></section>')
    o += '<section class="bloco bloco--abre"><h3>Para ler antes de começar</h3><div class="mats">'
    if not PROF:
        o += mat(f"materiais/{CASO}", "bus", "#2F6B6F", "ESTUDO DE CASO · PDF", "Rota Azul: o caso da disciplina",
                 "A empresa, as pessoas, o portfólio e o trecho do caso que cada aula usa", baixar=True)
    o += mat("", "book-open", "#2A211C", "CADERNO CONCEITUAL · PERUSALL", "Ler no Perusall, pela Pionira",
             "Um capítulo por aula, com leitura comentada pela turma")
    o += "</div><h3>Onde estamos no caminho</h3>" + caminho_html(0)
    o += ('<h3>Como usar este workbook</h3><ol class="como">'
          f'<li><span class="disco" style="--tom:#B04A1C">{icone("mail", tam=22)}</span><span><b>Entre com o seu e-mail</b>O e-mail da matrícula e um código de quatro números, escolhido no primeiro acesso.</span></li>'
          f'<li><span class="disco" style="--tom:#2F6B6F">{icone("map-pin", tam=22)}</span><span><b>Siga o mapa</b>Cada aula tem uma estação: o vídeo, os slides, o recurso da atividade e o seu registro.</span></li>'
          f'<li><span class="disco" style="--tom:#5E7D52">{icone("pencil-line", tam=22)}</span><span><b>Registre na pausa</b>Quando o vídeo pedir, faça a atividade na estação da aula.</span></li>'
          f'<li><span class="disco" style="--tom:#E5662C">{icone("messages-square", tam=22)}</span><span><b>Pergunte</b>Cada atividade tem o botão de dúvidas para o Gino Terentim; a resposta volta para cá e para o seu e-mail.</span></li></ol>')
    return o + "</section>"


def trabalho_html():
    tom = "#B04A1C"
    o = (f'<section class="capa capa--foto" style="--tom:{tom};--foto:url({img_url("e7.jpg")})"><p class="capa__k">DEPOIS DAS SEIS AULAS</p>'
         '<h1>Trabalho <em>final</em></h1><p class="capa__l">Um estudo de caso próprio, alguns anos depois: o valor realizado da carteira da Rota Azul e os riscos do portfólio.</p></section>')
    o += '<section class="bloco bloco--abre"><h3>Materiais do trabalho final</h3><div class="mats">'
    o += mat("", "briefcase-business", tom, "ESTUDO DE CASO · PIONIRA", "O estudo de caso do trabalho final", "Publicado na Pionira, com o enunciado e o prazo")
    if not PROF:
        o += mat(f"materiais/{GUIA_TF}", "calculator", tom, "GUIA DO MÉTODO · PDF", "Baixar o guia do método",
                 "Um exemplo resolvido, cálculo por cálculo; leia antes de calcular", baixar=True)
    o += "</div><h3>Onde estamos no caminho</h3>" + caminho_html(7) + "</section>"
    return o


def fontes(inline):
    o = ""
    for peso, arq in ((400, "Poppins-Regular.ttf"), (500, "Poppins-Medium.ttf"), (700, "Poppins-Bold.ttf")):
        src = (f"url(data:font/ttf;base64,{base64.b64encode(open(os.path.join(RAIZ, 'src', 'fonts', arq), 'rb').read()).decode()})" if inline
               else f"url(fonts/{arq})")
        o += f"@font-face{{font-family:Poppins;font-weight:{peso};src:{src} format('truetype');font-display:swap}}"
    return o


def index_html():
    o = ('<section class="capa capa--foto" style="--tom:#E5662C;--foto:url(img/capa.jpg)"><p class="capa__k">MBA GESTÃO ESTRATÉGICA DE VALOR · DISCIPLINA 18</p>'
         '<h1>Escritório de <em>Gestão de Valor</em></h1><p class="capa__l">A sua página na disciplina: o caminho das seis aulas, '
         'a atividade de cada vídeo, com o mesmo texto dos slides, e o registro das suas respostas.</p></section>')
    o += ('<section class="entrada" data-entrada hidden><div class="entrada__f"><div class="eyebrow" style="--tom:#E5662C"><span>ACESSO · A SUA PÁGINA DA DISCIPLINA</span><i></i></div>'
          '<h2>Entre com o seu <em>e-mail</em></h2>'
          '<form novalidate><label for="f-email"><b>E-mail de matrícula</b></label><input id="f-email" name="email" type="email" autocomplete="email" required placeholder="nome@empresa.com.br">'
          '<label for="f-codigo"><b>Código de quatro números</b></label><input id="f-codigo" name="codigo" type="password" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" autocomplete="current-password" required placeholder="••••">'
          '<label for="f-nome"><b>Nome, no primeiro acesso</b></label><input id="f-nome" name="nome" type="text" autocomplete="name" placeholder="Nome e sobrenome">'
          '<button class="btn btn--grande" type="submit">Abrir a minha página</button><p class="entrada__aviso" data-aviso aria-live="polite"></p></form></div>'
          '<ol class="entrada__passos">'
          f'<li><span class="disco" style="--tom:#B04A1C">{icone("mail")}</span><div><b>O e-mail da matrícula</b><p>O mesmo endereço que você usa no MBA.</p></div></li>'
          f'<li><span class="disco" style="--tom:#2F6B6F">{icone("key-round")}</span><div><b>Um código seu</b><p>No primeiro acesso, você escolhe quatro números. Nos acessos seguintes, o mesmo código abre a sua página, em qualquer aparelho.</p></div></li>'
          f'<li><span class="disco" style="--tom:#5E7D52">{icone("map-pin")}</span><div><b>O seu registro, aula a aula</b><p>Cada resposta é gravada na sua página assim que você escreve.</p></div></li></ol></section>')
    o += ('<section class="mapa-curso" data-mapa-curso><div class="mapa-curso__cab"><div><div class="eyebrow" style="--tom:#E5662C"><span>O CAMINHO DA DISCIPLINA</span><i></i></div>'
          '<h2><span data-ola-bloco hidden>Olá, <span data-ola></span>. </span>O seu <em>caminho</em></h2>'
          '<p>Seis aulas gravadas, cada uma com uma estação: o vídeo na Pionira, os slides, o recurso da atividade e o seu registro. Antes da primeira aula, o caso Rota Azul; depois da última, o trabalho final.</p></div>'
          f'<span class="rosa" aria-hidden="true">{icone("compass", "#C9A24D", 120, 1.1)}</span></div>' + caminho_html(-1, True) +
          '<div class="cards3 cards3--claro"><div><b>Como usar</b><p>No começo de cada vídeo, o Gino Terentim abre a estação da aula e mostra o que a turma vai fazer. Na pausa, você faz a atividade aqui.</p></div>'
          '<div><b>O fio da disciplina</b><p>A Rota Azul acompanha as seis aulas: do paradoxo da empresa à proposta do escritório. O caso completo está na primeira estação.</p></div>'
          '<div><b>Reserva dos seus dados</b><p>As respostas ficam na planilha privada da disciplina, aberta apenas ao Gino Terentim, e na sua página, protegida pelo seu código. Use o papel das pessoas, e não o nome.</p></div></div>'
          f'<a class="cartao cartao--mentor" href="mentoria.html" style="--tom:#2A211C"><span class="disco" style="--tom:#E5662C">{icone("messages-square")}</span><span><span class="cartao__k">AO LONGO DA DISCIPLINA</span><b>Dúvidas para o Gino Terentim</b><i>Pergunte sobre os conceitos e as atividades; a resposta volta para a sua página e para o seu e-mail</i></span></a></section>')
    return o


def irineu_html():
    chips = ["Comece a simulação", "Quero ver o dossiê de novo", "DEVOLUTIVA"]
    passos_m = [("coins", "#5E7D52", "Três perguntas", "O diretor financeiro faz uma pergunta por vez, sobre custo, atribuição e orçamento."),
                ("gauge", "#2F6B6F", "Evidência do dossiê", "Responda com os números do dossiê; números de fora pedem a fonte."),
                ("scale", "#7A4E6D", "Atribuição honesta", "Separe o que o escritório influenciou do que veio de fora."),
                ("circle-check", "#B5781E", "A devolutiva", "Chega sozinha depois da terceira resposta: nota de 1 a 5 em Pessoas, Adaptação, Processos internos e Metas.")]
    return ('<section class="capa" style="--tom:#5E7D52"><p class="capa__k">AULA 5 · SIMULAÇÃO COM IA</p><h1>Conversa com o <em>diretor financeiro</em></h1>'
            '<p class="capa__l">Irineu Carvalhal, diretor financeiro da Rota Azul, quer saber o que a empresa ganhou com o escritório. Você responde como líder do VMO, com a evidência do dossiê.</p></section>'
            '<div class="mentorx"><div class="zap" data-mentor data-mentor-tipo="irineu" data-mentor-on="on-line · diretor financeiro">'
            f'<header class="zap__topo"><span class="zap__av">{icone("coins", "#FFFFFF", 24)}</span><div><b>Irineu Carvalhal · diretor financeiro</b><i data-mentor-status>on-line · diretor financeiro</i></div><button type="button" class="zap__limpar" data-mentor-limpar>Limpar conversa</button></header>'
            '<div class="zap__fundo" data-mentor-lista aria-live="polite"></div>'
            '<div class="zap__chips" data-mentor-chips>' + "".join(f'<button type="button" data-chip="{e(c)}">{e(c)}</button>' for c in chips) + '</div>'
            '<form class="zap__barra" data-mentor-form><textarea rows="1" placeholder="Escreva a sua resposta" aria-label="A sua mensagem"></textarea>'
            f'<button type="submit" aria-label="Enviar">{icone("send-horizontal", "#FFFFFF", 22)}</button></form></div>'
            '<aside class="mentorx__lado"><div class="mentorx__card"><h3>Como funciona</h3><ul class="mentorx__passos">'
            + "".join(f'<li><span class="disco" style="--tom:{t}">{icone(ic, "#FFFFFF", 20)}</span><span><b>{e(ti)}</b>{e(tx)}</span></li>' for ic, t, ti, tx in passos_m) +
            '</ul></div>' + '<div class="mentorx__card"><h3>O dossiê</h3><div class="dossie dossie--lado">' +
            "".join(f'<div class="dos"><b>{e(n)}</b><span>{e(t)}</span></div>' for n, t, x in DOSSIE) + '</div><p><a href="aula5.html#a5-ativ">Ver o dossiê completo na estação da Aula 5</a></p></div>'
            '<div class="mentorx__card"><h3>Reserva</h3><p>As mensagens são processadas pela API da Anthropic e ficam registradas na planilha privada da disciplina, aberta apenas ao Gino Terentim. Não traga para a conversa dados reais e reservados da sua organização.</p></div></aside></div>')


def mentoria_html():
    return ('<section class="capa" style="--tom:#E5662C"><p class="capa__k">AO LONGO DA DISCIPLINA</p><h1>Dúvidas para o <em>Gino Terentim</em></h1>'
            '<p class="capa__l">Pergunte sobre os conceitos e as atividades da disciplina. A resposta volta para a sua página do workbook e para o seu e-mail.</p></section>'
            '<section class="bloco bloco--abre"><div class="abas" role="tablist" aria-label="Dúvidas para o Gino Terentim">'
            f'<button type="button" class="aba" role="tab" id="aba-nova" aria-controls="painel-nova" aria-selected="true" data-aba="nova">{icone("message-square-plus", "currentColor", 22, 2)}Nova dúvida</button>'
            f'<button type="button" class="aba" role="tab" id="aba-enviadas" aria-controls="painel-enviadas" aria-selected="false" tabindex="-1" data-aba="enviadas">{icone("inbox", "currentColor", 22, 2)}Dúvidas enviadas<span class="selo-n" data-naolidas-aba hidden></span></button></div>'
            '<div class="aba__painel" role="tabpanel" id="painel-nova" aria-labelledby="aba-nova" data-painel-aba="nova">'
            '<h2>Como <em>perguntar</em></h2><ol class="passos">'
            '<li>Entre no workbook com o e-mail da matrícula e o seu código de quatro números.</li>'
            '<li>Em cada atividade, use o botão <b>Perguntar ao Gino Terentim sobre esta atividade</b>. Para uma dúvida geral, use o botão abaixo.</li>'
            '<li>A resposta aparece na aba <b>Dúvidas enviadas</b> e junto da atividade, e chega no seu e-mail. No menu, o item Mentoria mostra quantas respostas você ainda não leu.</li></ol>'
            + caixa_duvida("Dúvida geral", "Escrever uma dúvida geral") +
            '<div class="cards3"><div><b>Reserva</b><p>As dúvidas ficam na planilha privada da disciplina, aberta apenas ao Gino Terentim. Use o papel das pessoas, e não o nome.</p></div>'
            '<div><b>Uma boa pergunta</b><p>Traz o contexto, o que você já tentou e o ponto exato da dúvida.</p></div>'
            '<div><b>Os outros canais</b><p>A aula ao vivo e os canais do MBA continuam abertos; esta página reúne as dúvidas das atividades.</p></div></div>'
            '<article class="regua"><h3>Exemplo de pergunta, apenas ilustrativo</h3><p>“Na ficha de medição, o benefício da minha iniciativa é a redução de retrabalho, mas não existe registro de retrabalho hoje. '
            'Posso usar o número de chamados reabertos como proxy, ou isso mede outra coisa?”</p></article></div>'
            '<div class="aba__painel" role="tabpanel" id="painel-enviadas" aria-labelledby="aba-enviadas" data-painel-aba="enviadas" hidden>'
            '<h2>As suas <em>dúvidas</em></h2><p class="aba__nota">Cada resposta nova chega com o selo <b>Nova</b> e passa a constar como lida quando você abre esta aba.</p>'
            '<div class="duvidas__todas" data-duvidas-todas></div></div></section>')


def painel_html():
    return ('<section class="capa" style="--tom:#2A211C"><p class="capa__k">ÁREA DO PROFESSOR</p><h1>Painel de <em>dúvidas</em></h1>'
            '<p class="capa__l">As dúvidas da turma chegam aqui em tempo real. A resposta aparece no workbook do aluno e vai para o e-mail dele.</p></section>'
            '<section class="bloco bloco--abre painel">'
            '<div class="painel__entrada" data-p-entrada><label class="duvidas__l">Chave do painel<input type="password" autocomplete="current-password" data-p-chave></label>'
            '<div class="duvidas__acoes"><button type="button" class="btn" data-p-entrar>Abrir o painel</button><button type="button" class="btn btn--sec" data-p-enviar-chave>Receber a chave no e-mail</button></div></div>'
            '<p class="duvidas__msg" data-p-msg aria-live="polite"></p>'
            '<div data-p-quadro hidden><div class="painel__topo"><div class="painel__n"><b data-p-ag>0</b><span>aguardando</span></div><div class="painel__n painel__n--ok"><b data-p-rp>0</b><span>respondidas</span></div>'
            '<div class="painel__f"><button type="button" class="chip-f" data-p-filtro="aguardando">Aguardando</button><button type="button" class="chip-f" data-p-filtro="respondidas">Respondidas</button><button type="button" class="chip-f" data-p-filtro="todas">Todas</button>'
            '<select data-p-enc><option value="0">Todas as aulas</option>' + "".join(f'<option value="{k}">Aula {k}</option>' for k in range(1, 7)) + '</select></div>'
            '<div class="painel__h"><span data-p-hora></span><button type="button" class="btn btn--sec" data-p-sair>Sair</button></div></div>'
            '<div data-p-lista></div></div></section>')


MARTA_API = open(os.path.join(RAIZ, "marta_api.txt")).read().strip() if os.path.exists(os.path.join(RAIZ, "marta_api.txt")) else ""


def aovivo_html():
    tom = "#E5662C"
    def passo(n, t, x):
        return f'<div class="av-passo"><span class="av-passo__n">{n}</span><div><b>{t}</b><span>{x}</span></div></div>'
    pes = "".join(f'<div class="nota"><label for="av.pesos.{d}"><b>{e(n)}</b></label><input type="text" inputmode="numeric" id="av.pesos.{d}" data-k="av.pesos.{d}" data-peso placeholder="pontos"></div>'
                  for d, n in (("cliente", "Valor do cliente"), ("financeiro", "Valor financeiro"), ("capital", "Eficiência do capital"), ("risco", "Exposição a risco")))
    regua = "".join(f'<div class="sim-reg"><b>{e(n)}</b><span>{e(q)}</span><i>{e(r)}</i></div>' for n, q, r in (
        ("Valor do cliente", "Quanto sobe o índice de valor percebido?", "1: abaixo de 7 · 3: de 7 a 8,5 · 5: acima de 8,5"),
        ("Valor financeiro", "Qual o VPL em cinco anos, a 12% ao ano?", "1: negativo · 3: de 0 a R$ 2 mi · 5: acima de R$ 2 mi"),
        ("Eficiência do capital", "Quanto retorna cada real investido (ROI)?", "1: abaixo de 25% · 3: de 25% a 45% · 5: acima de 45%"),
        ("Exposição a risco", "Qual a perda esperada (VME), em %?", "1: acima de 20% · 3: de 10% a 20% · 5: abaixo de 10%")))
    salas = "".join(f"<option>Sala {i}</option>" for i in range(1, 21))
    o = (f'<section class="capa capa--foto" style="--tom:{tom};--foto:url({img_url("e4.jpg")})"><p class="capa__k">AULA AO VIVO · ESCRITÓRIO DE GESTÃO DE VALOR (VMO)</p>'
         '<h1>O comitê de portfólio <em>da Rota Azul</em></h1>'
         '<p class="capa__l">O portfólio que vocês aprovariam é o melhor que R$ 25 milhões podem comprar?</p></section>')
    o += ('<section class="bloco bloco--abre"><h3>Como esta estação funciona</h3><ol class="como">'
          f'<li><span class="disco" style="--tom:#B04A1C">{icone("users", tam=22)}</span><span><b>Uma pessoa por sala</b>Uma pessoa do grupo entra no workbook e compartilha a tela na sala do Zoom. O registro fica gravado na página dela.</span></li>'
          f'<li><span class="disco" style="--tom:#35608F">{icone("layout-grid", tam=22)}</span><span><b>O portfólio na tela</b>O grupo clica nas iniciativas e vê, na régua do caixa, quanto dos R$ 25 milhões já usou. O workbook bloqueia o que não cabe.</span></li>'
          f'<li><span class="disco" style="--tom:#2F6B6F">{icone("chart-scatter", tam=22)}</span><span><b>Três etapas</b>O serviço do PMO, a seleção do portfólio e, aberta quando o Gino Terentim pedir, a comparação com a fronteira eficiente.</span></li></ol>'
          + barra() + '</section>')
    o += f'<section class="bloco" style="--tom:{tom}" data-av>'
    o += passo(1, "Identifiquem o grupo", "A sala do Zoom e os nomes de quem participa.")
    o += (f'<div class="av-grupo"><div class="campo"><label for="av.sala"><b>Sala</b></label><select id="av.sala" data-k="av.sala"><option></option>{salas}</select></div>'
          '<div class="campo"><label for="av.integrantes"><b>Integrantes</b></label><input type="text" id="av.integrantes" data-k="av.integrantes" placeholder="Nomes de quem está na sala"></div></div>')
    o += '<div class="av-etapa"><span>ETAPA 1 · O SERVIÇO DO PMO</span><i></i></div>'
    falas = ["Parem de medir o que a empresa entrega e comecem a medir o que o cliente recebe.",
             "A minha maior dor é esta: não tenho dados que mostrem se estamos fazendo o melhor investimento, o melhor uso dos recursos.",
             "Tenho R$ 25 milhões para este ciclo e quinze iniciativas que pedem R$ 129 milhões.",
             "Durante três anos o relatório foi uma parede de verde: 96% dos projetos no prazo. E perdemos 18% dos passageiros pagantes.",
             "A concessão vence em 2028, e a prefeitura exige NPS de 55. Hoje estamos em 32."]
    o += ('<div class="mt-card"><img class="mt-card__av" src="img/marta.svg" alt="Marta Siqueira"><div><b>Marta Siqueira</b><span>Diretora-presidente da Rota Azul · 52 anos · engenheira civil, 20 anos de empresa</span>'
          '<p>A cliente do escritório. Leiam o que ela já disse e, depois, conversem com ela.</p></div></div>'
          '<div class="mt-falas">' + "".join(f'<div class="mt-fala"><img src="img/marta.svg" alt=""><p>“{e(f)}”</p></div>' for f in falas) + '</div>')
    chips = ["O que a senhora precisa decidir neste ciclo?", "Qual é a sua maior dificuldade hoje?", "Como a senhora saberia que o dinheiro foi bem investido?", "O que deu errado nos últimos três anos?"]
    chips = [c.replace("O que deu errado", "O que não funcionou") for c in chips]
    o += passo(2, "Conversem com a Marta", "Ela responde só com o que está no estudo de caso, igual para todos os grupos. Perguntem sobre o trabalho dela, as dores e os ganhos que espera.")
    o += (f'<div class="zap mt-zap" data-marta data-api="{e(MARTA_API)}">'
          '<header class="zap__topo"><img class="zap__av mt-av" src="img/marta.svg" alt=""><div><b>Marta Siqueira</b><i data-marta-status>on-line · presidente da Rota Azul</i></div><button type="button" class="zap__limpar" data-marta-limpar>Limpar conversa</button></header>'
          '<div class="zap__fundo" data-marta-lista aria-live="polite"></div>'
          '<div class="zap__chips" data-marta-chips>' + "".join(f'<button type="button" data-chip="{e(c)}">{e(c)}</button>' for c in chips) + '</div>'
          '<form class="zap__barra" data-marta-form><textarea rows="1" placeholder="Escreva para a Marta" aria-label="A mensagem do grupo"></textarea>'
          f'<button type="submit" aria-label="Enviar">{icone("send-horizontal", "#FFFFFF", 20, 2)}</button></form></div>'
          '<input type="hidden" data-k="av.marta" aria-label="A Conversa com a Marta">')
    for n, (k, t, x, ph) in enumerate((
            ("av.job", "O trabalho a realizar (Jobs to Be Done)", "O que a Marta precisa conseguir fazer, com as palavras dela.", "A Marta precisa..."),
            ("av.dores", "As dores", "O que hoje atrapalha, arrisca ou custa caro para ela nesse trabalho.", "Hoje, ..."),
            ("av.ganhos", "Os ganhos", "O que ela ganharia, e como perceberia, se o trabalho fosse bem feito.", "Ela ganharia...")), 3):
        o += passo(n, t, x)
        o += f'<div class="campo"><textarea id="{k}" data-k="{k}" rows="3" aria-label="{e(t)}" placeholder="{e(ph)}"></textarea></div>'
    funcoes = ["Apoiar o Planejamento de Projetos", "Executar Tarefas Especializadas para os Gerentes de Projetos", "Gerenciar Alocação de Recursos entre Projetos",
               "Gerenciar Interface com os Clientes dos Projetos", "Gerenciar Mudanças e Transformações Organizacionais", "Gerenciar Pessoas em Projetos",
               "Gerenciar Projetos ou Programas", "Gerenciar os Stakeholders dos Projetos", "Conduzir Auditoria de Projetos", "Gerenciar a Documentação dos Projetos",
               "Gerenciar Banco de Dados de Lições Aprendidas", "Realizar Benchmarking", "Gerenciar Reuniões de Lições Aprendidas", "Promover o Gerenciamento de Projetos na Organização",
               "Prover Mentoring para os Gerentes de Projetos", "Prover Treinamento e Desenvolvimento de Competências para Projetos",
               "Prover Ferramentas e Sistemas de Informação para o Gerenciamento de Projetos", "Prover Metodologia de Gerenciamento de Projetos",
               "Monitorar e Controlar o Desempenho de Projetos", "Prover Relatório de Desempenho de Projetos ou Programas para a Alta Administração",
               "Prover Quadro Estratégico de Projetos", "Apoiar a Definição do Portfólio de Projetos", "Gerenciar Benefícios de Projetos ou Programas",
               "Monitorar o Desempenho do Portfólio", "Participar do Planejamento Estratégico", "Prover Aconselhamento à Alta Administração na Tomada de Decisão Executiva"]
    o += passo(6, "O serviço do PMO e a medida de sucesso", "Peçam a recomendação: a IA lê o trabalho, as dores e os ganhos e indica funções da lista do PMO Value Ring. O grupo decide qual serviço oferecer e como medir o sucesso.")
    o += ('<div class="sv" data-sv><button type="button" class="btn btn--grande" data-sv-pedir>Recomendar serviços para a Marta</button><p class="dica" data-sv-msg aria-live="polite"></p><div data-sv-res></div>'
          '<input type="hidden" data-k="av.recom" aria-label="A Recomendação da IA"></div>'
          '<div class="campo"><label for="av.servico"><b>O Serviço Escolhido</b></label><select id="av.servico" data-k="av.servico"><option></option>'
          + "".join(f'<option>{i}. {e(f)}</option>' for i, f in enumerate(funcoes, 1)) + '</select></div>'
          '<div class="campo"><label for="av.medida"><b>A Medida de Sucesso</b></label><textarea id="av.medida" data-k="av.medida" rows="2" placeholder="A Marta vai saber que o serviço funcionou quando..."></textarea></div>'
          '<details class="pontos"><summary>As 26 funções do PMO, pela pesquisa de Hobbs e Aubry com 500 PMOs</summary><ol class="sv-lista">'
          + "".join(f'<li>{e(f)}</li>' for f in funcoes) + '</ol><p class="dica">Fonte: Pinto, A. Definindo as funções do PMO. PMO Global Alliance, PMO Value Ring, 2017; Hobbs, B.; Aubry, M. Project Management Journal, 38(1), 2007.</p></details>')
    o += '<div class="av-etapa" style="margin-top:30px"><span>ETAPA 2 · O COMITÊ DECIDE</span><i></i></div>'
    o += passo(7, "Leiam os números das 15 iniciativas", "Investimento, VPL em cinco anos a 12% ao ano, ROI e dependências, como no caso.")
    o += '<div data-av-tab></div>'
    o += passo(8, "Montem o portfólio de até R$ 25 milhões", "Cliquem nas iniciativas. A régua mostra quanto do caixa já foi usado. O workbook bloqueia o que não cabe, o que depende de outra ainda fora e o que exclui uma já escolhida.")
    o += '<div data-av-cons1></div><div data-av-tot1></div><input type="hidden" data-k="av.p1" aria-label="O Portfólio da Etapa 2"><input type="hidden" data-k="av.formulas" aria-label="A Fórmula Escolhida"><input type="hidden" data-k="av.etapa2" aria-label="Etapa 3">'
    o += passo(9, "Escrevam a justificativa à Marta Siqueira", "O que entra, o que fica de fora e qual critério decidiu.")
    o += '<div class="campo"><textarea id="av.just1" data-k="av.just1" rows="4" aria-label="A Justificativa da Etapa 2" placeholder="O portfólio aprovado, o que ficou de fora e o critério que decidiu."></textarea></div>'
    o += '<div class="av-abrir" data-av-e2-abrir><p>A Etapa 3 abre quando o Gino Terentim pedir.</p><button type="button" class="btn btn--grande" data-av-abrir2>Abrir a Etapa 3</button></div>'
    o += '<div data-av-e2 hidden><div class="av-etapa" style="margin-top:30px"><span>ETAPA 3 · O COMITÊ REAVALIA</span><i></i></div>'
    o += ('<div class="av-vr"><b>A reavaliação acontece no sistema da fronteira eficiente, junto com o professor.</b> '
          'Abram o sistema de portfólio da Rota Azul, selecionem todas as 15 iniciativas, informem o caixa de R$ 25 milhões e peçam à fronteira eficiente que calcule. '
          '<br><a href="https://7scollab-d4ts4gda.manus.space/iniciativas?token=RTAZUL" target="_blank" rel="noopener"><b>Abrir o sistema de portfólio (fronteira eficiente)</b></a></div>')
    o += passo(10, "Selecionem no sistema todas as iniciativas e o caixa de R$ 25 milhões", "Marquem as 15 iniciativas, informem R$ 25 milhões, peçam à fronteira eficiente que calcule e acompanhem a simulação com o professor.")
    o += passo(11, "Respondam", "O portfólio calculado pela fronteira foi o mesmo que o grupo selecionou na Etapa 2? O valor gerado pelo portfólio ainda é o mesmo quando comparamos os projetos entre si?")
    o += '<div class="campo"><textarea id="av.valor" data-k="av.valor" rows="3" aria-label="O Valor do Portfólio" placeholder="O que coincidiu, o que mudou e por quê, com o que o sistema mostrou."></textarea></div>'
    o += passo(12, "Decidam: manter ou ajustar", "Com o que o sistema mostrou sobre retorno e risco do conjunto.")
    o += '<div class="campo"><label for="av.decisao"><b>A Decisão do Comitê</b></label><select id="av.decisao" data-k="av.decisao"><option></option><option>Manter o portfólio da Etapa 2</option><option>Ajustar o portfólio</option></select></div>'
    o += passo(13, "Reescrevam a justificativa à Marta Siqueira, agora com o risco", "O que mudou entre a primeira e a segunda seleção, e por quê.")
    o += '<div class="campo"><textarea id="av.just2" data-k="av.just2" rows="4" aria-label="A Justificativa da Etapa 3" placeholder="O que mudou, retorno esperado, risco e o motivo da decisão."></textarea></div></div>'
    o += '<p class="fonte">Dados do caso Rota Azul, fictício, idênticos aos do sistema de portfólio da disciplina. Serviço do PMO: PMI, Project Management Offices: A Practice Guide (2025), PMO Value Ring. Seleção sob risco: Markowitz, Portfolio Selection, Journal of Finance (1952).</p></section>'
    o += '<section class="bloco">' + barra() + '</section>'
    return o


if PROF:
    MARCA = "data:image/png;base64," + base64.b64encode(open(os.path.join(RAIZ, "src", "logo-gt-mark.png"), "rb").read()).decode()
    corpo = ('<section class="capa" style="--tom:#E5662C"><p class="capa__k">VERSÃO DO PROFESSOR · AULAS 1 A 6</p>'
             '<h1>Escritório de <em>Gestão de Valor</em></h1><p class="capa__l">O mesmo workbook da turma, com a condução e as respostas de cada atividade. '
             'Arquivo único, para uso fora da internet. Não publicar.</p></section>')
    for s in ESTACOES:
        corpo += estacao_html(s)
    os.makedirs(os.path.join(RAIZ, "professor"), exist_ok=True)
    nome = f"VMO_Workbook_Professor_{VERSAO}.html"
    open(os.path.join(RAIZ, "professor", nome), "w", encoding="utf-8").write(pagina("VMO · Workbook · Versão do professor", corpo, "prof", fontes(True)))
    print("professor ok", nome)
else:
    MARCA = "logo-gt-mark.png"
    D = os.path.join(RAIZ, "docs")
    shutil.rmtree(D, ignore_errors=True); os.makedirs(os.path.join(D, "fonts"))
    for f in os.listdir(os.path.join(RAIZ, "src", "fonts")):
        shutil.copy(os.path.join(RAIZ, "src", "fonts", f), os.path.join(D, "fonts", f))
    shutil.copy(os.path.join(RAIZ, "src", "logo-gt-mark.png"), D)
    shutil.copytree(os.path.join(RAIZ, "src", "img"), os.path.join(D, "img"))
    shutil.copytree(os.path.join(RAIZ, "src", "materiais"), os.path.join(D, "materiais"))
    if os.path.exists(os.path.join(D, "simulador.html")):
        os.remove(os.path.join(D, "simulador.html"))
    open(os.path.join(D, ".nojekyll"), "w").close()
    F = fontes(False)
    def grava(nome, titulo, corpo, pg, js="", n=0):
        open(os.path.join(D, nome), "w", encoding="utf-8").write(pagina(titulo, corpo, pg, F, js, n))
    grava("index.html", "VMO · Workbook digital", index_html(), "index")
    grava("antes.html", "VMO · Antes da primeira aula", antes_html(), "antes")
    for s in ESTACOES:
        grava(f"aula{s['n']}.html", f"VMO · Aula {s['n']}", estacao_html(s), f"aula{s['n']}", n=s["n"])
    grava("aovivo.html", "VMO · Aula ao vivo · O comitê de portfólio", aovivo_html(), "aovivo", n=4)
    with open(os.path.join(RAIZ, "src", "professor_aovivo.html"), encoding="utf-8") as f_:
        with open(os.path.join(D, "professor-aovivo.html"), "w", encoding="utf-8") as g_:
            g_.write(f_.read().replace("{{API}}", MARTA_API))
    grava("trabalho-final.html", "VMO · Trabalho final", trabalho_html(), "trabalho-final")
    grava("mentoria.html", "VMO · Mentoria", mentoria_html(), "mentoria")
    grava("painel.html", "Painel de dúvidas · VMO", painel_html(), "painel", PAINEL_JS)
    grava("diretor-financeiro.html", "VMO · Conversa com o diretor financeiro", irineu_html(), "diretor-financeiro",
          open(os.path.join(RAIZ, "src", "mentor.js"), encoding="utf-8").read(), n=5)
    print("site ok:", sorted(os.listdir(D)))

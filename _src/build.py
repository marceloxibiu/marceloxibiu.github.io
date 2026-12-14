#!/usr/bin/env python3
"""Gera o site.  Produção: python3 _src/build.py   |  Prévia: python3 _src/build.py --preview PASTA
Artigo novo: um .md em _src/artigos. Com 'rascunho: sim' ele só aparece na prévia."""
import sys, json, re, shutil, html, math, urllib.parse as up, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT/'_src'
PREVIEW = '--preview' in sys.argv
OUT = pathlib.Path(sys.argv[sys.argv.index('--preview')+1]).resolve() if PREVIEW else ROOT
URL = 'https://marcelocoutinho.net.br'
MAPS = 'https://www.google.com/maps/search/?api=1&query=CLSW+301+Bloco+A+Edif%C3%ADcio+Espa%C3%A7o+Vip+Bras%C3%ADlia'
IG = 'https://www.instagram.com/marcelocoutinho.psi'
LI = 'https://www.linkedin.com/in/marcelo-coutinho-335b4496'
ADS = 'AW-819923653'
esc = lambda s: html.escape(s, quote=True)

def md(text):
    out=[]
    for block in re.split(r'\n\s*\n', text.strip()):
        if block.startswith('## '): out.append(f'<h2>{esc(block[3:])}</h2>')
        elif block.startswith('- '): out.append('<ul>'+''.join(f'<li>{esc(l[2:])}</li>' for l in block.splitlines())+'</ul>')
        else: out.append(f'<p>{esc(block)}</p>')
    return '\n'.join(out)

ARTS=[]
for f in sorted((SRC/'artigos').glob('*.md')):
    head, body = f.read_text().split('\n\n',1)
    a = dict(l.split(': ',1) for l in head.splitlines())
    a.update(slug=f.stem, body=body, draft=a.get('rascunho')=='sim', min=max(1,math.ceil(len(body.split())/200)))
    if PREVIEW or not a['draft']: ARTS.append(a)
TEAM = json.loads((SRC/'equipe.json').read_text())

def wa(msg): return 'https://wa.me/5561993136993?text='+up.quote(msg,safe='')
GERAL = 'Olá, Marcelo! Vi seu site e gostaria de agendar uma consulta de avaliação. Podemos conversar sobre valores e horários?'
def svc(tipo, onde, origem='site'):
    if origem=='ig': return f'Olá, Marcelo! Vim pelo Instagram e gostaria de agendar {tipo} {onde}.'
    extra = 'online' if onde=='on-line' else 'presencial, no consultório do Sudoeste'
    return f'Olá, Marcelo! Vi seu site e gostaria de agendar uma consulta de avaliação para {tipo} {extra}. Podemos conversar sobre valores e horários?'

class Page:
    def __init__(s, path): s.path=path; s.depth=path.count('/')
    def rel(s, target):
        "Caminho relativo: '' é a raiz; pastas terminam em /"
        frag=''
        if target.startswith('#'): return target
        if '#' in target: target,frag=target.split('#'); frag='#'+frag
        pre='../'*s.depth
        if target=='' or target.endswith('/'):
            if PREVIEW: return pre+target+'index.html'+frag
            return (pre+target or './')+frag
        return pre+target+frag
    def img(s, name, alt, w, h, sizes, big, lazy=True, cls=''):
        extra='loading="lazy" decoding="async"' if lazy else 'fetchpriority="high"'
        return f'<img {extra} src="{s.rel(f"img/web/{name}-{big}.webp")}" srcset="{s.rel(f"img/web/{name}-480.webp")} 480w, {s.rel(f"img/web/{name}-{big}.webp")} {big}w" sizes="{sizes}" width="{w}" height="{h}" alt="{esc(alt)}">'
    def btn(s, label, target, cls=''): return f'<a class="btn {cls}" href="{s.rel(target)}">{label}</a>'
    def wbtn(s, label, msg, cls=''): return f'<a class="btn {cls}" href="{wa(msg)}" target="_blank" rel="noopener">{label}</a>'

def faq(items): return ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in items)
def faq_ld(items): return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in items]}
ORG={"@type":"ProfessionalService","@id":URL+"/#clinica","name":"Clínica Marcelo Coutinho","url":URL+"/","image":URL+"/img/og.jpg","logo":URL+"/img/marca/logo-completa.png","telephone":"+55 61 99313-6993","address":{"@type":"PostalAddress","streetAddress":"CLSW 301, Bloco A, Edifício Espaço Vip, sala 118","addressLocality":"Brasília","addressRegion":"DF","postalCode":"70673-601","addressCountry":"BR"},"areaServed":"Brasília, DF","sameAs":[IG,LI],"founder":{"@type":"Person","name":"Marcelo de Oliveira Coutinho","jobTitle":"Psicólogo","identifier":"CRP 01/18540"}}

def render(path, title, desc, main, ld=(), current='', noindex=False):
    p=Page(path); main=main(p)
    nav=[('Início',''),('Sobre','quem-sou/'),('Terapia de casal','terapia-de-casal/'),('Psicoterapia individual','terapia-individual/'),('Nossa equipe','equipe/')]+([('Reflexões','reflexoes/')] if ARTS else [])+[('Contato','#contato')]
    def link(n,t):
        cur=' aria-current="page"' if t==current and t!='#contato' else ''
        return f'<a href="{p.rel(t)}"{cur}>{n}</a>'
    menu=''.join(link(*x) for x in nav)
    canon=URL+'/'+path
    graph={"@context":"https://schema.org","@graph":[ORG,*ld]}
    robots='<meta name="robots" content="noindex,nofollow">' if PREVIEW or noindex else ''
    strip='<div class="strip" role="note">Prévia para avaliação. Nada aqui está publicado e o WhatsApp não é aberto.</div>' if PREVIEW else ''
    page=f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">{robots}
<meta name="theme-color" content="#09283F">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{URL}/img/og.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{p.rel('img/marca/avatar-perfil-azul.png')}">
<link rel="preload" href="{p.rel('assets/fonts/lora-latin-500-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p.rel('assets/site.css')}">
<script>document.documentElement.classList.add('js')</script>
<script type="application/ld+json">{json.dumps(graph,ensure_ascii=False).replace('<','\\u003c')}</script>
</head><body>
<a class="skip" href="#conteudo">Ir para o conteúdo</a>{strip}
<header class="top"><div class="bar">
<a class="brand" href="{p.rel('')}"><img src="{p.rel('img/web/logo-completa.webp')}" width="232" height="36" alt="Marcelo Coutinho, Psicologia e Saúde Mental. Página inicial"></a>
<button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu"><i></i><i></i><i></i></button>
<nav class="menu" id="menu" aria-label="Principal">{menu}<a class="btn" href="{p.rel('#contato')}">Agendar consulta</a></nav>
</div></header>
<main id="conteudo">
{main}
{contato(p)}
</main>
<footer><div class="wrap"><div class="foot">
<div><img loading="lazy" src="{p.rel('img/web/logo-completa-branca.webp')}" width="240" height="37" alt="Marcelo Coutinho, Psicologia e Saúde Mental"><p>Marcelo de Oliveira Coutinho<br>Psicólogo, CRP 01/18540</p></div>
<div><p>Clínica Marcelo Coutinho<br>CLSW 301, Bloco A, Edifício Espaço Vip, sala 118<br>Sudoeste, Brasília, DF, CEP 70673-601</p><a href="{MAPS}" target="_blank" rel="noopener">Ver no Google Maps</a></div>
<ul><li><a href="{wa(GERAL)}" target="_blank" rel="noopener">WhatsApp (61) 99313-6993</a></li><li><a href="{IG}" target="_blank" rel="noopener">Instagram @marcelocoutinho.psi</a></li><li><a href="{LI}" target="_blank" rel="noopener">LinkedIn</a></li><li><a href="{p.rel('abordagem/')}">Abordagem clínica</a></li><li><a href="{p.rel('privacidade/')}">Privacidade e dados</a></li></ul>
</div><div class="foot-end"><span>© {datetime.date.today().year} Marcelo Coutinho</span><span>Este site não é um canal de emergência. Em risco imediato, ligue 192 (SAMU) ou 188 (CVV).</span><button class="linkbtn" type="button" data-cookies>Preferências de cookies</button></div></div></footer>
<a class="wa" href="{wa(GERAL)}" target="_blank" rel="noopener" aria-label="Falar pelo WhatsApp"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l1.7-4.6A8.5 8.5 0 1 1 8 19.5z"/></svg></a>
<div class="consent" hidden role="region" aria-label="Cookies"><p>Usamos um cookie de medição do Google Ads, somente se você permitir, para saber se os anúncios funcionam. <a href="{p.rel('privacidade/')}">Saiba mais</a>.</p><button class="btn ghost" type="button" data-consent="nao">Recusar</button><button class="btn ghost" type="button" data-consent="sim">Permitir</button></div>
<script src="{p.rel('assets/site.js')}"></script>
</body></html>'''
    d=OUT/path; d.mkdir(parents=True,exist_ok=True); (d/'index.html').write_text(page)

def contato(p):
    b=lambda l,t,o,c='': p.wbtn(l,svc(t,o),c)
    casal=b('Terapia de casal presencial','terapia de casal','presencial')+b('Terapia de casal online','terapia de casal','on-line','ghost')
    ind=b('Psicoterapia individual presencial','terapia individual','presencial')+b('Psicoterapia individual online','terapia individual','on-line','ghost')
    if p.path=='terapia-de-casal/':
        h,t,btns='Vocês não precisam esperar que a relação chegue ao limite para procurar ajuda.','A terapia de casal pode oferecer um espaço para compreender o que está acontecendo e avaliar novas possibilidades para a relação.',casal
    elif p.path=='terapia-individual/':
        h,t,btns='Você pode começar pelo que consegue dizer hoje.','Não é necessário chegar com um diagnóstico nem com a história organizada.',ind
    else:
        h,t,btns='Você não precisa ter todas as respostas para começar.','A psicoterapia pode ser um espaço para compreender o que está acontecendo, reconhecer o que precisa ser cuidado e construir novas possibilidades.',casal+ind
    return f'<section class="navy center" id="contato"><div class="wrap narrow"><h2>{h}</h2><p class="lead">{t}</p><div class="actions">{btns}</div><p style="margin-top:22px;font-size:.85rem">O contato é feito pelo WhatsApp. Não é preciso contar detalhes pessoais na primeira mensagem.</p></div></section>'

def cards(p, arts):
    return '<div class="cards">'+''.join(f'<a class="card" href="{p.rel(f"reflexoes/{a["slug"]}/")}">{p.img(a["capa"],"",960,720,"(max-width:560px) 100vw, 360px",960)}'+('<span class="draft">Rascunho demonstrativo</span>' if a['draft'] else '')+f'<h3>{esc(a["titulo"])}</h3><p>{esc(a["resumo"])}</p><span class="meta">{esc(a["categoria"])} · {a["min"]} min de leitura</span></a>' for a in arts)+'</div>'

STEPS=[('Primeiro contato','Você chama no WhatsApp e recebe as informações sobre agenda, formatos e valores.'),('Sessão inicial','A primeira consulta é sempre comigo. Escuto o que trouxe você até aqui.'),('Avaliação e objetivos','Fazemos a avaliação clínica, definimos objetivos e indico o profissional mais adequado.'),('Estratégias','Construímos um caminho ajustado à sua história e à sua rotina.'),('Acompanhamento','Revisamos o processo ao longo do tempo e ajustamos o que for preciso.')]
def steps(items, cls=''): return f'<ol class="steps {cls}">'+''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a,b in items)+'</ol>'
def rooms(p):
    alts=['Sala de atendimento com mesa de madeira e poltrona azul','Sala de terapia com sofá verde e poltronas','Sala de atendimento com duas poltronas azuis','Recepção e sala de espera']
    return '<div class="rooms">'+''.join(p.img(f'consultorio-{i}',a,960,720,'(max-width:1000px) 50vw, 270px',960) for i,a in enumerate(alts,1))+'</div>'

HOME_FAQ=[('Terapia de casal é só para casais em crise?','Não. Muitos chegam em um momento difícil, mas a terapia também ajuda a melhorar a comunicação e cuidar do vínculo antes que o desgaste cresça.'),('Preciso saber se quero casal ou individual?','Não. A primeira consulta serve justamente para compreender a demanda e indicar o percurso mais adequado.'),('O atendimento é sigiloso?','O sigilo profissional é um dever previsto no Código de Ética. As exceções são restritas, seguem a lei e o Código, e são explicadas no início.'),('Atende por plano de saúde?','Não, o atendimento é particular. Emito recibo, que pode ser apresentado ao plano para pedido de reembolso, se o seu contrato permitir.')]

def home(p):
    refl = f'<section><div class="wrap"><span class="kicker">Reflexões</span><h2>Reflexões sobre a vida e os relacionamentos</h2>{cards(p,ARTS[:3])}<p style="margin-top:28px"><a class="more" href="{p.rel("reflexoes/")}">Ver todas as reflexões</a></p></div></section>' if ARTS else ''
    return f'''
<section class="hero"><div class="wrap hero-grid"><div>
<span class="kicker">Psicoterapia individual e terapia de casal</span>
<h1>Compreender o que você sente é importante. <em>Transformar o que faz você sofrer também.</em></h1>
<p class="lead">Para quem deseja compreender sua história, atravessar dificuldades e construir relações mais saudáveis.</p>
<div class="actions">{p.btn('Agendar primeira consulta','#contato')}{p.btn('Conhecer os atendimentos','#atendimentos','ghost')}</div>
<ul class="facts"><li>Mais de 20 anos de atuação profissional</li><li>Mestre em Psicologia e Educação</li><li>Psicólogo, CRP 01/18540</li><li>Sudoeste, Brasília, e online</li></ul>
</div><div class="frame">{p.img('foto-hero','Marcelo Coutinho, psicólogo, de camisa polo preta e braços cruzados',800,1000,'(max-width:820px) 90vw, 400px',800,lazy=False)}</div></div></section>

<section id="atendimentos" style="padding-top:8px"><div class="wrap paths">
<div class="path primary"><h2>Terapia de casal</h2><p>Para casais que desejam recuperar a conexão, melhorar a comunicação, reconstruir a confiança ou compreender o futuro da relação.</p>{p.btn('Conheça a terapia de casal','terapia-de-casal/')}</div>
<div class="path"><h2>Psicoterapia individual</h2><p>Para quem deseja compreender suas emoções, modificar padrões de comportamento e construir uma relação mais saudável consigo e com os outros.</p>{p.btn('Conheça a psicoterapia individual','terapia-individual/','ghost')}</div>
</div></section>

<section class="sand"><div class="wrap split wide-text"><div class="frame">{p.img('foto-sobre','Marcelo Coutinho sorrindo, sentado, de camisa azul-marinho',800,800,'(max-width:820px) 90vw, 400px',800)}</div><div>
<span class="kicker">Prazer, Marcelo</span><h2>Escuta que acolhe, conversa que é honesta</h2>
<p>Sou psicólogo clínico e mestre em Psicologia e Educação. Há mais de 20 anos trabalho ouvindo histórias, primeiro também no campo da educação e, desde 2007, na clínica.</p>
<p>Acredito em uma terapia sem julgamentos e, ao mesmo tempo, verdadeira. Recebo você como está e, a partir de uma avaliação clínica criteriosa, ajudo a compreender sua história, reconhecer padrões e construir outros caminhos.</p>
<p>Tenho especial dedicação à terapia de casal e sou fundador da Clínica Marcelo Coutinho.</p>
<a class="more" href="{p.rel('quem-sou/')}">Conhecer minha trajetória</a></div></div></section>

<section><div class="wrap"><span class="kicker">O que orienta meu trabalho</span><h2>Quatro compromissos</h2><div class="pillars">
<div><h3>Acolhimento sem julgamento</h3><p>Você não precisa esconder suas fragilidades para ser respeitado.</p></div>
<div><h3>Honestidade terapêutica</h3><p>Cuidar também significa ajudar você a enxergar o que precisa mudar.</p></div>
<div><h3>Fundamentação científica</h3><p>Conhecimento psicológico aplicado à singularidade da sua história.</p></div>
<div><h3>Autonomia e transformação</h3><p>Desenvolver recursos para fazer escolhas mais conscientes e responsáveis.</p></div></div>
<p class="signature">Porque acolher é essencial, mas transformar também faz parte do cuidado.</p></div></section>

<section class="sand" id="como-funciona"><div class="wrap"><span class="kicker">Como funciona</span><h2>Do primeiro contato ao acompanhamento</h2>{steps(STEPS)}<p class="note">Cada percurso é singular. A duração e a frequência dependem das necessidades identificadas. As sessões têm 50 minutos.</p></div></section>

<section class="navy" id="equipe"><div class="wrap split"><div><span class="kicker">Nossa equipe</span><h2>Diferentes profissionais. O mesmo compromisso com o seu cuidado.</h2></div><div>
<p>A clínica nasceu da convicção de que cada pessoa merece um atendimento atento às suas necessidades e à sua singularidade.</p>
<p>A equipe é formada por profissionais que selecionei criteriosamente, com diferentes áreas de atuação, alinhamento técnico e ético e supervisão clínica contínua.</p>{p.btn('Conhecer a equipe','equipe/','ghost')}</div></div></section>

<section id="consultorio"><div class="wrap"><span class="kicker">O consultório</span><h2>Um espaço reservado para conversar com calma</h2><p class="lead">Um ambiente preparado para preservar sua privacidade, com acolhimento e cuidado profissional.</p>{rooms(p)}
<div class="access"><p><b>Presencial</b><br>CLSW 301, Bloco A, Edifício Espaço Vip, sala 118<br>Sudoeste, Brasília, DF<br><a class="more" href="{MAPS}" target="_blank" rel="noopener">Abrir no Google Maps</a></p><p><b>Online</b><br>Por vídeo, no Google Meet,<br>com o mesmo sigilo profissional.</p></div></div></section>
{refl}
<section class="sand"><div class="wrap narrow"><span class="kicker">Dúvidas frequentes</span><h2>Antes de começar</h2>{faq(HOME_FAQ)}</div></section>'''

CASAL_FAQ=[
('Quando procurar terapia de casal?','Quando conflitos se repetem, a distância aumenta, a confiança foi abalada ou existe uma decisão importante que os dois não conseguem conversar.'),
('Precisamos estar em crise para iniciar?','Não. A terapia também pode cuidar da comunicação, de transições como a chegada de filhos e do próprio vínculo.'),
('E se apenas um de nós quiser fazer terapia?','A terapia de casal depende da participação dos dois. Quem deseja começar pode iniciar um atendimento individual, voltado para as próprias questões na relação.'),
('O psicólogo vai decidir quem está certo?','Não. O trabalho não é julgar, e sim compreender o ciclo que se formou e a responsabilidade de cada um nele.'),
('A terapia pode ajudar depois de uma traição?','Pode oferecer um espaço para elaborar o que aconteceu, compreender consequências e decidir o que fazer. Não há como garantir reconciliação.'),
('É possível trabalhar intimidade e desejo?','Sim. São temas que podem ser conversados com cuidado. Quando houver indício de causa médica, recomendo também a avaliação do profissional de saúde competente.'),
('A terapia de casal pode ser online?','Sim, por vídeo, desde que cada um tenha um lugar reservado e conexão estável.'),
('A terapia garante que continuaremos juntos?','Não. O objetivo é ajudar o casal a escolher com mais consciência, seja para reconstruir, seja para encerrar com respeito.'),
('Como funciona a primeira sessão?','É uma conversa com os dois para conhecer a história, o momento atual, as expectativas e combinar como o processo acontecerá.'),
('Como funciona o sigilo nas sessões individuais?','Antes dessas sessões, combinamos o que permanece reservado e como tratar informações que afetem diretamente o processo do casal.'),
('Quanto tempo dura uma sessão?','Cerca de 50 minutos.'),
('Com que frequência acontecem os encontros?','Em geral, uma vez por semana no começo. A frequência é revista conforme a necessidade do casal.')]

def casal(p):
    themes=['Comunicação conjugal','Resolução de conflitos','Reconstrução da confiança','Infidelidade e suas consequências','Ciúmes e insegurança','Intimidade emocional e sexual','Desejo e conexão afetiva','Ressentimentos acumulados','Limites e individualidade','Responsabilidade afetiva','Projetos de vida','Parentalidade e conflitos familiares','Continuidade ou encerramento da relação']
    feel=['As conversas quase sempre terminam em discussões.','Vocês se amam, mas já não conseguem se entender.','A intimidade e o desejo diminuíram.','Uma traição abalou a confiança.','A rotina transformou o casal em uma equipe de tarefas.','Um dos dois está considerando a separação.','Existe amor, mas também um cansaço difícil de explicar.']
    return f'''
<section><div class="wrap split"><div><span class="kicker">Terapia de casal em Brasília e online</span><h1>Reconstruir o desejo, a confiança e o vínculo.</h1><div class="actions">{p.btn('Agendar terapia de casal','#contato')}{p.btn('Como funciona','#metodo','ghost')}</div></div>
<div><p class="lead">Nem sempre o amor acaba. Às vezes, ele fica encoberto pelo ressentimento, pela rotina, pelas frustrações e por conversas que nunca conseguiram acontecer.</p>
<p>Ao longo da minha experiência clínica, tenho acompanhado casais em diferentes momentos da vida conjugal, ajudando-os a compreender os padrões que os afastam, elaborar dores e construir novas possibilidades.</p>
<p>O trabalho começa com uma avaliação criteriosa da dinâmica do casal, que acolhe a história e as necessidades de cada um sem perder de vista a responsabilidade individual.</p>
<p>O objetivo não é simplesmente manter duas pessoas juntas, mas ajudá-las a construir uma relação mais consciente e verdadeira, ou a tomar decisões difíceis com maturidade e respeito.</p></div></div></section>
<section class="sand"><div class="wrap narrow"><h2>Talvez vocês estejam vivendo algo assim</h2><ul class="feel">{''.join(f'<li>{x}</li>' for x in feel)}</ul></div></section>
<section class="navy"><div class="wrap"><span class="kicker">Temas</span><h2>O que pode ser trabalhado</h2><p>A abordagem é a Terapia Cognitivo-Comportamental. Os dois falam e são ouvidos.</p><ul class="list">{''.join(f'<li>{x}</li>' for x in themes)}</ul></div></section>
<section id="metodo"><div class="wrap split" style="align-items:start"><div><span class="kicker">Método</span><h2>Como funciona a terapia de casal</h2><p>Esta é a estrutura que orienta o trabalho. Ela pode ser adaptada às necessidades de cada casal.</p><p>O desenvolvimento pessoal de cada parceiro também contribui para o desenvolvimento da relação.</p><p>Entre as sessões, há acompanhamento conforme combinado.</p></div><div>{steps([('Sessão inicial conjunta','Para conhecer a história e a dinâmica do casal.'),('Sessões individuais','Com cada parceiro, para aprofundar a avaliação. Os limites do sigilo são acordados antes.'),('Retorno às sessões conjuntas','Devolvemos o que foi compreendido e definimos prioridades.'),('Padrões e estratégias','Identificamos ciclos relacionais e experimentamos mudanças.'),('Avaliação contínua','Revisamos o percurso e os objetivos.')],'vertical')}</div></div></section>
<section class="sand"><div class="wrap narrow"><span class="kicker">Dúvidas frequentes</span><h2>Perguntas que costumam surgir</h2>{faq(CASAL_FAQ)}<p class="note"><b>Violência, coerção ou ameaça.</b> Nessas situações a terapia conjunta pode não ser indicada sem uma avaliação específica de segurança. Se houver risco, ligue 190. A Central de Atendimento à Mulher atende pelo 180.</p></div></section>'''

IND_FAQ=[('Como saber se preciso de psicoterapia?','Quando um sofrimento persiste, padrões se repetem, escolhas parecem travadas ou você deseja se compreender melhor. A primeira consulta ajuda a avaliar.'),('Como funciona a primeira sessão?','Você conta o que está vivendo, no seu ritmo. Explico como trabalho e indico o caminho que parece mais adequado.'),('Qual é a abordagem utilizada?','Trabalho com a Terapia Cognitivo-Comportamental, em diálogo com a Psicologia Cultural. Na equipe, a indicação considera a área de atuação de cada profissional.'),('Quanto tempo dura uma sessão?','Cerca de 50 minutos.'),('Qual é a frequência recomendada?','Geralmente semanal no início, com revisão conforme a necessidade.'),('Como funciona a psicoterapia online?','Por vídeo, no Google Meet. É preciso um lugar reservado, internet estável e, de preferência, fones de ouvido.'),('O atendimento é confidencial?','Há confidencialidade e sigilo profissional, conforme os princípios éticos e legais da Psicologia.'),('Preciso ter um diagnóstico para iniciar?','Não. Basta a disposição de olhar para o que está acontecendo.')]

def individual(p):
    themes=['Ansiedade','Dificuldades emocionais','Autoestima','Autoconhecimento','Relacionamentos','Insegurança','Regulação emocional','Padrões de pensamento e comportamento','Tomada de decisões','Transições de vida','Perdas e frustrações','Conflitos pessoais e interpessoais']
    return f'''
<section><div class="wrap split"><div><span class="kicker">Psicoterapia individual em Brasília e online</span><h1>Entender o que acontece com você, mudar o que for preciso e viver uma vida com sentido.</h1><div class="actions">{p.btn('Agendar consulta','#contato')}</div></div>
<div><p class="lead">Talvez você esteja vivendo um momento em que ainda não consiga compreender o que sente ou identificar de que ajuda precisa.</p><p>Talvez já tenha tentado lidar com essas dificuldades de diferentes maneiras, mas perceba que alguns padrões continuam se repetindo.</p><p>A psicoterapia oferece um espaço para compreender essas experiências, reconhecer o que precisa ser cuidado e desenvolver novas possibilidades de pensar, sentir e agir.</p></div></div></section>
<section class="sand"><div class="wrap split" style="align-items:start"><div><h2>Quando procurar psicoterapia</h2><p>Não é preciso chegar ao limite. Alguns procuram ajuda em meio a um sofrimento intenso; outros, antes de uma decisão importante ou porque desejam se conhecer melhor. Atendo adultos e jovens.</p></div><div><h2>Autoconhecimento e desenvolvimento pessoal</h2><p>Conhecer a própria história não muda o passado, mas pode mudar a forma como ele participa das escolhas de hoje. O processo busca ampliar sua autonomia.</p></div></div></section>
<section><div class="wrap"><h2>O que pode ser trabalhado</h2><ul class="list">{''.join(f'<li>{x}</li>' for x in themes)}</ul></div></section>
<section class="navy"><div class="wrap split"><div><h2>Como funciona a Terapia Cognitivo-Comportamental</h2><p>A TCC observa como pensamentos, emoções e comportamentos se influenciam. É um trabalho colaborativo, com objetivos combinados, práticas entre as sessões e revisões.</p><a class="more" href="{p.rel('abordagem/')}">Saber mais sobre a abordagem</a></div><div><h2>Como funciona a primeira sessão</h2><p>É uma consulta de avaliação, sempre comigo. Escuto o seu momento, tiro dúvidas e indico o profissional e o formato mais adequados.</p></div></div></section>
<section id="formatos"><div class="wrap"><h2>Atendimento presencial e online</h2><div class="split" style="align-items:start"><div><h3>Presencial, no Sudoeste</h3><p>Um tempo só seu, em um ambiente preparado para preservar sua privacidade, longe das interrupções de casa e do trabalho.</p></div><div><h3>Online, por vídeo</h3><p>Ajuda a manter a continuidade em viagens, mudanças ou dias cheios, desde que você tenha um lugar reservado.</p></div></div></div></section>
<section class="sand"><div class="wrap narrow"><span class="kicker">Dúvidas frequentes</span><h2>Para começar com clareza</h2>{faq(IND_FAQ)}</div></section>'''

def sobre(p):
    return f'''
<section><div class="wrap split wide-text" style="align-items:start"><div class="frame">{p.img('foto-sobre','Marcelo Coutinho sorrindo, sentado, de camisa azul-marinho',800,800,'(max-width:820px) 90vw, 400px',800,lazy=False)}</div><div>
<span class="kicker">Sobre</span><h1>Quem vai acompanhar você</h1>
<p class="lead">Há mais de 20 anos tenho o privilégio de ouvir histórias, acolher dores e acompanhar pessoas em momentos importantes da vida.</p>
<p>Sou Marcelo Coutinho, psicólogo clínico (CRP 01/18540), mestre em Psicologia e Educação pelo UniCEUB, onde também me graduei em Psicologia, com pós-graduação em Gestão Educacional e Processos Pastorais pela PUC-PR. Minha trajetória une a educação e, desde 2007, a clínica.</p>
<p>Atendo adolescentes, adultos e casais, com especial dedicação à terapia de casal. Trabalho com a Terapia Cognitivo-Comportamental, em diálogo com a Psicologia Cultural.</p>
<p>Sou casado, pai de duas filhas e padrasto de uma. Em família, aprendo diariamente sobre o amor, os desafios e a beleza das relações humanas.</p>
<p>Fundei a Clínica Marcelo Coutinho como um espaço de escuta acolhedora e cuidado com a saúde mental. A confiança de cada pessoa é uma das partes mais bonitas da minha profissão.</p>
<p class="note">Porque acolher é essencial, mas transformar também faz parte do cuidado.</p>
<div class="actions">{p.btn('Agendar primeira consulta','#contato')}{p.btn('Conhecer a abordagem','abordagem/','ghost')}</div></div></div></section>'''

def abordagem(p):
    return f'''
<section><div class="wrap narrow"><span class="kicker">Abordagem clínica</span><h1>Um olhar para o que você pensa, sente e faz, e também para o mundo em que vive</h1>
<p class="lead">Meu trabalho combina duas bases.</p>
<p>A Terapia Cognitivo-Comportamental (TCC) ajuda a entender como pensamentos, emoções e comportamentos se influenciam. Trabalha com objetivos combinados, tarefas práticas e revisões ao longo do processo.</p>
<p>A Psicologia Cultural, na perspectiva de Jaan Valsiner, parte da ideia de que construímos significados o tempo todo a partir da nossa história, da família, da cultura e das relações.</p>
<p>O que acontece com você importa, e o sentido que você dá ao que acontece importa tanto quanto.</p>
<h2>Atendimento individual</h2><p>Um espaço seu, no seu ritmo. Identificamos padrões que se repetem, definimos o que você deseja mudar e experimentamos novas formas de agir entre uma sessão e outra.</p>
<h2>Atendimento de casal</h2><p>Sessões em que cada um é ouvido. Trabalhamos o jeito de conversar, pedir e discordar, e o ciclo em que a relação entrou.</p></div></section>'''

def equipe(p):
    cards_=''
    for m in TEAM:
        photo=f'<img loading="lazy" src="{p.rel(m["foto"])}" alt="{esc(m["nome"])}">' if m.get('foto') else ''
        cards_+=f'<article class="member">{photo}<h3>{esc(m["nome"])}</h3><p class="meta">{esc(m["registro"])}</p><p>{esc(m["apresentacao"])}</p><dl><dt>Formação</dt><dd>{esc(m["formacao"])}</dd><dt>Áreas de atuação</dt><dd>{esc(m["areas"])}</dd><dt>Modalidades</dt><dd>{esc(m["modalidades"])}</dd></dl>{p.wbtn("Informações e agendamento",GERAL)}</article>'
    if PREVIEW and not TEAM:
        cards_='<article class="member"><span class="draft">Modelo de ficha, não será publicado</span><h3>Nome completo</h3><p class="meta">CRP 01/00000 (a confirmar)</p><p>Breve apresentação em duas ou três frases.</p><dl><dt>Formação</dt><dd>Graduação e pós-graduações confirmadas</dd><dt>Áreas de atuação</dt><dd>Temas e públicos atendidos</dd><dt>Modalidades</dt><dd>Presencial, online</dd></dl><span class="btn ghost">Informações e agendamento</span></article>'
    grid=f'<div class="team">{cards_}</div>' if cards_ else ''
    return f'''
<section><div class="wrap"><span class="kicker">Nossa equipe</span><h1>Diferentes profissionais. O mesmo compromisso com o seu cuidado.</h1>
<p class="lead">A Clínica Marcelo Coutinho nasceu da convicção de que cada pessoa merece um atendimento atento às suas necessidades e à sua singularidade.</p>
<p style="max-width:68ch">A equipe é formada por profissionais que selecionei criteriosamente, com diferentes áreas de atuação, alinhamento técnico e ético e supervisão clínica contínua. Buscamos identificar o profissional e o percurso mais adequados às necessidades e ao momento de vida de cada paciente.</p>{grid}</div></section>'''

def reflexoes(p):
    return f'<section><div class="wrap"><span class="kicker">Reflexões</span><h1>Reflexões sobre a vida e os relacionamentos</h1><p class="lead">Textos para pensar com calma. Não substituem uma avaliação psicológica.</p>{cards(p,ARTS)}<p style="margin-top:36px">Acompanhe também no <a href="{IG}" target="_blank" rel="noopener">Instagram @marcelocoutinho.psi</a>.</p></div></section>'

def artigo(a):
    def f(p):
        rel=[x for x in ARTS if x is not a][:3]
        share=wa(f'{a["titulo"]} {URL}/reflexoes/{a["slug"]}/').replace('5561993136993','')
        d=datetime.date.fromisoformat(a['data']).strftime('%d/%m/%Y')
        return f'''<article><section class="prose"><div class="wrap narrow">{'<span class="draft">Rascunho demonstrativo, aguarda sua revisão</span>' if a['draft'] else ''}
<span class="kicker">{esc(a['categoria'])}</span><h1>{esc(a['titulo'])}</h1><p class="meta">Marcelo Coutinho, CRP 01/18540 · {d} · {a['min']} min de leitura</p>
{p.img(a['capa'],'',960,720,'(max-width:820px) 100vw, 712px',960,lazy=False)}<div style="margin-top:28px">{md(a['body'])}</div>
<div class="actions"><a class="btn ghost" href="{share}" target="_blank" rel="noopener">Compartilhar no WhatsApp</a><button class="btn ghost" type="button" data-copy="{URL}/reflexoes/{a['slug']}/">Copiar link</button></div>
<p class="note">Se este tema toca a sua vida, <a href="{p.rel('#contato')}">conheça os atendimentos</a>.</p></div></section></article>
<section class="sand"><div class="wrap"><h2>Leia também</h2>{cards(p,rel)}</div></section>'''
    return f

def privacidade(p):
    return f'''<section class="prose"><div class="wrap narrow"><h1>Privacidade e tratamento de dados</h1>
<p>Responsável: Marcelo de Oliveira Coutinho, psicólogo, CRP 01/18540, CLSW 301, Bloco A, sala 118, Sudoeste, Brasília, DF.</p>
<h2>O que este site coleta</h2><p>O site não tem formulários e não pede informações de saúde. O contato acontece pelo WhatsApp, serviço de terceiro com regras próprias. Na primeira mensagem, evite relatar detalhes íntimos.</p>
<h2>Cookies e medição</h2><p>Somente com a sua permissão, carregamos a etiqueta do Google Ads para medir se um anúncio levou a um clique no WhatsApp. Não enviamos o tipo de atendimento escolhido nem o conteúdo de conversas. O Google pode tratar identificadores e dados de navegação fora do Brasil. Sua escolha fica salva no seu navegador e pode ser mudada em Preferências de cookies, no rodapé.</p>
<h2>Hospedagem e links externos</h2><p>O site é hospedado no GitHub Pages, que pode registrar dados técnicos de acesso, como o endereço IP. Google Maps, Instagram e LinkedIn só recebem sua visita quando você clica no link.</p>
<h2>Seus direitos</h2><p>Pela Lei Geral de Proteção de Dados (Lei 13.709/2018), você pode pedir confirmação, acesso, correção ou eliminação de dados, e revogar consentimentos. Faça o pedido pelo WhatsApp (61) 99313-6993.</p>
<h2>Sigilo profissional</h2><p>As informações do atendimento psicológico seguem o sigilo profissional e as normas do Conselho Federal de Psicologia, com registro documental próprio, fora deste site.</p></div></section>'''

def links():
    p=Page('links/'); d=OUT/'links'; d.mkdir(parents=True,exist_ok=True)
    b=''.join(p.wbtn(l,svc(t,o,'ig'),c) for l,t,o,c in [('Terapia de casal presencial','terapia de casal','presencial',''),('Terapia de casal online','terapia de casal','on-line',''),('Psicoterapia individual presencial','psicoterapia individual','presencial','ghost'),('Psicoterapia individual online','psicoterapia individual','on-line','ghost')])
    (d/'index.html').write_text(f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Marcelo Coutinho, Psicologia e Saúde Mental</title><meta name="description" content="Atalhos para agendamento e conteúdos de Marcelo Coutinho, psicólogo, CRP 01/18540."><meta name="robots" content="noindex"><link rel="stylesheet" href="{p.rel('assets/site.css')}"></head><body>{'<div class="strip">Prévia. O WhatsApp não é aberto.</div>' if PREVIEW else ''}<main class="wrap center" style="max-width:440px;padding-block:44px"><img src="{p.rel('img/web/logo-completa.webp')}" width="300" height="46" alt="Marcelo Coutinho, Psicologia e Saúde Mental" style="margin:auto"><h1 style="font-size:1.4rem;margin-top:32px">Como podemos ajudar?</h1><div class="actions" style="flex-direction:column">{b}{p.wbtn('Falar no WhatsApp','Olá, Marcelo! Vim pelo Instagram.','ghost')}{p.btn('Visitar o site','','ghost')}</div><p class="meta" style="margin-top:28px">Marcelo de Oliveira Coutinho, psicólogo, CRP 01/18540<br><a href="{IG}">@marcelocoutinho.psi</a> · <a href="{p.rel('privacidade/')}">Privacidade</a></p></main><script src="{p.rel('assets/site.js')}"></script></body></html>''')

JS_COMMON='''(function(){
var b=document.querySelector('.burger'),m=document.getElementById('menu');
function set(o){m.classList.toggle('open',o);b.setAttribute('aria-expanded',o)}
if(b){b.addEventListener('click',function(){set(!m.classList.contains('open'))});
m.addEventListener('click',function(e){if(e.target.closest('a'))set(false)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&m.classList.contains('open')){set(false);b.focus()}})}
document.querySelectorAll('[data-copy]').forEach(function(x){x.addEventListener('click',function(){navigator.clipboard.writeText(x.dataset.copy).then(function(){x.textContent='Link copiado'},function(){x.textContent=x.dataset.copy})})});
var bar=document.querySelector('.consent'),mem=null;
function get(){try{return localStorage.getItem('consent')}catch(e){return mem}}
function save(v){mem=v;try{localStorage.setItem('consent',v)}catch(e){}}
'''
JS_PROD=f'''var loaded=false;
function load(){{if(loaded)return;loaded=true;var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id={ADS}';document.head.appendChild(s);
window.dataLayer=window.dataLayer||[];window.gtag=function(){{dataLayer.push(arguments)}};gtag('js',new Date());gtag('config','{ADS}',{{allow_ad_personalization_signals:false}})}}
document.addEventListener('click',function(e){{var a=e.target.closest('a[href*="wa.me/55"]');if(a&&loaded)gtag('event','conversion',{{send_to:'{ADS}/F95qCMPGt7odEMWV_IYD'}})}},true);
'''
JS_PREV='''function load(){}
document.addEventListener('click',function(e){var a=e.target.closest('a[href*="wa.me/"]');if(!a)return;e.preventDefault();
var u=new URL(a.href),d=document.createElement('dialog'),h=document.createElement('h3'),p=document.createElement('p'),q=document.createElement('p'),x=document.createElement('button');
h.textContent='Teste de link: nada foi enviado';p.textContent='Destino: WhatsApp '+(u.pathname.slice(1)||'(escolher contato)');q.textContent='Mensagem: '+u.searchParams.get('text');x.textContent='Fechar';x.className='btn';x.onclick=function(){d.close();d.remove()};
d.append(h,p,q,x);document.body.appendChild(d);d.showModal()},true);
'''
JS_END='''if(bar){var c=get();if(c==='sim')load();else if(!c)bar.hidden=false;
document.addEventListener('click',function(e){var t=e.target.closest('[data-consent]');if(t){var was=get();save(t.dataset.consent);bar.hidden=true;if(t.dataset.consent==='sim')load();else if(was==='sim')location.reload()}
if(e.target.closest('[data-cookies]'))bar.hidden=false})}
})();'''

(OUT/'assets').mkdir(parents=True,exist_ok=True)
if OUT!=ROOT:
    shutil.copytree(ROOT/'assets/fonts',OUT/'assets/fonts',dirs_exist_ok=True)
    shutil.copytree(ROOT/'img/web',OUT/'img/web',dirs_exist_ok=True)
    (OUT/'img/marca').mkdir(parents=True,exist_ok=True); shutil.copy(ROOT/'img/marca/avatar-perfil-azul.png',OUT/'img/marca/')
shutil.copy(SRC/'style.css',OUT/'assets/site.css')
(OUT/'assets/site.js').write_text(JS_COMMON+(JS_PREV if PREVIEW else JS_PROD)+JS_END)

render('','Psicólogo em Brasília (Sudoeste) | Terapia de Casal | Marcelo Coutinho','Terapia de casal e psicoterapia individual no Sudoeste, em Brasília, e online. Marcelo Coutinho, psicólogo, CRP 01/18540.',home,[faq_ld(HOME_FAQ)],'')
render('terapia-de-casal/','Terapia de Casal em Brasília e Online | Marcelo Coutinho','Terapia de casal no Sudoeste e online: comunicação, confiança, intimidade e decisões difíceis. Marcelo Coutinho, CRP 01/18540.',casal,[{"@type":"Service","name":"Terapia de casal","provider":{"@id":URL+"/#clinica"},"areaServed":"Brasília, DF"},faq_ld(CASAL_FAQ)],'terapia-de-casal/')
render('terapia-individual/','Psicoterapia Individual em Brasília e Online | Marcelo Coutinho','Psicoterapia individual com Terapia Cognitivo-Comportamental no Sudoeste e online. Marcelo Coutinho, CRP 01/18540.',individual,[{"@type":"Service","name":"Psicoterapia individual","provider":{"@id":URL+"/#clinica"},"areaServed":"Brasília, DF"},faq_ld(IND_FAQ)],'terapia-individual/')
render('quem-sou/','Sobre Marcelo Coutinho, Psicólogo em Brasília','Trajetória de Marcelo Coutinho, psicólogo e mestre em Psicologia e Educação, CRP 01/18540.',sobre,current='quem-sou/')
render('abordagem/','Abordagem: TCC e Psicologia Cultural | Marcelo Coutinho','Como é o trabalho clínico com Terapia Cognitivo-Comportamental e Psicologia Cultural.',abordagem)
render('equipe/','Nossa Equipe | Clínica Marcelo Coutinho, Sudoeste','Profissionais selecionados, com diferentes áreas de atuação e supervisão clínica.',equipe,current='equipe/')
render('privacidade/','Privacidade e Dados | Marcelo Coutinho','Como este site trata dados pessoais e cookies.',privacidade)
if ARTS:
    render('reflexoes/','Reflexões sobre a Vida e os Relacionamentos | Marcelo Coutinho','Artigos sobre relacionamentos, comunicação e saúde emocional.',reflexoes,current='reflexoes/')
    for a in ARTS:
        render(f'reflexoes/{a["slug"]}/',f'{a["titulo"]} | Marcelo Coutinho',a['resumo'],artigo(a),[{"@type":"BlogPosting","headline":a['titulo'],"datePublished":a['data'],"author":ORG['founder']}],'reflexoes/')
links()
if not PREVIEW:
    urls=['','terapia-de-casal/','terapia-individual/','quem-sou/','abordagem/','equipe/','privacidade/']+(['reflexoes/']+[f'reflexoes/{a["slug"]}/' for a in ARTS] if ARTS else [])
    today=datetime.date.today().isoformat()
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{URL}/{u}</loc><lastmod>{today}</lastmod></url>' for u in urls)+'</urlset>\n')
print('ok', OUT, len(ARTS), 'artigos')

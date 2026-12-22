from pathlib import Path
from html import escape as e
from urllib.parse import quote
import json
from textwrap import shorten
from xml.etree import ElementTree as ET
BASE=Path(__file__).parent
OUT=BASE/'docs'
works=json.loads((BASE/'catalogo.json').read_text())
YT='https://www.youtube.com/channel/UCxuzTeBsHKg3SQ8U8b8EvcA'
SP='https://open.spotify.com/artist/0DnerIhxsvMZ3VpcOhY28L'
FB='https://www.facebook.com/joao.lobo.946/'
MAIL='joaolobo.compositor@gmail.com'
ORIGIN='https://jnlobo.github.io'
DOWNLOAD_APP='https://script.google.com/macros/s/AKfycbyu0UARQnfxOWlGcwfB8oicZLx3uyYzVksu1SuoQ3jHq6jA5H1TNloVooKYmOd_BnCm/exec'
LANG='pt'
def L(pt,en): return en if LANG=='en' else pt
def page_path(lang,work=None):
 return ('/en' if lang=='en' else '')+('/obras/'+work['id']+'.html' if work else '/')
def absolute(lang,work=None): return ORIGIN+page_path(lang,work)
def tr(pt,en): return e(L(pt,en))
def txt(pt,en): return f'data-pt="{e(pt,quote=True)}" data-en="{e(en,quote=True)}"'
def link(url,pt,en,cls=''):return f'<a class="{cls}" href="{e(url,quote=True)}">{tr(pt,en)}</a>'
def score_url(w):
 return DOWNLOAD_APP+'?obra='+quote(w['id'],safe='')+'&lang='+LANG
def score_box(w):
 if not w.get('freeScore'): return ''
 return f"""<section class="score-box" id="partitura"><h2>{tr('Partitura gratuita para '+w['formation'].lower(),'Free sheet music for '+w['enFormation'].lower())}</h2><p>{tr('Descarrega gratuitamente a partitura geral e as partes instrumentais de '+w['title']+' em PDF (ficheiro ZIP). Preenche o formulário para receberes a ligação por email, sem necessidade de aprovação.','Download the full score and instrumental parts of '+w['title']+' free of charge in PDF format (ZIP file). Complete the form to receive your download link by email, without manual approval.')}</p><div class="actions">{link(score_url(w),'Descarregar partitura e partes','Download score and parts','button')}</div><p class="score-note">{tr('Se não receberes o email, verifica a pasta de spam.','If the email does not arrive, check your spam folder.')}</p></section>"""
def free_scores():
 available=sorted((w for w in works if w.get('freeScore')), key=lambda w: w['opus'])
 if not available: return ''
 links=''.join(f'<li>{link(page_path(LANG,w)+"#partitura",w["title"]+" — partitura e partes em PDF",w["title"]+" — score and parts in PDF","textlink")}</li>' for w in available)
 return f"""<section class="free-scores"><h3>{tr('Partituras gratuitas','Free sheet music')}</h3><p>{tr('Obras originais com partitura geral e partes disponíveis gratuitamente.','Original works with full scores and parts available free of charge.')}</p><ul>{links}</ul></section>"""

def schema_for(title,desc,work=None):
 url=absolute(LANG,work)
 person={'@type':'Person','@id':ORIGIN+'/#joao-lobo','name':'João Lobo','url':ORIGIN+'/', 'image':ORIGIN+'/assets/joao-lobo.webp','jobTitle':L('Compositor e trompista','Composer and horn player'),'sameAs':[YT,SP,FB]}
 site={'@type':'WebSite','@id':ORIGIN+'/#website','url':ORIGIN+'/','name':'João Lobo','publisher':{'@id':person['@id']},'inLanguage':['pt-PT','en']}
 page={'@type':'WebPage','@id':url+'#webpage','url':url,'name':title,'description':desc,'inLanguage':L('pt-PT','en'),'isPartOf':{'@id':site['@id']}}
 graph=[site,person,page]
 if work:
  composition={'@type':'MusicComposition','@id':absolute('pt',work)+'#composition','name':work['title']+(' — '+work['movement'] if work.get('movement') else ''),'composer':{'@id':person['@id']},'description':L(work['description'],work['en']),'genre':L(work['genre'],work['enGenre']),'dateCreated':str(work['year']),'identifier':'Op. '+str(work['opus']),'image':ORIGIN+'/assets/'+work['id']+'.webp','url':absolute('pt',work)}
  page['mainEntity']={'@id':composition['@id']};graph.append(composition)
  graph.append({'@type':'BreadcrumbList','@id':url+'#breadcrumb','itemListElement':[{'@type':'ListItem','position':1,'name':L('Início','Home'),'item':absolute(LANG)},{'@type':'ListItem','position':2,'name':title,'item':url}]})
 else:
  page['mainEntity']={'@id':person['@id']}
 return json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<',r'\u003c')

def wrapper(title,desc,body,prefix='',work=None):
 lang=L('pt-PT','en')
 locale=L('pt_PT','en_US')
 alt_locale=L('en_US','pt_PT')
 url=absolute(LANG,work)
 pt_url=absolute('pt',work); en_url=absolute('en',work)
 image=ORIGIN+'/assets/'+(work['id'] if work else 'joao-lobo')+'.webp'
 image_alt=work['title'] if work else 'João Lobo'
 style_url='/style.css?v=20261221' if not work or work.get('freeScore') else '/style.css'
 nav=''.join(link(page_path(LANG)+'#'+id,pt,en) for id,pt,en in [('inicio','Início','Home'),('obras','Obras','Works'),('biografia','Biografia','Biography'),('agenda','Agenda','Events'),('multimedia','Multimédia','Media'),('contacto','Contacto','Contact')])
 socials=link(YT,'YouTube','YouTube')+link(SP,'Spotify','Spotify')+link(FB,'Facebook','Facebook')
 switches=''.join(f'<a href="{page_path(l,work)}" lang="{hl}" hreflang="{hl}" data-lang="{l}" aria-current="{("page" if LANG==l else "false")}" aria-label="{label}">{l.upper()}</a>' for l,hl,label in [('pt','pt-PT','Português'),('en','en','English')])
 return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc,quote=True)}"><link rel="canonical" href="{url}"><link rel="alternate" hreflang="pt-PT" href="{pt_url}"><link rel="alternate" hreflang="en" href="{en_url}"><link rel="alternate" hreflang="x-default" href="{pt_url}"><meta property="og:title" content="{e(title,quote=True)}"><meta property="og:description" content="{e(desc,quote=True)}"><meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:site_name" content="João Lobo"><meta property="og:locale" content="{locale}"><meta property="og:locale:alternate" content="{alt_locale}"><meta property="og:image" content="{image}"><meta property="og:image:alt" content="{e(image_alt,quote=True)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title,quote=True)}"><meta name="twitter:description" content="{e(desc,quote=True)}"><meta name="twitter:image" content="{image}"><meta name="theme-color" content="#17282d"><link rel="icon" href="/assets/joao-lobo.webp"><link rel="stylesheet" href="{style_url}"><script type="application/ld+json">{schema_for(title,desc,work)}</script></head><body><header class="header"><div class="container nav"><a class="brand" href="{page_path(LANG)}">João Lobo<small>{tr('Compositor','Composer')}</small></a><nav class="navlinks" aria-label="{L('Navegação principal','Main navigation')}">{nav}</nav><div class="lang">{switches}</div><button class="menu" aria-label="{L('Menu','Menu')}" aria-expanded="false">☰</button></div></header>{body}<footer class="footer"><div class="container"><span>© João Lobo · {tr('Todos os direitos reservados.','All rights reserved.')}</span><div class="socials">{socials}</div></div></footer><script src="/site.js"></script></body></html>'''
def card(w,prefix=''):
 title=w["title"]; mov=w.get("movement"); extra=f'<span class="movement">{tr(mov,w.get("enMovement",mov))}</span>' if mov else ''
 return f'''<a class="work" href="{page_path(LANG,w)}" data-search="{e(' '.join([title,mov or '',str(w['opus']),w['genre'],w['enGenre'],str(w['year'])]+(['partitura gratuita free sheet music score parts PDF'] if w.get('freeScore') else [])),quote=True)}" data-genre="{e(w['genre'],quote=True)}" data-year="{w['year']}" data-formation="{e(w['formation'],quote=True)}"><div class="work-cover" data-cover="{w['id']}"><img src="/assets/{w['id']}.webp" alt="{e(title)}" loading="lazy" width="600" height="600"></div><div class="work-meta">Op. {w['opus']} · {w['year']} · {tr(w['genre'],w['enGenre'])}</div><h3>{e(title)}</h3>{extra}<span class="textlink">{tr('Partitura e partes gratuitas','Free score and parts') if w.get('freeScore') else tr('Conhecer a obra','Explore work')}</span></a>'''
def opts(key,enkey):
 vals=list(dict.fromkeys((w[key],w[enkey]) for w in works))
 return ''.join(f'<option value="{e(pt,quote=True)}" {txt(pt,en)}>{tr(pt,en)}</option>' for pt,en in vals)
def para(s):return ''.join(f'<p>{e(p)}</p>' for p in s.split('\n\n'))
pina=works[0]
bio_pt="Sou natural de Azambuja e músico amador há mais de 30 anos. Comecei a tocar trompa aos nove anos na Banda do Centro Cultural Azambujense. Nunca tive aulas de trompa nem frequentei um conservatório, tendo aprendido de forma autodidata, através da experiência e dos desafios que cada banda me foi proporcionando. Ao longo dos anos, toquei em várias bandas da região, entre as quais o Ateneu Artístico Vilafranquense e a Banda de Música dos Bombeiros Voluntários de Alcoentre.\n\nNo meu percurso como trompista, tive o privilégio de aprender e crescer com grandes maestros, como Reginaldo Serpa Neves, em Azambuja, e Délio Gonçalves, em Vila Franca de Xira, que contribuíram para a minha evolução enquanto músico.\n\nEm 2024, dei um novo passo no meu percurso musical e comecei a compor. Inicialmente, escrevi arranjos e obras para o Azambuja Brass Quintet, sendo a minha primeira composição para banda filarmónica a marcha de rua Oleastrum. Desde então, tenho escrito obras de diferentes géneros, inspiradas nas minhas vivências, nas emoções, na história e nas tradições da minha região.\n\nNesta aventura pela composição, contei com o incentivo do maestro Rui Sousa e com os conselhos dos compositores e amigos Valdemar Gomes e Samuel Sequeira. Mais recentemente, tenho contado com o apoio do maestro Francisco Pinto, na Banda de Música da ADR «O Paraíso», em Vale do Paraíso, onde atualmente toco e onde tive a enorme alegria de ver o meu filho aprender música e estrear-se na banda como trompetista.\n\nÉ com especial satisfação que tenho visto as minhas obras serem interpretadas por diversas bandas, tanto dentro como fora do concelho de Azambuja, sob a direção dos maestros Francisco Pinto, Rui Sousa, João Raquel, Pedro Rodrigues de Almeida, Nelson Luís Ribeiro e Rolando Ferreira, chegando também aos Açores.\n\nUm dos momentos mais marcantes deste percurso foi a estreia de Cristóvão Colombo — Horizonte Prometido, em novembro de 2026, num concerto que reuniu as quatro bandas filarmónicas do concelho de Azambuja, no âmbito do projeto «4 em Banda».\n\nHoje, continuo a escrever e a partilhar música com a mesma paixão que me acompanha desde criança. Cada nota que escrevo é uma forma de agradecer à música tudo o que me deu e de partilhar algo meu com quem a ouve."
bio_en="I was born in Azambuja and have been an amateur musician for more than 30 years. I began playing the French horn at the age of nine in the Centro Cultural Azambujense Band. I never took horn lessons or attended a conservatoire, instead teaching myself through experience and the challenges each band presented me with. Over the years, I have played in several bands in the region, including the Ateneu Artístico Vilafranquense and the Alcoentre Volunteer Fire Brigade Band.\n\nThroughout my journey as a horn player, I have had the privilege of learning and growing with great conductors, such as Reginaldo Serpa Neves in Azambuja and Délio Gonçalves in Vila Franca de Xira, who contributed to my development as a musician.\n\nIn 2024, I took a new step in my musical journey and began composing. Initially, I wrote arrangements and works for the Azambuja Brass Quintet, and my first composition for wind band was the street march Oleastrum. Since then, I have written works in different genres, inspired by my experiences, emotions, and the history and traditions of my region.\n\nOn this adventure in composition, I have received encouragement from conductor Rui Sousa and advice from my friends and fellow composers Valdemar Gomes and Samuel Sequeira. More recently, I have benefited from the support of conductor Francisco Pinto at the ADR «O Paraíso» Band in Vale do Paraíso, where I currently play and where I also had the great joy of seeing my son learn music and make his debut in the band as a trumpet player.\n\nIt has been particularly rewarding to see my works performed by various bands, both within and beyond the municipality of Azambuja, under the direction of conductors Francisco Pinto, Rui Sousa, João Raquel, Pedro Rodrigues de Almeida, Nelson Luís Ribeiro and Rolando Ferreira, reaching as far as the Azores.\n\nOne of the highlights of this journey was the premiere of Cristóvão Colombo — Horizonte Prometido in November 2026, at a concert bringing together the four wind bands of the municipality of Azambuja as part of the «4 em Banda» project.\n\nToday, I continue to write and share music with the same passion that has accompanied me since childhood. Every note I write is a way of thanking music for everything it has given me and of sharing something of myself with those who listen."
def bio_para(s):return para(s).replace('Oleastrum','<em>Oleastrum</em>').replace('Cristóvão Colombo — Horizonte Prometido','<em>Cristóvão Colombo — Horizonte Prometido</em>')
events = [
    ("17 DEZ 2026", "17 DEC 2026", "Bar à Vista!", "Estreia na Entrada da Banda — Festa de Vale do Paraíso", "Premiere during the band’s entrance — Vale do Paraíso festivities", "Francisco Pinto"),
    ("14 NOV 2026", "14 NOV 2026", "Cristóvão Colombo — Horizonte Prometido", "Estreia · Concerto 4 em Banda · Vale do Paraíso", "Premiere · 4 em Banda concert · Vale do Paraíso", "Francisco Pinto"),
    ("11 JUL 2026", "11 JUL 2026", "Nas Asas da Rainha", "Banda dos Bombeiros Voluntários de Alcoentre no concerto comemorativo dos 90 anos da Associação Humanitária dos Bombeiros Voluntários de Alcoentre", "Alcoentre Volunteer Fire Brigade Band at the concert celebrating the 90th anniversary of the Alcoentre Volunteer Firefighters’ Humanitarian Association", "Rolando Ferreira"),
    ("11 JUL 2026", "11 JUL 2026", "Ortigão Costa", "Banda do Centro Cultural Azambujense no concerto comemorativo dos 125 anos do Centro Cultural Azambujense", "Centro Cultural Azambujense Band at the concert celebrating the 125th anniversary of the Centro Cultural Azambujense", "Rui Sousa"),
    ("07 JUN 2026", "07 JUN 2026", "Nas Asas da Rainha", "Banda Academia Almadense no concerto comemorativo do 131.º aniversário da Academia IRF Almadense", "Academia Almadense Band at the concert celebrating the 131st anniversary of the Academia IRF Almadense", "Francisco Pinto"),
    ("25 ABR 2026", "25 APR 2026", "Ortigão Costa", "Banda de Bucelas no seu concerto comemorativo do 25 de abril", "Bucelas Band at its concert commemorating 25 April", "Pedro Rodrigues de Almeida"),
    ("15 MAR 2026", "15 MAR 2026", "Ortigão Costa", "Estreia · Banda de Música da ADR \"O Paraíso\" no Concerto do 63.º aniversário da ADR \"O Paraíso\"", "Premiere · ADR \"O Paraíso\" Band at the concert celebrating the 63rd anniversary of ADR \"O Paraíso\"", "Francisco Pinto"),
    ("25 JAN 2026", "25 JAN 2026", "Nas Asas da Rainha", "Estreia · Banda de Música da ADR \"O Paraíso\" no Concerto de Aniversário da Banda de Música da A.D.R. “O Paraíso”", "Premiere · ADR \"O Paraíso\" Band at its anniversary concert", "Francisco Pinto"),
    ("18 DEZ 2025", "18 DEC 2025", "Nossa Senhora do Paraíso", "Estreia na Procissão da Festa de Vale do Paraíso", "Premiere at the procession during the Vale do Paraíso festivities", "Francisco Pinto"),
    ("13 SET 2025", "13 SEP 2025", "Mapearte", "Estreia · Banda de Música da ADR \"O Paraíso\" no Concerto de Intercâmbio Musical", "Premiere · ADR \"O Paraíso\" Band at the musical exchange concert", "Francisco Pinto"),
    ("13 SET 2025", "13 SEP 2025", "Nossa Senhora da Assunção", "Banda Filarmónica União Artista de São Roque (Pico - Açores) no Concerto de Intercâmbio Musical", "União Artista de São Roque Wind Band (Pico, Azores) at the musical exchange concert", "Nelson Luis Ribeiro"),
    ("02 AGO 2025", "02 AUG 2025", "Olé Nazaré!", "Banda de Música da Santa Casa da Misericórdia de Arruda dos Vinhos na Corrida de Toiros da Nazaré", "Santa Casa da Misericórdia de Arruda dos Vinhos Band at the Nazaré bullfight", "Pedro Rodrigues de Almeida"),
    ("09 MAR 2025", "09 MAR 2025", "Peregrinação ao Oriente", "Estreia · Banda de Música da ADR \"O Paraíso\" no Concerto do 62.º aniversário da ADR \"O Paraíso\"", "Premiere · ADR \"O Paraíso\" Band at the concert celebrating the 62nd anniversary of ADR \"O Paraíso\"", "Francisco Pinto"),
    ("14 DEZ 2024", "14 DEC 2024", "Tocata Convagar", "Estreia pelo Azambuja Brass Quintet", "Premiere by Azambuja Brass Quintet", ""),
    ("17 AGO 2024", "17 AUG 2024", "Olé Nazaré!", "Estreia · Banda do Centro Cultural Azambujense na Corrida de Toiros da Nazaré", "Premiere · Centro Cultural Azambujense Band at the Nazaré bullfight", "Rui Sousa"),
    ("30 JUN 2024", "30 JUN 2024", "Nossa Senhora da Assunção", "Estreia · Banda do Centro Cultural Azambujense na Procissão de Nossa Senhora dos Avieiros", "Premiere · Centro Cultural Azambujense Band at the procession of Our Lady of the Avieiros", "Rui Sousa"),
    ("26 MAI 2024", "26 MAY 2024", "Feira de Maio em Azambuja", "Estreia · Banda do Centro Cultural Azambujense na Centenária Corrida de Toiros da Feira de Maio de Azambuja", "Premiere · Centro Cultural Azambujense Band at the centenary bullfight of the Azambuja May Fair", "Rui Sousa"),
    ("21 MAI 2024", "21 MAY 2024", "Oleastrum", "Estreia · Banda da Sociedade Filarmónica Santo Estêvão", "Premiere · Sociedade Filarmónica Santo Estêvão Band", "João Raquel"),
]
def event_card(pt, en, title, d, de, conductor):
    direction = f'<p>{tr("Direção: Maestro "+conductor, "Conductor: "+conductor)}</p>' if conductor else ''
    return f'<article class="event"><time>{tr(pt,en)}</time><div><h3>{e(title)}</h3><p>{tr(d,de)}</p>{direction}</div></article>'
def render(language):
 global LANG
 LANG=language
 dest=OUT/('en' if language=='en' else '')
 dest.mkdir(parents=True,exist_ok=True)
 event_html=''.join(event_card(*event) for event in events)
 main=f'''<main id="inicio"><section class="hero"><div class="container hero-inner"><div class="hero-copy"><div class="eyebrow">{tr('Compositor e trompista','Composer and horn player')}</div><h1>João<br>Lobo</h1><p class="intro">{tr('Cada obra é uma viagem, cada nota um destino.','Every work is a journey, every note a destination.')}</p><div class="actions">{link('#obras','Explorar obras','Explore works','button')}{link('#biografia','Conhecer o compositor','Meet the composer','button secondary')}</div></div><div class="hero-art"><img src="/assets/joao-lobo.webp" alt="João Lobo" fetchpriority="high"></div></div></section>
 <section class="section"><div class="container"><div class="eyebrow">{tr('Obra em destaque','Featured work')}</div><div class="feature"><a class="feature-art" href="{page_path(LANG,pina)}"><img src="/assets/pina.webp" alt="Capa de Pina Manique — O Sonho Inacabado"></a><div class="feature-copy"><div class="eyebrow">Op. 13 · 2026</div><h2>Pina Manique<br><i>O Sonho Inacabado</i></h2><p>{tr('Uma fantasia para banda inspirada no ambicioso projeto de um palácio monumental e uma vila em Manique do Intendente. Uma visão que continua presente na paisagem, mesmo inacabada.','A concert band fantasy inspired by the ambitious vision for a monumental palace and town at Manique do Intendente. An unfinished dream that remains visible in the landscape.')}</p>{link(page_path(LANG,pina),'Descobrir a obra','Discover the work','button')}</div></div></div></section>
 <section class="section catalogue" id="obras"><div class="container"><div class="section-head"><div><div class="eyebrow">{tr('Repertório','Repertoire')}</div><h2>{tr('Catálogo de obras','Catalogue of works')}</h2></div><p>{tr('Música original para bandas filarmónicas e formações de câmara, inspirada na história, na cultura e nas emoções.','Original music for wind bands and chamber ensembles, inspired by history, culture and emotion.')}</p></div>{free_scores()}<div class="filters"><input id="search" type="search" aria-label="{L('Pesquisar obras','Search works')}" placeholder="{L('Pesquisar título ou opus','Search title or opus')}" {txt('Pesquisar título ou opus','Search title or opus')}><select id="genre" aria-label="{L('Género','Genre')}"><option value="" {txt('Todos os géneros','All genres')}>{tr('Todos os géneros','All genres')}</option>{opts('genre','enGenre')}</select><select id="year" aria-label="{L('Ano','Year')}"><option value="" {txt('Todos os anos','All years')}>{tr('Todos os anos','All years')}</option>{''.join(f'<option>{y}</option>' for y in sorted(set(w['year'] for w in works),reverse=True))}</select><select id="formation" aria-label="{L('Formação','Ensemble')}"><option value="" {txt('Todas as formações','All ensembles')}>{tr('Todas as formações','All ensembles')}</option>{opts('formation','enFormation')}</select></div><div id="count" class="count" role="status">{len(works)} {L("resultados","results")}</div><p id="empty" class="empty" hidden>{tr('Nenhuma obra corresponde à pesquisa.','No works match your search.')}</p><div class="works-grid">{''.join(card(w) for w in works)}</div></div></section>
 <section class="section about" id="biografia"><div class="container about-grid"><img src="/assets/joao-lobo.webp" loading="lazy" alt="João Lobo"><div><div class="eyebrow">{tr('O compositor','The composer')}</div><h2>{tr('Sobre mim','About me')}</h2><div>{bio_para(L(bio_pt,bio_en))}</div>{link('https://omirante.pt/cultura-e-lazer/2026-02-04-joao-lobo-o-musico-de-azambuja-que-cresceu-nas-bandas-da-terra-aea9bc06','Entrevista no jornal O MIRANTE','Interview with O MIRANTE','textlink')}</div></div></section>
 <section class="section" id="agenda"><div class="container"><div class="section-head"><div><div class="eyebrow">{tr('Em concerto','In concert')}</div><h2>{tr('Estreias e eventos','Premieres & events')}</h2></div><p>{tr('Seleção de momentos em que as obras ganharam vida em palco.','Selected moments when the works came to life on stage.')}</p></div><div class="timeline">{event_html}</div></div></section>
 <section class="section media" id="multimedia"><div class="container"><div class="section-head"><h2>{tr('Ouvir e ver','Listen & watch')}</h2></div><div class="media-grid"><article class="media-card"><div class="eyebrow">YouTube</div><h3>{tr('Concertos e obras','Concerts and works')}</h3><p>{tr('Vídeos de interpretações, estreias e apresentações das composições.','Performances, premieres and presentations of the compositions.')}</p>{link(YT,'Ver canal do YouTube','Visit YouTube channel','button secondary')}</article><article class="media-card"><div class="eyebrow">Spotify</div><h3>{tr('Música em streaming','Music streaming')}</h3><p>{tr('Ouve as composições disponíveis nas plataformas digitais.','Listen to available compositions on digital platforms.')}</p>{link(SP,'Ouvir no Spotify','Listen on Spotify','button secondary')}</article></div></div></section>
 <section class="contact" id="contacto"><div class="container"><div class="section-head"><div><div class="eyebrow">{tr('Contacto','Contact')}</div><h2>{tr('Vamos fazer música.','Let’s make music.')}</h2></div><p>{tr('Para pedidos de partituras, informações sobre as obras, interpretações ou projetos musicais, entra em contacto.','For score enquiries, information about works, performances or musical projects, get in touch.')}</p></div><a class="email" href="mailto:{MAIL}">{MAIL}</a><div class="socials">{link(YT,'YouTube','YouTube')}{link(SP,'Spotify','Spotify')}{link(FB,'Facebook','Facebook')}</div></div></section></main>'''
 (dest/'index.html').write_text(wrapper(L('João Lobo | Compositor e trompista — Música para banda filarmónica','João Lobo | Composer and horn player — Concert band music'),L('João Lobo, compositor e trompista português de Azambuja. Explore o catálogo de obras originais para banda filarmónica e grupos de câmara, concertos e partituras gratuitas.','João Lobo, Portuguese composer and horn player from Azambuja. Explore original wind band and chamber music, concerts and free sheet music.'),main),encoding='utf8')
 (dest/'obras').mkdir(exist_ok=True)
 for w in works:
  mov=w.get('movement',''); title=w['title']+(' | '+L(mov,w.get('enMovement',mov)) if mov else '')
  meta=[('Opus','Opus',str(w['opus'])),('Ano','Year',str(w['year'])),('Género','Genre',tr(w['genre'],w['enGenre'])),('Formação','Ensemble',tr(w['formation'],w['enFormation']))]
  if w.get('duration'): meta.append(('Duração','Duration',w['duration']))
  related=[x for x in works if x['opus']==w['opus'] and x['id']!=w['id']]
  if not related: related=[x for x in works if x['id']!=w['id'] and x['genre']==w['genre']][:3]
  enquiry=link('mailto:'+MAIL+'?subject='+quote('Pedido de informações / partitura – '+title),'Contactar o compositor' if w.get('freeScore') else 'Pedir partitura / informações','Contact the composer' if w.get('freeScore') else 'Score enquiry','button secondary' if w.get('freeScore') else 'button')
  detail=f'''<main class="detail"><div class="container">{link(page_path(LANG)+'#obras','Voltar ao catálogo','Back to catalogue','breadcrumb')}<div class="detail-grid"><div class="detail-cover" data-cover="{w['id']}"><img src="/assets/{w['id']}.webp" alt="{e(title)}"></div><div><div class="eyebrow">Op. {w['opus']} · {w['year']}</div><h1>{e(w['title'])}</h1>{f"<h3>{tr(mov,w.get('enMovement',mov))}</h3>" if mov else ''}<dl class="detail-meta">{''.join(f'<div><dt>{tr(pt,en)}</dt><dd>{v}</dd></div>' for pt,en,v in meta)}</dl>{score_box(w)}<div class="description"><div>{para(L(w['description'],w['en']))}</div></div><div class="actions">{enquiry}{link(YT+'/search?query='+quote(title),'Pesquisar no canal YouTube','Search YouTube channel','button secondary')}</div></div></div>{f'<section class="related"><h2>{tr("Obras relacionadas","Related works")}</h2><div class="works-grid">{"".join(card(x,"../") for x in related)}</div></section>' if related else ''}</div></main>'''
  heading=title+' | João Lobo'
  intro=L(f"{title} (Op. {w['opus']}, {w['year']}) — {w['genre']} de João Lobo.",f"{title} (Op. {w['opus']}, {w['year']}) — {w['enGenre']} by João Lobo.")
  desc=shorten(intro+' '+L(w['description'],w['en']),width=175,placeholder='…')
  if w.get('freeScore'):
   if w['formation']=='Banda filarmónica':
    heading=L(f"{title} — Partitura gratuita para banda | João Lobo",f"{title} — Free concert band sheet music | João Lobo")
    desc=L(f"Descarrega gratuitamente {title} (Op. {w['opus']}), {w['genre'].lower()} de João Lobo para banda filarmónica. Partitura geral e partes instrumentais em PDF por email.",f"Download {title} (Op. {w['opus']}) by João Lobo, an original {w['enGenre'].lower()} for concert band. Free full score and instrumental parts in PDF by email.")
   else:
    heading=L(f"{title} — Partitura gratuita para {w['formation'].lower()} | João Lobo",f"{title} — Free {w['enFormation'].lower()} sheet music | João Lobo")
    desc=L(f"Descarrega gratuitamente {title} (Op. {w['opus']}), obra de João Lobo para {w['formation'].lower()}. Partitura geral e partes instrumentais em PDF por email.",f"Download {title} (Op. {w['opus']}) by João Lobo for {w['enFormation'].lower()}. Free full score and instrumental parts in PDF by email.")
  (dest/'obras'/f"{w['id']}.html").write_text(wrapper(heading,desc,detail,'../',work=w),encoding='utf8')

for language in ('pt','en'):
 render(language)

# All canonical indexable pages, including each language version.
namespace='http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('',namespace)
urlset=ET.Element('{'+namespace+'}urlset')
for work in [None]+works:
 for language in ('pt','en'):
  node=ET.SubElement(urlset,'{'+namespace+'}url')
  ET.SubElement(node,'{'+namespace+'}loc').text=absolute(language,work)
ET.indent(urlset)
ET.ElementTree(urlset).write(OUT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+ORIGIN+'/sitemap.xml\n',encoding='utf-8')
(OUT/'.nojekyll').touch()
print(f'Geradas {(len(works)+1)*2} páginas estáticas.')

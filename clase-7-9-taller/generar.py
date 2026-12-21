"""Genera las láminas y el notebook R desde las mismas actividades."""
import html
import json
from pathlib import Path

root = Path(__file__).resolve().parent
activities = json.loads((root / 'actividades.json').read_text())
results = json.loads((root / 'resultados.json').read_text())
title = 'Taller · Inferencia en R · Clases 7 a 9'
sources = [f'https://hizocar.github.io/econometria-usm/clases/clase{i}/' for i in (7, 8, 9)]
intro = 'Una base de Wooldridge, un modelo y tres preguntas de inferencia. Trabaja en orden con kernel R en Colab. Instala el paquete una vez por entorno.'
installation = 'install.packages("wooldridge", repos = "https://cloud.r-project.org/")'
e = html.escape
cells = []
def cell(kind, source):
    item = dict(cell_type=kind, metadata={}, source=source.splitlines(keepends=True), id=f'c{len(cells):02}')
    if kind == 'code':
        item.update(execution_count=None, outputs=[])
    cells.append(item)

cell('markdown', f'# {title}\n\n{intro}\n\n' + ' · '.join(f'[Cátedra {i}]({url})' for i,url in zip((7,8,9),sources)))
cell('markdown', 'Ejecuta esta celda si todavía necesitas instalar el paquete.')
cell('code', installation)
agenda = []
elapsed = 0
slides = []
def block(code):
    return '<button class="copy" type="button">Copiar código</button><pre><code>' + e(code) + '</code></pre>'

for i, (name, minutes, explanation, code, exercise, solution, answer) in enumerate(activities, 1):
    anchor = f'lamina-{i:02}'
    agenda.append(f'<li><a href="#{anchor}">{elapsed}–{elapsed+minutes} min · {e(name)}</a></li>')
    elapsed += minutes
    cell('markdown', f'## {i:02} · {name} ({minutes} min)\n\n{explanation}')
    cell('code', code)
    cell('markdown', f'### Ejercicio\n\n{exercise}')
    cell('markdown', f'### Solución\n\n{answer}')
    cell('code', solution)
    demo = ''
    if i in (3, 4, 5):
        demo = f'''<figure class="demo" data-test="{i-3}">
<figcaption>Explora la región de rechazo</figcaption>
<div class="controls" role="group" aria-label="Nivel de significancia">
<button type="button" data-alpha="0">1%</button><button type="button" data-alpha="1">5%</button><button type="button" data-alpha="2">10%</button>
</div><svg viewBox="0 0 640 115" role="img" aria-label="Estadístico observado y regiones de rechazo"></svg><p aria-live="polite"></p></figure>'''
    slides.append(f'''<article class="slide" id="{anchor}"><details>
<summary class="slide-head">{e(name)}<span>LÁMINA {i:02} · {minutes} min</span></summary>
<div class="slide-body"><p>{e(explanation)}</p>{block(installation) if i == 1 else ''}{block(code)}
<details class="solution"><summary>Salida de referencia de R</summary><pre>{e(results['output'][i-1].strip())}</pre></details>
{demo}<h4>Tu turno</h4><p>{e(exercise)}</p>
<details class="solution"><summary>Ver solución</summary><p>{e(answer)}</p>{block(solution)}</details>
</div></details></article>''')

assert elapsed == 110
cells.insert(1, dict(cell_type='markdown',metadata={},id='agenda',source=['## Agenda de 110 minutos\n']+[f'- {a[1]} min · {a[0]}\n' for a in activities]))
notebook = dict(cells=cells, nbformat=4, nbformat_minor=5, metadata=dict(
    kernelspec=dict(display_name='R', language='R', name='ir'),
    language_info=dict(name='R', file_extension='.r', mimetype='text/x-r-source')))
(root / 'clase-taller-7-9.ipynb').write_text(json.dumps(notebook, ensure_ascii=False, indent=2)+'\n')
previous = (root.parent / 'clase-6-taller/index.html').read_text()
head = previous.split('<main id="inicio">', 1)[0]
head = head.replace('Clase 6 · Interpretación de modelos en R · UTFSM', title)
head = head.replace('href="taller6.css"', 'href="../clase-6-taller/taller6.css"')
head = head.replace('<a href="#inicio" aria-current="page">Clase 6</a>', '<a href="../clase-6-taller/">Clase 6</a><a href="#inicio" aria-current="page">Clases 7 a 9</a>')
head = head.replace('<a href="#inicio" aria-current="page">Clase 6 · Interpretación de modelos</a>', '<a href="../clase-6-taller/">Clase 6 · Interpretación de modelos</a><a href="#inicio" aria-current="page">Clases 7 a 9 · Inferencia</a>')
links = ' · '.join(f'<a href="{url}">Cátedra {i}</a>' for i,url in zip((7,8,9),sources))
page = head + f'''<main id="inicio"><div class="hero"><h1>{title}</h1>
<div class="session-meta"><span>Taller presencial</span><span>110 minutos</span><span>Wooldridge · wage1</span></div><p>{intro}</p>
<div class="downloads"><a href="clase-taller-7-9.ipynb" download>Descargar notebook R</a>
<a href="https://colab.research.google.com/github/IvanRenatoC/UTFSM-econometria/blob/main/clase-7-9-taller/clase-taller-7-9.ipynb">Abrir en Colab</a></div>
<h2>Agenda e índice</h2><ol class="agenda">{''.join(agenda)}</ol>
<p>{links} · <a href="https://justinmshea.github.io/wooldridge/reference/wage1.html">Documentación de wage1</a></p>
</div><div class="content">{''.join(slides)}</div></main></div>
<script id="estadisticos" type="application/json">{json.dumps(results['numeric'])}</script>
<script src="interactivos.js"></script></body></html>'''
(root / 'index.html').write_text('\n'.join(line.rstrip() for line in page.splitlines())+'\n')

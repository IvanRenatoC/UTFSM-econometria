"""Genera las láminas y el notebook R desde las mismas actividades."""
import html
import json
from pathlib import Path

root = Path(__file__).resolve().parent
activities = json.loads((root / 'actividades.json').read_text())
results = json.loads((root / 'resultados.json').read_text())
title = 'Inferencia estadística aplicada en R'
official = 'https://hizocar.github.io/econometria-usm/evaluaciones/taller1/'
intro = 'En 30 minutos practicaremos cómo calcular e interpretar el test F, la consistencia y la normalidad asintótica. Después dispondrás de 60 minutos para el Taller 1 oficial. Los ejemplos usan wage1, del libro de Wooldridge. Cargarás la base una sola vez y reutilizarás sus filas. En Colab, utiliza el kernel R y ejecuta las celdas en orden.'
e = html.escape
cells = []
def cell(kind, source):
    item = dict(cell_type=kind, metadata={}, source=source.splitlines(keepends=True), id=f'c{len(cells):02}')
    if kind == 'code':
        item.update(execution_count=None, outputs=[])
    cells.append(item)

cell('markdown', f'# {title}\n\n{intro}\n\n[Taller 1 oficial]({official})\n\n**10%** para t individuales · **1%** para F conjunto · **5%** nominal para la simulación. Rechaza H₀ cuando el valor p es menor que α.')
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
    if i in (2, 3, 4):
        test = {2: 0, 3: 3, 4: 2}[i]
        demo = f'''<figure class="demo" data-test="{test}">
<figcaption>Explora la región de rechazo</figcaption>
<div class="controls" role="group" aria-label="Nivel de significancia">
<button type="button" data-alpha="0">1%</button><button type="button" data-alpha="1">5%</button><button type="button" data-alpha="2">10%</button>
</div><svg viewBox="0 0 640 115" role="img" aria-label="Estadístico observado y regiones de rechazo"></svg><p aria-live="polite"></p></figure>'''
    output = f'<details class="solution"><summary>Salida de referencia de R</summary><pre>{e(results["output"][i-1].strip())}</pre></details>'
    worked_example = block(code) + output
    if i >= 5:
        worked_example = (f'<h4>Resultados para comentar</h4><pre>{e(results["output"][i-1].strip())}</pre>'
                          f'<details class="solution"><summary>Ver código del remuestreo</summary>{block(code)}</details>')
    slides.append(f'''<article class="slide" id="{anchor}"><details>
<summary class="slide-head">{e(name)}<span>LÁMINA {i:02} · {minutes} min</span></summary>
<div class="slide-body"><p>{e(explanation)}</p>{worked_example}
{demo}<h4>Tu turno</h4><p>{e(exercise)}</p>
<details class="solution"><summary>Ver solución</summary><p>{e(answer)}</p>{block(solution)}</details>
</div></details></article>''')

assert elapsed == 30
cells.insert(1, dict(cell_type='markdown',metadata={},id='agenda',source=['## Agenda de 30 minutos\n']+[f'- {a[1]} min · {a[0]}\n' for a in activities]))
notebook = dict(cells=cells, nbformat=4, nbformat_minor=5, metadata=dict(
    kernelspec=dict(display_name='R', language='R', name='ir'),
    language_info=dict(name='R', file_extension='.r', mimetype='text/x-r-source')))
(root / 'clase-taller-7-9.ipynb').write_text(json.dumps(notebook, ensure_ascii=False, indent=2)+'\n')
previous = (root.parent / 'clase-6-taller/index.html').read_text()
head = previous.split('<main id="inicio">', 1)[0]
head = head.replace('Clase 6 · Interpretación de modelos en R · UTFSM', title)
head = head.replace('href="taller6.css"', 'href="../clase-6-taller/taller6.css"')
head = head.replace('<a href="#inicio" aria-current="page">Clase 6</a>', '<a href="../clase-6-taller/">Clase 6</a><a href="#inicio" aria-current="page">Inferencia en R</a>')
head = head.replace('<a href="#inicio" aria-current="page">Clase 6 · Interpretación de modelos</a>', '<a href="../clase-6-taller/">Clase 6 · Interpretación de modelos</a><a href="#inicio" aria-current="page">Inferencia estadística aplicada</a>')
page = head + f'''<main id="inicio"><div class="hero"><h1>{title}</h1>
<div class="session-meta"><span>Taller presencial</span><span>30 min de preparación</span><span>60 min de evaluación</span></div><p>{intro}</p>
<div class="downloads"><a href="clase-taller-7-9.ipynb" download>Descargar notebook R</a>
<a href="https://colab.research.google.com/github/IvanRenatoC/UTFSM-econometria/blob/main/clase-7-9-taller/clase-taller-7-9.ipynb">Abrir en Colab</a></div>
<h2>Niveles de significación del taller</h2>
<div class="session-meta"><span><strong>10%</strong> · t individuales</span><span><strong>1%</strong> · F conjunto</span><span><strong>5%</strong> · nivel nominal del remuestreo</span></div>
<p>Rechaza H₀ cuando el valor p es menor que α. En el remuestreo, compara la frecuencia de rechazos falsos con el 5% nominal.</p>
<h2>Agenda e índice</h2><ol class="agenda">{''.join(agenda)}</ol>
<p><a href="{official}">Abrir el Taller 1 oficial</a></p>
</div><div class="content">{''.join(slides)}</div></main></div>
<script id="estadisticos" type="application/json">{json.dumps(results['numeric'])}</script>
<script src="interactivos.js"></script></body></html>'''
(root / 'index.html').write_text('\n'.join(line.rstrip() for line in page.splitlines())+'\n')

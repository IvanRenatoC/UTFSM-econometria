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

def rejection_curves():
    charts = []
    gl, one_tail, two_tails = results['tails']
    cases = (
        ('Cola izquierda', [(-4, -one_tail, '5%')]),
        ('Cola derecha', [(one_tail, 4, '5%')]),
        ('Dos colas', [(-4, -two_tails, '2,5%'), (two_tails, 4, '2,5%')]),
    )
    def x(z):
        return 180 + 40 * z

    def curve(start, end):
        values = [start + (end - start) * i / 100 for i in range(101)]
        return ' '.join(f'{x(z):.2f},{120 - 85 * (1 + z*z/gl)**(-(gl+1)/2):.2f}' for z in values)

    for index, (name, tails) in enumerate(cases):
        pattern = f'achurado-cola-{index}'
        regions = []
        for start, end, percent in tails:
            cutoff = end if start == -4 else start
            label = f'{cutoff:.3f}'.replace('-', '−').replace('.', ',')
            regions.append(f"""
<polygon points="{x(start)},120 {curve(start, end)} {x(end)},120" fill="url(#{pattern})" stroke="#005F96"/>
<line x1="{x(cutoff)}" x2="{x(cutoff)}" y1="76" y2="120" stroke="#005F96" stroke-dasharray="3 3"/>
<text x="{x(cutoff)}" y="140" text-anchor="middle">{label}</text>
<text x="{x((start+end)/2)}" y="71" text-anchor="middle" fill="#005F96">{percent}</text>""")
        charts.append(f"""<figure style="margin:0">
<figcaption><strong>{name}</strong></figcaption>
<svg viewBox="0 0 360 155" width="360" style="max-width:100%" role="img" aria-label="{name}. {len(tails)} regiones de rechazo achuradas.">
<defs><pattern id="{pattern}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#e7f1f8"/><path d="M0 0V6" stroke="#005F96" stroke-width="2"/></pattern></defs>
<line x1="18" x2="342" y1="120" y2="120" stroke="currentColor"/>
{''.join(regions)}
<polyline points="{curve(-4, 4)}" fill="none" stroke="currentColor" stroke-width="2"/>
<text x="180" y="140" text-anchor="middle">0</text><text x="340" y="140" text-anchor="end">t</text>
</svg></figure>""")
    return '<h4>Regiones de rechazo bajo la distribución t de Student</h4>' + (
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:1rem">'
        + ''.join(charts) + '</div><p>El área achurada indica dónde se rechaza H₀. Cada gráfico tiene un área total de rechazo del 5%.</p>')


def consistency_demo(code):
    reference_simple, reference_exper, *rows = results['consistency']
    buttons, panels = [], []
    previous_sd = None
    def number(value):
        return f'{value:.3f}'.replace('.', ',')
    for i, (n, mean_simple, sd_simple, mean_exper, sd_exper) in enumerate(zip(
            rows[::5], rows[1::5], rows[2::5], rows[3::5], rows[4::5])):
        n = int(n)
        panel = f'consistencia-n{n}'
        buttons.append(f'<button type="button" aria-controls="{panel}" aria-pressed="{str(i == 0).lower()}">n = {n}</button>')
        rows_text = ''.join(
            f'<tr><th scope="row">{model}</th><td>{number(reference)}</td><td>{number(mean)}</td><td>{number(sd)}</td></tr>'
            for model, reference, mean, sd in (
                ('Solo educación', reference_simple, mean_simple, sd_simple),
                ('Educación y experiencia', reference_exper, mean_exper, sd_exper)))
        precision = (f'La desviación del modelo simple es {number(sd_simple)}.'
                     if previous_sd is None else
                     f'Al pasar de {n // 4} a {n} filas, la desviación del modelo simple baja de {number(previous_sd)} a {number(sd_simple)}.')
        panels.append(f"""<div id="{panel}"{' hidden' if i else ''}>
<h4>350 repeticiones con {n} filas por muestra</h4>
<div style="overflow-x: auto"><table><caption>Pendiente de educación en USD por hora por año adicional</caption>
<thead><tr><th>Modelo</th><th>Referencia</th><th>Media</th><th>Desv. estándar</th></tr></thead>
<tbody>{rows_text}</tbody></table></div>
<p><strong>Centro de las estimaciones.</strong> La media del modelo simple está a {number(abs(mean_simple - reference_simple))} de su referencia y la del modelo con experiencia a {number(abs(mean_exper - reference_exper))} de la suya. Compara cada media con la referencia de su propia fila.</p>
<p><strong>Precisión al aumentar n.</strong> {precision} La desviación mide cuánto cambia la pendiente entre sorteos.</p>
<p><strong>Variable omitida.</strong> Las referencias de los dos modelos están separadas por {number(abs(reference_simple - reference_exper))}. Ganar precisión al aumentar n no borra esa diferencia. Las referencias describen dos asociaciones en wage1.</p></div>""")
        previous_sd = sd_simple
    return f"""<section class="demo" data-consistencia>
<div class="controls" role="group" aria-label="Tamaño de cada muestra">{''.join(buttons)}</div>
<div aria-live="polite">{''.join(panels)}</div></section>
<details class="solution"><summary>Simulación</summary>
<p>El primer <code>for</code> recorre los tamaños de muestra. Para cada tamaño, el segundo <code>for</code> repite el sorteo 350 veces. En cada vuelta ajustas los dos modelos y guardas sus pendientes en dos vectores. Al terminar calculas la media y la desviación estándar de cada vector.</p>
{block(code)}</details>"""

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
    if i in (2, 3, 5):
        test = {2: 0, 3: 3, 5: 2}[i]
        demo = f'''<figure class="demo" data-test="{test}">
<figcaption>Explora la región de rechazo</figcaption>
<div class="controls" role="group" aria-label="Nivel de significancia">
<button type="button" data-alpha="0">1%</button><button type="button" data-alpha="1">5%</button><button type="button" data-alpha="2">10%</button>
</div><svg viewBox="0 0 640 115" role="img" aria-label="Estadístico observado y regiones de rechazo"></svg><p aria-live="polite"></p></figure>'''
    output = f'<details class="solution"><summary>Salida de referencia de R</summary><pre>{e(results["output"][i-1].strip())}</pre></details>'
    worked_example = block(code) + output
    if i == 4:
        gl, one_tail, two_tails = results['tails']
        one_tail = f'{one_tail:.3f}'.replace('.', ',')
        two_tails = f'{two_tails:.3f}'.replace('.', ',')
        worked_example = f"""<div style="overflow-x: auto"><table>
<caption>Hipótesis y región de rechazo al 5% con la distribución t de Student ({int(gl)} grados de libertad)</caption>
<thead><tr><th scope="col">Prueba</th><th scope="col">H₀</th><th scope="col">H₁</th><th scope="col">Rechaza H₀ si…</th></tr></thead>
<tbody>
<tr><th scope="row">← Izquierda</th><td>β₁ = 0</td><td>β₁ &lt; 0</td><td>t &lt; −{one_tail}</td></tr>
<tr><th scope="row">Derecha →</th><td>β₁ = 0</td><td>β₁ &gt; 0</td><td>t &gt; {one_tail}</td></tr>
<tr><th scope="row">← Bilateral →</th><td>β₁ = 0</td><td>β₁ ≠ 0</td><td>t &lt; −{two_tails} o t &gt; {two_tails}</td></tr>
</tbody></table></div>
<p>En una cola va todo el 5%. En dos colas va el 2,5% en cada extremo. En las tres pruebas calculamos el umbral bajo H₀: β₁ = 0.</p>""" + rejection_curves() + worked_example
    if i == 6:
        worked_example = consistency_demo(code)
    if i == 7:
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

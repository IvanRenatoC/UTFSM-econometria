const values = JSON.parse(document.querySelector('#estadisticos').textContent);
const format = v => Number(v).toLocaleString('es-CL', {maximumFractionDigits: 3});
function openSlide() {
  const slide = document.getElementById(location.hash.slice(1));
  const panel = slide?.querySelector('details');
  if (panel) panel.open = true;
}
addEventListener('hashchange', openSlide);
openSlide();

for (const button of document.querySelectorAll('.copy')) {
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(button.nextElementSibling.textContent);
      button.textContent = 'Copiado';
    } catch {
      button.textContent = 'Selecciona el código para copiarlo';
    }
  });
}

for (const figure of document.querySelectorAll('[data-test]')) {
  const test = Number(figure.dataset.test);
  const isF = test === 2;
  const observed = test === 3 ? values[12] : values[test];
  const p = test === 3 ? 0.07 : values[3 + test];
  const buttons = [...figure.querySelectorAll('button')];
  function draw(index) {
    const alpha = [0.01, 0.05, 0.1][index];
    const critical = values[6 + 2 * index + Number(isF)];
    const extent = Math.max(Math.abs(observed), critical) * 1.18;
    const minimum = isF ? 0 : -extent;
    const x = value => 25 + 590 * (value - minimum) / (extent - minimum);
    const right = x(critical);
    const position = x(observed);
    const leftTail = isF ? '' : '<rect x="25" y="32" width="' + (x(-critical)-25) + '" height="34" fill="#f7cf92"/>';
    figure.querySelector('svg').innerHTML = '<title>Regiones de rechazo y estadístico observado</title>' +
      '<rect x="25" y="32" width="590" height="34" fill="#eaf0f6"/>' + leftTail +
      '<rect x="' + right + '" y="32" width="' + (615-right) + '" height="34" fill="#f7cf92"/>' +
      '<line x1="' + position + '" x2="' + position + '" y1="26" y2="73" stroke="#005F96" stroke-width="4"/>' +
      '<text x="25" y="98" fill="#1b2a5e">Naranja · rechazo</text>' +
      '<text x="615" y="98" text-anchor="end" fill="#005F96">Azul · estadístico observado</text>';
    figure.querySelector('p').textContent = (isF ? 'F' : 't') + ' = ' + format(observed) +
      '. Umbral ' + (isF ? '' : '±') + format(critical) + '. Valor p = ' + p.toPrecision(4) +
      '. Al ' + format(100 * alpha) + '%, ' + (p < alpha ? 'se rechaza' : 'no se rechaza') + ' H₀.';
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
  }
  buttons.forEach((button, i) => button.addEventListener('click', () => draw(i)));
  draw(isF ? 0 : test === 3 ? 1 : 2);
}

for (const example of document.querySelectorAll('[data-consistencia]')) {
  const buttons = [...example.querySelectorAll('button[aria-controls]')];
  for (const button of buttons) {
    button.addEventListener('click', () => {
      for (const option of buttons) {
        const selected = option === button;
        option.setAttribute('aria-pressed', String(selected));
        document.getElementById(option.getAttribute('aria-controls')).hidden = !selected;
      }
    });
  }
}

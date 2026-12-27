// The page and tests/explorer.test.js both use groupOf(). It repeats in
// JavaScript what segments.py does, so that nothing typed here leaves the browser.
function groupOf(model, customer) {
  const values = model.features.map((name, i) => {
    let value = customer[name];
    if (model.log.includes(name)) value = Math.log1p(value);
    if (model.root.includes(name)) value = Math.sqrt(value);
    return (value - model.mean[i]) / model.scale[i];
  });
  const distances = model.centers.map((center) => center.reduce((sum, c, i) => sum + (c - values[i]) ** 2, 0));
  return distances.indexOf(Math.min(...distances));
}

const GROUPS = [
  { name: 'Occasional shoppers', color: '#5546d6', idea: 'They look often and buy little. A small first offer may work better than a catalog.' },
  { name: 'Deal-hunting families', color: '#c8651b', idea: 'They use the most discounts and buy online. Tell them about offers for families on the website.' },
  { name: 'Big spenders', color: '#0f8f7e', idea: 'They rarely need a discount and like the catalog and the store. Service and new products may matter more.' },
];

if (typeof module !== 'undefined') module.exports = { groupOf, GROUPS };

if (typeof document !== 'undefined') {
  const $ = (id) => document.getElementById(id);
  const money = (value) => Math.round(value).toLocaleString('en-US');

  function drawPoints(points) {
    const maxIncome = 120000;
    const maxSpending = 2600;
    for (const [income, spending, group] of points) {
      const point = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      point.setAttribute('cx', 58 + Math.min(spending / maxSpending, 1) * 455);
      point.setAttribute('cy', 265 - Math.min(income / maxIncome, 1) * 240);
      point.setAttribute('r', 3);
      point.setAttribute('fill', GROUPS[group].color);
      point.setAttribute('opacity', '.6');
      point.dataset.cluster = String(group);
      $('scatter-points').append(point);
    }
  }

  function select(cluster, groups) {
    document.querySelectorAll('.chart-controls button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.cluster === cluster)));
    document.querySelectorAll('#scatter-points circle').forEach((point) => {
      point.setAttribute('opacity', cluster === 'all' ? '.6' : point.dataset.cluster === cluster ? '.85' : '.06');
    });
    const total = groups.reduce((sum, g) => sum + g.size, 0);
    $('chart-status').textContent = cluster === 'all'
      ? `${money(total)} customers in three groups. A sample of 600 is shown.`
      : `${GROUPS[cluster].name}: ${money(groups[cluster].size)} customers, ${Math.round(groups[cluster].size / total * 100)}% of all`;
  }

  function fillTable(groups) {
    const rows = [
      ['Customers', (g) => money(g.size)],
      ['Income a year', (g) => money(g.Income)],
      ['Spent in two years', (g) => money(g.Spending)],
      ['Children at home', (g) => g.Children.toFixed(1)],
      ['Purchases with a discount', (g) => g.Deals.toFixed(1)],
      ['Purchases on the website', (g) => g.Web.toFixed(1)],
      ['Purchases from the catalog', (g) => g.Catalog.toFixed(1)],
      ['Purchases in the store', (g) => g.Store.toFixed(1)],
      ['Website visits a month', (g) => g.Visits.toFixed(1)],
      ['Accepted the last offer', (g) => `${Math.round(g.Response * 100)}%`],
    ];
    const table = $('profile');
    const head = table.createTHead().insertRow();
    head.append(document.createElement('td'));
    GROUPS.forEach((group) => {
      const cell = document.createElement('th');
      cell.scope = 'col';
      const swatch = document.createElement('span');
      swatch.className = 'swatch';
      swatch.style.setProperty('--swatch', group.color);
      cell.append(swatch, ' ', group.name);
      head.append(cell);
    });
    const body = table.createTBody();
    rows.forEach(([label, value]) => {
      const row = body.insertRow();
      const cell = document.createElement('th');
      cell.scope = 'row';
      cell.textContent = label;
      row.append(cell);
      groups.forEach((group) => { row.insertCell().textContent = value(group); });
    });
  }

  function showResult(data) {
    const form = $('customer');
    if (!form.checkValidity()) return;
    const customer = Object.fromEntries(data.model.features.map((name) => [name, Number(form.elements[name].value)]));
    const group = groupOf(data.model, customer);
    $('result-name').textContent = GROUPS[group].name;
    $('result-name').style.color = GROUPS[group].color;
    $('result-idea').textContent = GROUPS[group].idea;
  }

  fetch('segments.json').then((res) => {
    if (!res.ok) throw new Error(res.status);
    return res.json();
  }).then((data) => {
    drawPoints(data.points);
    fillTable(data.groups);
    select('all', data.groups);
    document.querySelectorAll('.chart-controls button').forEach((b) => b.addEventListener('click', () => select(b.dataset.cluster, data.groups)));
    $('customer').addEventListener('input', () => showResult(data));
    $('customer').addEventListener('submit', (event) => event.preventDefault());
    showResult(data);
  }).catch(() => {
    $('chart-status').textContent = 'The data could not be loaded. Open the page through a web server, not as a file.';
  });

  document.querySelectorAll('.mobile-menu a').forEach((link) => {
    link.addEventListener('click', () => {
      link.closest('details').open = false;
      const target = document.querySelector(link.getAttribute('href'));
      target.setAttribute('tabindex', '-1');
      target.focus({ preventScroll: true });
    });
  });
}

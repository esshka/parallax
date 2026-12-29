'use strict';

const get = id => document.getElementById(id);

// Draw the same ribbed surface from different angles. Each rib is a closed ellipse.
const ns = 'http://www.w3.org/2000/svg';
const pi = Math.PI;
function svg(parent, tag, attributes) {
  const element = document.createElementNS(ns, tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  parent.append(element);
  return element;
}

for (let i = 0; i < 120; i++) {
  svg(get('marks'), 'path', {
    d: 'M320 27v' + (i % 10 === 0 ? 13 : i % 5 === 0 ? 8 : 3),
    transform: 'rotate(' + i * 3 + ' 320 265)',
    stroke: '#829a8c',
    'stroke-width': i % 5 === 0 ? 1.25 : .72
  });
}
const ribs = Array.from({length: 158}, () =>
  svg(get('form'), 'circle', {r: 1, 'vector-effect': 'non-scaling-stroke', 'stroke-width': 1.16})
);

function drawFigure() {
  const angle = Number(get('angle').value);
  const tilt = (.66 + .22 * Math.sin(angle / 36));
  const turn = -angle * pi / 180;
  const project = (x, y, z) => {
    const v = Math.cos(tilt) * y + Math.sin(tilt) * z;
    return [x * Math.cos(turn) - v * Math.sin(turn), x * Math.sin(turn) + v * Math.cos(turn)];
  };
  const phase = angle * pi / 90;
  // Orbit from the far edge toward the viewer on both sides of the figure.
  ribs.forEach((rib, i) => {
    const t = pi / 2 + (i % 2 ? 1 : -1) * (Math.floor(i / 2) + .5) * 2 * pi / ribs.length;
    const u = Math.cos(t), v = Math.sin(t);
    const wave = t + phase;
    const twist = t * 1.5 + phase;
    const r = 169 + 10 * Math.sin(3 * wave);
    const [x,y] = project(r * u, r * v, 49 * Math.sin(2 * wave));
    const width = 116 + 12 * Math.sin(wave);
    const thick = 54 + 12 * Math.cos(2 * wave);
    const c = Math.cos(twist), s = Math.sin(twist);
    const [a,b] = project(width * c * u, width * c * v, width * s);
    const [m,n] = project(-thick * s * u, -thick * s * v, thick * c);
    rib.setAttribute('transform', 'matrix(' + [a,b,m,n,320+x,265+y].join(' ') + ')');
    rib.setAttribute('stroke', v > 0 ? '#45796b' : '#0a4d43');
    rib.setAttribute('fill-opacity', '.78');
  });
  get('sight').setAttribute('transform', 'rotate(' + (-angle * .8) + ' 320 265)');
  get('degrees').textContent = angle + '°';
}
get('angle').addEventListener('input', drawFigure);
let dragStart;
get('lens').addEventListener('pointerdown', event => {
  dragStart = [event.clientX, Number(get('angle').value)];
  get('lens').setPointerCapture(event.pointerId);
});
get('lens').addEventListener('pointermove', event => {
  if (!get('lens').hasPointerCapture(event.pointerId)) return;
  const dx = (event.clientX - dragStart[0]) / get('lens').clientWidth;
  get('angle').value = Math.round(dragStart[1] + dx * 150);
  drawFigure();
});
drawFigure();

// The five criteria in demo/analysis.json. The budget weight is the only variable.
const options = [
  ['Specialist rotation', [3, 3, 4, 2, 1]],
  ['Short-term contractors', [4, 1, 3, 1, 4]],
  ['Self-service guides', [1, 4, 1, 4, 3]]
];
const comparison = get('comparison');
const rows = options.map(([label]) => {
  const row = document.createElement('div');
  row.className = 'score';
  row.innerHTML = '<div class="line"><span></span><strong></strong></div><div class="track"><div class="fill"></div></div>';
  row.querySelector('span').textContent = label;
  comparison.append(row);
  return row;
});
function updateScores() {
  const budget = Number(get('budget').value);
  const weights = [5, budget, 3, 2, 2];
  const scores = options.map(([, ratings]) =>
    ratings.reduce((sum, rating, i) => sum + weights[i] * rating, 0) * 25 / (12 + budget)
  );
  const max = Math.max(...scores);
  const tie = scores.filter(score => score === max).length > 1;
  rows.forEach((row, i) => {
    row.classList.toggle('leading', !tie && max === scores[i]);
    row.querySelector('strong').textContent = scores[i].toFixed(1);
    row.querySelector('.fill').style.width = scores[i] + '%';
  });
  get('budget').style.setProperty('--pos', budget * 20 + '%');
  get('weight').textContent = budget + ' / 5';
  get('explain').textContent = tie
    ? 'Rotation and contractors tie. At this weight, the extra capacity balances the smaller reserve.'
    : scores[1] === max
      ? 'Contractors lead. Extra capacity matters more when keeping a reserve carries less weight.'
      : 'A specialist rotation preserves enough budget to edge out contractors.';
  get('flip').textContent = budget === 4 ? 'Remove this preference ↗' : 'Restore original weight ↺';
}
get('budget').addEventListener('input', updateScores);
get('flip').addEventListener('click', () => {
  get('budget').value = get('budget').value === '4' ? 0 : 4;
  updateScores();
});
updateScores();

// Conflict marks from demo/diagnose/analysis.json. A strong conflict is 2. The case also has an
// assumption, included in `fixed`, and an open question that could add up to 2 points to any explanation.
const facts = [['fact-completions', 2], ['fact-payments', 4], ['fact-test', 1]];
const explanations = [
  {label: 'Reporting loss alone', marks: [0, 0, 0], fixed: 0},
  {label: 'Reporting loss and real decline', marks: [0, 0, 0], fixed: 1},
  {label: 'Real decline alone', marks: [0, 1, 1], fixed: 0},
  {label: 'Full checkout outage', marks: [2, 2, 1], fixed: 0}
];
const unknown = 2, widest = 7;
const causes = explanations.map(({label}) => {
  const row = document.createElement('div');
  row.className = 'score';
  row.innerHTML = '<div class="line"><span></span><strong></strong></div><div class="track"><div class="fill"></div><div class="unknown"></div></div>';
  row.querySelector('span').textContent = label;
  get('explanations').append(row);
  return row;
});
function updateDiagnosis() {
  const [completions, payments, test] = facts.map(([id]) => get(id).checked);
  const on = [completions, payments, test];
  const results = explanations.map(({marks, fixed}) => ({
    low: marks.reduce((sum, mark, i) => sum + (on[i] ? mark * facts[i][1] : 0), fixed),
    rejected: marks.some((mark, i) => on[i] && mark === 2)
  }));
  const best = Math.min(...results.filter(r => !r.rejected).map(r => r.low + unknown));
  results.forEach(({low, rejected}, i) => {
    const row = causes[i];
    row.classList.toggle('weaker', !rejected && low > best);
    row.classList.toggle('rejected', rejected);
    row.querySelector('strong').textContent = rejected ? 'Rejected' : low + '–' + (low + unknown);
    row.querySelector('.fill').style.width = (rejected ? 0 : low / widest * 100) + '%';
    row.querySelector('.unknown').style.width = (rejected ? 0 : unknown / widest * 100) + '%';
  });
  get('reading').textContent = payments
    ? (completions && !test
      ? 'One test run changes little. The payment count still does the work.'
      : 'Almost as many orders were paid. A real decline alone is a weak explanation, and a full outage is rejected.')
    : completions
      ? 'Without the payment count, a real decline is back in play. The outage stays rejected, because 160 checkouts went through.'
      : 'Without both counts, no explanation is weaker. Even a full outage is possible again.';
}
facts.forEach(([id]) => get(id).addEventListener('change', updateDiagnosis));
updateDiagnosis();

// For a GitHub project page, derive the marketplace source from the publishing URL.
// Local previews and custom domains use the checkout-based installation commands.
function projectSource() {
  const match = location.hostname.match(/^([a-z0-9-]+)\.github\.io$/i);
  const repo = location.pathname.split('/')[1];
  if (!match || !/^[a-z0-9_-][a-z0-9_.-]*$/i.test(repo) || repo === 'index.html') return '';
  return match[1] + '/' + repo;
}
const repo = projectSource();
if (repo) {
  const link = document.querySelector('[data-repo]');
  link.href = 'https://github.com/' + repo;
  link.textContent = 'GitHub ↗';
  get('setup-note').textContent = 'Choose your agent and run these commands in a terminal. Start a fresh session in the project you want to analyze.';
}
const agents = {
  codex: {name: 'Codex', install: 'add', prefix: '$'},
  claude: {name: 'Claude Code', install: 'install', prefix: '/'}
};
let selected = 'codex';
function configure(agent) {
  selected = agent;
  const info = agents[agent];
  for (const button of document.querySelectorAll('[data-agent]')) {
    button.setAttribute('aria-pressed', String(button.dataset.agent === agent));
  }
  const source = repo || '"$PWD"';
  get('command').textContent = agent + ' plugin marketplace add ' + source + '\n' +
    agent + ' plugin ' + info.install + ' parallax@parallax-tools';
  const example = document.querySelector('#modes details[open] blockquote') || document.querySelector('#modes blockquote');
  get('prompt-label').textContent = 'In ' + info.name;
  get('prompt').textContent = info.prefix + 'parallax:parallax ' + example.textContent;
  get('copy-status').textContent = '';
}
document.querySelectorAll('[data-agent]').forEach(button => {
  button.addEventListener('click', () => configure(button.dataset.agent));
});
document.querySelectorAll('details').forEach(detail => {
  detail.addEventListener('toggle', () => {
    if (detail.open) {
      document.querySelectorAll('details').forEach(other => {
        if (other !== detail) other.open = false;
      });
    }
    configure(selected);
  });
});
configure(selected);

document.querySelectorAll('[data-copy]').forEach(button => {
  button.addEventListener('click', async () => {
    const target = get(button.dataset.copy);
    try {
      await navigator.clipboard.writeText(target.textContent);
      button.textContent = 'Copied ✓';
      setTimeout(() => { button.textContent = 'Copy'; }, 1800);
      get('copy-status').textContent = '';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(target);
      window.getSelection().removeAllRanges();
      window.getSelection().addRange(range);
      get('copy-status').textContent = 'Text selected. Press Ctrl+C or ⌘C to copy.';
    }
  });
});

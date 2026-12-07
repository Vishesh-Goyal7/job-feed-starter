'use strict';
const form = document.querySelector('#filters');
const query = document.querySelector('#query');
const city = document.querySelector('#city');
const grid = document.querySelector('#jobs');
const count = document.querySelector('#result-count');
const clear = document.querySelector('#clear');
const message = document.querySelector('#message');
const messageAction = document.querySelector('#message-action');
const more = document.querySelector('#show-more');
const initial = new URLSearchParams(location.search);
query.value = initial.get('q') || '';
let results = [];
let shown = 12;
let controller;
let timer;
let requestId = 0;
let action = () => {};
const dateFormat = new Intl.DateTimeFormat('en-IN', {day: 'numeric', month: 'short'});
function node(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}
function card(job) {
  const article = node('article', 'job-card');
  const top = node('div', 'card-top');
  const words = job.company.split(/\s+/);
  const icon = node('span', 'company-icon', words.slice(0, 2).map(word => word[0]).join('').toUpperCase());
  icon.setAttribute('aria-hidden', 'true');
  icon.dataset.tone = String([...job.company].reduce((sum, char) => sum + char.charCodeAt(0), 0) % 3);
  const company = node('div', 'company-name', job.company);
  const date = node('time', 'card-date', 'Posted ' + dateFormat.format(new Date(job.posted_on + 'T00:00:00')));
  date.dateTime = job.posted_on;
  company.append(date);
  top.append(icon, company);
  const meta = node('div', 'job-meta');
  meta.append(node('span', '', job.city), node('span', '', job.experience));
  const bottom = node('div', 'card-bottom');
  bottom.append(node('span', '', 'Fictional opportunity'));
  // Every supplied URL is example data. Do not imply a live application is available.
  const link = node('a', 'demo-link', 'Example listing');
  try {
    const url = new URL(job.url);
    if (url.protocol === 'https:' || url.protocol === 'http:') {
      link.href = url.href;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.setAttribute('aria-label', `Example listing for ${job.title} at ${job.company} (opens a new tab)`);
      bottom.append(link);
    }
  } catch { /* Omit unusable links while preserving the job. */ }
  article.append(top, node('h3', '', job.title), meta, bottom);
  return article;
}
function render() {
  grid.replaceChildren(...results.slice(0, shown).map(card));
  more.hidden = shown >= results.length;
  more.textContent = `Show more opportunities (${results.length - Math.min(shown, results.length)} remaining)`;
}
function showMessage(title, text, label, callback) {
  document.querySelector('#message-title').textContent = title;
  document.querySelector('#message-text').textContent = text;
  messageAction.textContent = label;
  action = callback;
  message.hidden = false;
}
function resetFilters() {
  query.value = '';
  city.value = '';
  fetchJobs();
}
async function fetchJobs() {
  clearTimeout(timer);
  if (controller) controller.abort();
  controller = new AbortController();
  const activeController = controller;
  const id = ++requestId;
  const params = new URLSearchParams();
  if (query.value.trim()) params.set('q', query.value.trim());
  if (city.value) params.set('city', city.value);
  history.replaceState(null, '', location.pathname + (params.size ? '?' + params : ''));
  clear.hidden = !params.size;
  message.hidden = true;
  more.hidden = true;
  grid.setAttribute('aria-busy', 'true');
  grid.replaceChildren(...Array.from({length: 6}, () => {
    const skeleton = node('div', 'loading-card');
    skeleton.setAttribute('aria-hidden', 'true');
    return skeleton;
  }));
  count.textContent = 'Loading opportunities…';
  const timeout = setTimeout(() => activeController.abort(), 10000);
  try {
    const response = await fetch('/jobs?' + params, {signal: activeController.signal});
    if (!response.ok) throw new Error('Request failed');
    const data = await response.json();
    if (!Array.isArray(data)) throw new Error('Invalid response');
    if (id !== requestId) return;
    results = data;
    shown = 12;
    render();
    count.textContent = `${results.length} ${results.length === 1 ? 'opportunity' : 'opportunities'} for your first step`;
    if (!results.length) showMessage('A different search could open a door.', 'Try another role or choose all locations to explore more opportunities.', 'Clear filters', resetFilters);
  } catch (error) {
    if (id !== requestId) return;
    grid.replaceChildren();
    count.textContent = 'Opportunities unavailable';
    showMessage('We couldn’t load the board.', 'Check your connection and try again.', 'Try again', fetchJobs);
  } finally {
    clearTimeout(timeout);
    if (id === requestId) grid.setAttribute('aria-busy', 'false');
  }
}
form.addEventListener('submit', event => {event.preventDefault(); fetchJobs();});
query.addEventListener('input', () => {clearTimeout(timer); timer = setTimeout(fetchJobs, 300);});
city.addEventListener('change', fetchJobs);
clear.addEventListener('click', resetFilters);
messageAction.addEventListener('click', () => action());
more.addEventListener('click', () => {shown += 12; render(); count.textContent = `Showing ${Math.min(shown, results.length)} of ${results.length} opportunities`;});
async function initialize() {
  try {
    const response = await fetch('/cities', {signal: AbortSignal.timeout(10000)});
    if (!response.ok) throw new Error('Could not load locations');
    const cities = await response.json();
    cities.forEach(name => { const option = node('option', '', name); option.value = name; city.append(option); });
    const selected = initial.get('city');
    if (selected && !cities.includes(selected)) {
      const option = node('option', '', selected); option.value = selected; city.append(option);
    }
    city.value = selected || '';
    await fetchJobs();
  } catch {
    grid.setAttribute('aria-busy', 'false');
    count.textContent = 'Opportunities unavailable';
    showMessage('We couldn’t load the board.', 'Check your connection and try again.', 'Try again', initialize);
  }
}
initialize();

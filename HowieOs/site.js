'use strict';

const query = selector => document.querySelector(selector);
const menu = query('.menu-toggle');
menu.addEventListener('click', () => {
  const expanded = menu.getAttribute('aria-expanded') !== 'true';
  menu.setAttribute('aria-expanded', String(expanded));
  query('#nav-links').classList.toggle('is-open', expanded);
});
query('#nav-links').addEventListener('click', event => {
  if (event.target.closest('a')) {
    menu.setAttribute('aria-expanded', 'false');
    query('#nav-links').classList.remove('is-open');
  }
});

function plain(value) {
  return String(value).replace(/\[\[([^|\]]+)\|([^\]]+)\]\]/g, '$2')
    .replace(/\*\*|\[\[|\]\]/g, '');
}
const stop = new Set('a an the is are was were what who where when why how do does did of to in on for about tell me please can you your i my it this that with and or from as has have his her their'.split(' '));
const normalized = {rebuilt:'rebuild', rebuilding:'rebuild', created:'create', creates:'create', creating:'create', triggered:'create', trigger:'create', originally:'original'};
function words(text) {
  return (text.toLowerCase().match(/[a-z0-9]+/g) || [])
    .filter(word => !stop.has(word)).map(word => normalized[word] || word);
}
let entries = [];
let passages = [];
let weights = new Map();
const aliases = {barry:'barry-the-bear', howie:'widemouth-howie', nerith:'original-civilization', bertha:'bertha', hubert:'hubert', dev:'dev', blueberry:'blueberry-the-bear'};
function answer(question) {
  const lower = question.toLowerCase().trim();
  if (/^(hi|hey|hello|howie)[!.?]*$/.test(lower)) {
    return {text:'HEEEEEY! Ask me about Nerith, Barry, the Big Bang, or anyone in the wiki.'};
  }
  const reflection = {i:'you', am:'are', my:'your', me:'you', you:'I', your:'my', was:'were'};
  for (const [pattern, response] of [
    [/^i (?:am|feel) (.+)/i, text => `What makes you feel ${text}?`],
    [/^i want (.+)/i, text => `What would change if you had ${text}?`],
    [/^i can't (.+)/i, text => `What makes ${text} difficult right now?`],
    [/^because (.+)/i, text => `Is ${text} the whole reason, or is there more?`]
  ]) {
    const match = question.match(pattern);
    if (match) {
      const text = match[1].replace(/[.!?]+$/, '').split(/\s+/).map(word => reflection[word.toLowerCase()] || word).join(' ');
      return {text: 'HEEEEY. ' + response(text)};
    }
  }
  const identity = lower.match(/^(?:who|what) (?:is|was|are) (.+?)[?.!]*$/);
  if (identity) {
    const name = identity[1].replace(/[ ?.]+$/, '');
    const entry = entries.find(item => item.id === aliases[name] || item.title.toLowerCase() === name);
    if (entry) return {text: plain(entry.summary), entry};
  }
  const tokens = [...new Set(words(question))];
  let best;
  let bestScore = 0;
  for (const passage of passages) {
    const body = new Set(words(passage.text));
    const title = new Set(words(passage.entry.title));
    const heading = new Set(words(passage.heading));
    let score = tokens.reduce((sum, token) => sum + (weights.get(token) || 1) *
      (body.has(token) ? 1 : title.has(token) ? .24 : heading.has(token) ? .1 : 0), 0);
    if (lower.startsWith('why') && /because|guilt|reason/.test(passage.text.toLowerCase())) score += .65;
    if (body.size < 8) score *= .75;
    if (score > bestScore) {bestScore = score; best = passage;}
  }
  if (best && bestScore > 1.8 && tokens.some(token => words(best.text).includes(token))) {
    return {text: plain(best.text), entry: best.entry};
  }
  return {text:'That is outside my little wiki brain. Try a character name, Nerith, or the Big Bang.'};
}

function showArticle(entry) {
  query('#article-title').textContent = entry.title;
  const body = query('#article-body');
  body.replaceChildren();
  function add(tag, text) {
    const item = document.createElement(tag);
    item.textContent = plain(text);
    body.append(item);
  }
  add('p', entry.summary);
  for (const section of entry.sections || []) {
    add('h3', section.heading);
    for (const paragraph of section.paragraphs || []) add('p', paragraph);
  }
  query('#article-dialog').showModal();
}
query('.dialog-close').addEventListener('click', () => query('#article-dialog').close());
function message(role, text, entry) {
  const item = document.createElement('div');
  item.className = `message ${role === 'HOWIE' ? 'howie' : 'user'}-message`;
  const author = document.createElement('span');
  author.textContent = role;
  const content = document.createElement('p');
  content.textContent = text;
  item.append(author, content);
  if (entry) {
    const button = document.createElement('button');
    button.className = 'text-link';
    button.textContent = `Read source • ${entry.title}`;
    button.addEventListener('click', () => showArticle(entry));
    item.append(button);
  }
  const log = query('#chat-log');
  log.append(item);
  log.scrollTop = log.scrollHeight;
}
function send(question) {
  if (!entries.length) return;
  message('YOU', question);
  const result = answer(question);
  message('HOWIE', result.text, result.entry);
}
query('#chat-form').addEventListener('submit', event => {
  event.preventDefault();
  const input = query('#chat-input');
  if (input.value.trim()) send(input.value.trim());
  input.value = '';
});
for (const button of document.querySelectorAll('[data-question]')) {
  button.addEventListener('click', () => send(button.dataset.question));
}
fetch('assets/wiki-data.json').then(response => {
  if (!response.ok) throw new Error('Wiki unavailable');
  return response.json();
}).then(data => {
  entries = data.entries;
  for (const entry of entries) {
    passages.push({entry, text: plain(entry.summary), heading: 'Overview'});
    for (const [label, value] of entry.facts || []) {
      passages.push({entry, text: plain(`${label}: ${value}`), heading: 'Quick facts'});
    }
    for (const section of entry.sections || []) {
      for (const text of section.paragraphs || []) passages.push({entry, text, heading: section.heading});
    }
  }
  const counts = new Map();
  for (const passage of passages) {
    for (const token of new Set(words(passage.text))) counts.set(token, (counts.get(token) || 0) + 1);
  }
  weights = new Map([...counts].map(([word, count]) => [word, Math.log(1 + passages.length / (1 + count))]));
  query('#demo-status').textContent = `${entries.length} lore articles loaded • November 28, 2026 snapshot`;
}).catch(() => {
  query('#demo-status').textContent = 'The wiki could not load. Reload with a connection to the site.';
  query('#chat-input').disabled = true;
});

fetch('release.json', {cache: 'no-store'}).then(response => {
  if (!response.ok) throw new Error('Release information unavailable');
  return response.json();
}).then(release => {
  if (release.repository) {
    const repo = 'https://github.com/' + release.repository;
    for (const link of document.querySelectorAll('.repository-link')) link.href = repo + '/tree/main/HowieOs/source';
  }
  if (!release.published) return;
  const assets = query('#release-actions');
  assets.replaceChildren();
  const root = `https://github.com/${release.repository}/releases/download/${release.tag}/`;
  for (const {name, file} of release.files) {
    const link = document.createElement('a');
    link.className = 'button button-light';
    link.href = root + file;
    link.textContent = name + ' ↓';
    assets.append(link);
  }
  const size = Number(release.isoBytes);
  const sizeText = Number.isFinite(size) && size > 0 ? `${(size / 1024 ** 3).toFixed(2)} GiB ISO. ` : '';
  query('#release-status').textContent = sizeText + 'Download every ISO part and the assembly kit. The kit joins and verifies your ISO.';
}).catch(() => {});

"""Memory match game + rotating "Did you know?" fact cards, shown while agents work.

It runs entirely in the browser (HTML/CSS/JavaScript), so playing it never
interrupts or restarts the research running in the background.
"""
import json

FACTS = [
    ("🧬", "If you stretched out the DNA from just one of your cells, it would be about 2 metres long."),
    ("🫀", "Your heart beats roughly 100,000 times a day."),
    ("🧠", "Your brain is about 2% of your body weight but uses around 20% of its energy."),
    ("🦴", "Babies are born with about 270 bones. Many fuse together, leaving adults with 206."),
    ("👂", "The smallest bone in your body is the stapes, inside your ear."),
    ("🩸", "A red blood cell lives for about 120 days before it is replaced."),
    ("⚡", "Some nerve signals travel at up to about 120 metres per second."),
    ("🔋", "Mitochondria have their own DNA, and you inherit it only from your mother."),
    ("🧫", "Your body has around 30 trillion human cells, and roughly as many bacteria."),
    ("🍄", "Penicillin was discovered by accident in 1928, when mould killed bacteria in Alexander Fleming's dish."),
    ("💉", "Edward Jenner made the first vaccine in 1796, using cowpox to protect against smallpox."),
    ("🌍", "Smallpox was declared eradicated in 1980, the first human disease wiped out worldwide."),
    ("💊", "Insulin was first used to treat a person with diabetes in 1922."),
    ("✂️", "CRISPR gene editing was adapted from a defence system bacteria use against viruses."),
    ("🏆", "The 2020 Nobel Prize in Chemistry went to Emmanuelle Charpentier and Jennifer Doudna for CRISPR."),
    ("🧩", "AlphaFold has predicted the 3D shapes of over 200 million proteins."),
    ("📜", "The first complete, gap-free human genome sequence was published in 2022."),
    ("🐙", "Octopuses have three hearts and blue blood."),
    ("🐻", "Tardigrades, tiny 'water bears', have survived exposure to outer space."),
    ("🦈", "Sharks have existed for longer than trees."),
    ("🟫", "Wombats produce cube-shaped poop."),
    ("🍌", "Bananas are very slightly radioactive because they contain potassium."),
    ("☀️", "Sunlight takes about 8 minutes and 20 seconds to reach Earth."),
    ("🪐", "A day on Venus is longer than a year on Venus."),
    ("🧊", "Water expands by about 9% when it freezes, which is why ice floats."),
    ("🧍", "Your skin is your body's largest organ."),
    ("🫁", "The cells lining your stomach are replaced every few days."),
    ("📚", "PubMed, which Medical mode searches, lists over 35 million research papers."),
]

PAIRS = ["🧬", "🧠", "🫀", "🔬", "💊", "🦠", "🧪", "🩺"]

TEMPLATE = r"""
<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; margin: 0; }
  body { font-family: 'Outfit', system-ui, sans-serif; color: #EDE9FE; background: transparent; padding: 4px; }
  .wrap { display: grid; grid-template-columns: 1.35fr 1fr; gap: 16px; }
  @media (max-width: 760px) { .wrap { grid-template-columns: 1fr; } }
  .panel { background: rgba(28,19,52,.62); border: 1px solid rgba(167,139,250,.22); border-radius: 20px;
           padding: 18px; box-shadow: 0 10px 40px rgba(10,4,30,.55); animation: fadeUp .6s ease both; }
  .title { font-size: 1.05rem; font-weight: 600; display: flex; align-items: center; gap: 8px; }
  .sub { color: #A5A0C0; font-size: .82rem; margin: 2px 0 12px; }
  .stats { display: flex; gap: 8px; margin-bottom: 12px; }
  .stat { flex: 1; text-align: center; padding: 6px; border-radius: 12px; background: rgba(167,139,250,.08);
          border: 1px solid rgba(167,139,250,.18); font-size: .75rem; color: #A5A0C0; }
  .stat b { display: block; font-size: 1.05rem; color: #EDE9FE; }
  .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; perspective: 900px; position: relative;
          max-width: 330px; margin: 0 auto; }
  .card { aspect-ratio: 1; cursor: pointer; position: relative; transform-style: preserve-3d;
          transition: transform .5s cubic-bezier(.4,.2,.2,1); }
  .card.flip, .card.ok { transform: rotateY(180deg); }
  .face { position: absolute; inset: 0; border-radius: 14px; display: grid; place-items: center;
          backface-visibility: hidden; -webkit-backface-visibility: hidden; }
  .front { background: linear-gradient(135deg, #7C3AED, #C026D3); border: 1px solid rgba(255,255,255,.12);
           font-size: 1.2rem; color: rgba(255,255,255,.75); box-shadow: 0 4px 14px rgba(124,58,237,.35); }
  .card:hover .front { filter: brightness(1.15); }
  .back { background: #1A1230; border: 1px solid rgba(167,139,250,.35); transform: rotateY(180deg); font-size: 1.8rem; }
  .card.ok .back { border-color: #86EFAC; box-shadow: 0 0 18px rgba(134,239,172,.35); animation: pop .45s ease; }
  .card.bad { animation: shake .4s ease; }
  .win { position: absolute; inset: 0; border-radius: 16px; background: rgba(13,9,25,.88); backdrop-filter: blur(4px);
         display: none; z-index: 5; flex-direction: column; align-items: center; justify-content: center; gap: 10px;
         text-align: center; animation: fadeUp .4s ease both; }
  .win.show { display: flex; }
  .win .big { font-size: 2.6rem; animation: float 2s ease-in-out infinite; }
  button { font-family: inherit; cursor: pointer; border: none; border-radius: 12px; padding: 8px 16px; color: #fff;
           background: linear-gradient(135deg, #8B5CF6, #C026D3); font-weight: 600; font-size: .85rem;
           transition: transform .15s, box-shadow .2s; }
  button:hover { transform: translateY(-2px); box-shadow: 0 8px 20px rgba(139,92,246,.45); }
  .ghost { background: rgba(167,139,250,.1); border: 1px solid rgba(167,139,250,.3); }
  .fact { display: flex; flex-direction: column; height: 100%; }
  .fact-body { flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center;
               text-align: center; gap: 14px; padding: 10px 6px; min-height: 190px; }
  .fact-emoji { font-size: 3rem; filter: drop-shadow(0 0 18px rgba(167,139,250,.5)); animation: float 3.5s ease-in-out infinite; }
  .fact-text { font-size: 1.02rem; line-height: 1.5; color: #E4DEF7; }
  .anim { animation: factIn .6s ease both; }
  .bar { height: 4px; border-radius: 4px; background: rgba(167,139,250,.15); overflow: hidden; margin: 8px 0 12px; }
  .bar i { display: block; height: 100%; width: 0; background: linear-gradient(90deg, #A78BFA, #F0ABFC); }
  .bar i.run { animation: fill 8s linear forwards; }
  .row { display: flex; justify-content: space-between; align-items: center; }
  .count { color: #A5A0C0; font-size: .8rem; }
  .note { text-align: center; color: #A5A0C0; font-size: .8rem; margin-top: 12px; }
  @keyframes fadeUp { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
  @keyframes cardIn { from { opacity: 0; scale: .85; } to { opacity: 1; scale: 1; } }
  @keyframes factIn { from { opacity: 0; transform: translateY(14px) scale(.97); } to { opacity: 1; transform: none; } }
  @keyframes float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-8px); } }
  @keyframes pop { 0% { transform: rotateY(180deg) scale(1); } 50% { transform: rotateY(180deg) scale(1.12); } 100% { transform: rotateY(180deg) scale(1); } }
  @keyframes shake { 0%,100% { translate: 0; } 25% { translate: -5px; } 75% { translate: 5px; } }
  @keyframes fill { to { width: 100%; } }
</style></head><body>
<div class="wrap">
  <div class="panel">
    <div class="title">🎴 Memory Match</div>
    <div class="sub">Find all 8 pairs while your agents work. Your research keeps going in the background.</div>
    <div class="stats">
      <div class="stat"><b id="moves">0</b>moves</div>
      <div class="stat"><b id="pairs">0/8</b>pairs</div>
      <div class="stat"><b id="time">0s</b>time</div>
      <div class="stat"><b id="best">–</b>best</div>
    </div>
    <div class="grid" id="grid">
      <div class="win" id="win">
        <div class="big">🎉</div>
        <div style="font-size:1.15rem;font-weight:600">All pairs found!</div>
        <div class="count" id="winText"></div>
        <button onclick="newGame()">Play again</button>
      </div>
    </div>
  </div>
  <div class="panel fact">
    <div class="row"><div class="title">💡 Did you know?</div><div class="count" id="fcount"></div></div>
    <div class="bar"><i id="bar"></i></div>
    <div class="fact-body" id="fbody"></div>
    <div class="row"><button class="ghost" onclick="showFact(-1)">← Back</button><button onclick="showFact(1)">Next fact →</button></div>
  </div>
</div>
<div class="note">☕ Your report will appear above as soon as it's ready.</div>
<script>
const EMOJIS = __PAIRS__;
const FACTS = __FACTS__;
let first = null, lock = false, moves = 0, found = 0, seconds = 0, timer = null;

function store(key, val) { try { if (val === undefined) return localStorage.getItem(key); localStorage.setItem(key, val); } catch (e) { return null; } }
function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

function newGame() {
  const grid = document.getElementById('grid');
  grid.querySelectorAll('.card').forEach(c => c.remove());
  document.getElementById('win').classList.remove('show');
  first = null; lock = false; moves = 0; found = 0; seconds = 0;
  clearInterval(timer); timer = null; update();
  shuffle([...EMOJIS, ...EMOJIS]).forEach((e, i) => {
    const c = document.createElement('div');
    c.className = 'card'; c.dataset.e = e;
    c.style.animation = `cardIn .4s ${i * 0.03}s ease both`;
    c.innerHTML = `<div class="face front">✦</div><div class="face back">${e}</div>`;
    c.addEventListener('animationend', () => { c.style.animation = ''; }, { once: true });
    c.onclick = () => flip(c);
    grid.appendChild(c);
  });
  const best = store('mm_best'); document.getElementById('best').textContent = best ? best : '–';
}

function update() {
  document.getElementById('moves').textContent = moves;
  document.getElementById('pairs').textContent = found + '/8';
  document.getElementById('time').textContent = seconds + 's';
}

function flip(c) {
  if (lock || c === first || c.classList.contains('ok') || c.classList.contains('flip')) return;
  if (!timer) timer = setInterval(() => { seconds++; update(); }, 1000);
  c.classList.add('flip');
  if (!first) { first = c; return; }
  moves++;
  const a = first; first = null;
  if (a.dataset.e === c.dataset.e) {
    a.classList.add('ok'); c.classList.add('ok'); found++; update();
    if (found === 8) win();
  } else {
    lock = true; update();
    setTimeout(() => { a.classList.add('bad'); c.classList.add('bad'); }, 350);
    setTimeout(() => { a.classList.remove('flip', 'bad'); c.classList.remove('flip', 'bad'); lock = false; }, 900);
  }
}

function win() {
  clearInterval(timer);
  const best = parseInt(store('mm_best') || '0');
  let msg = `${moves} moves in ${seconds}s`;
  if (!best || moves < best) { store('mm_best', moves); msg += ' · New best! 🏆'; document.getElementById('best').textContent = moves; }
  document.getElementById('winText').textContent = msg;
  setTimeout(() => document.getElementById('win').classList.add('show'), 500);
}

let fi = Math.floor(Math.random() * FACTS.length), factTimer = null;
function showFact(step) {
  fi = (fi + step + FACTS.length) % FACTS.length;
  const [emoji, text] = FACTS[fi];
  const body = document.getElementById('fbody');
  body.innerHTML = `<div class="fact-emoji anim">${emoji}</div><div class="fact-text anim">${text}</div>`;
  document.getElementById('fcount').textContent = `${fi + 1} / ${FACTS.length}`;
  const bar = document.getElementById('bar');
  bar.classList.remove('run'); void bar.offsetWidth; bar.classList.add('run');
  clearTimeout(factTimer); factTimer = setTimeout(() => showFact(1), 8000);
}

newGame(); showFact(0);
</script></body></html>
"""


def waiting_room_html() -> str:
    return (TEMPLATE
            .replace("__PAIRS__", json.dumps(PAIRS, ensure_ascii=False))
            .replace("__FACTS__", json.dumps([list(f) for f in FACTS], ensure_ascii=False)))

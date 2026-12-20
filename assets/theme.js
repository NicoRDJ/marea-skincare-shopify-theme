const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const root = window.Shopify?.routes?.root || '/';
const money = (cents) => new Intl.NumberFormat('en-US', { style: 'currency', currency: window.Shopify?.currency?.active || 'USD' }).format(cents / 100);

let timer;
function say(text) {
  const toast = $('#toast');
  toast.textContent = text;
  toast.classList.add('show');
  clearTimeout(timer);
  timer = setTimeout(() => toast.classList.remove('show'), 2600);
}

/* Morning / night: swaps the render and recolours the whole page. */
$$('[data-time]').forEach((button) =>
  button.addEventListener('click', () => {
    document.body.classList.toggle('night', button.dataset.time === 'pm');
    $$('[data-time]').forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
    $$('[data-ritual]').forEach((list) => (list.hidden = list.dataset.ritual !== button.dataset.time));
  })
);

/* Gentle parallax on the hero render. */
const scene = $('.scene');
if (scene && matchMedia('(pointer:fine) and (prefers-reduced-motion:no-preference)').matches) {
  addEventListener('pointermove', (e) => {
    scene.style.translate = `${(e.clientX / innerWidth - 0.5) * -18}px ${(e.clientY / innerHeight - 0.5) * -12}px`;
  });
}

/* ---------- bag drawer (Shopify Ajax cart API) ---------- */
const bag = $('.bag');
async function request(path, body) {
  const response = await fetch(root + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) } : {});
  if (!response.ok) throw new Error((await response.json()).description);
  return response.json();
}

function draw(cart) {
  $('#bag-count').textContent = cart.item_count;
  $('#bag-total').textContent = money(cart.total_price);
  const goal = Number(document.body.dataset.freeShipping);
  $('#ship-text').textContent = cart.total_price >= goal ? 'Shipping is on us.' : `${money(goal - cart.total_price)} away from free shipping`;
  $('#ship-bar').style.width = `${Math.min(100, (cart.total_price / goal) * 100)}%`;
  const list = $('#bag-items');
  list.textContent = '';
  if (!cart.items.length) list.innerHTML = '<li class="none">Your bag is empty.</li>';
  cart.items.forEach((item, index) => {
    const row = document.createElement('li');
    row.innerHTML = '<img alt=""><div><strong></strong><span></span></div><div class="stepper"><button type="button" aria-label="One less">−</button><output></output><button type="button" aria-label="One more">+</button></div>';
    const card = $(`.card[data-id="${item.variant_id}"] img`);
    row.querySelector('img').src = item.image || card?.src || '';
    row.querySelector('strong').textContent = item.product_title;
    row.querySelector('span').textContent = money(item.final_line_price);
    row.querySelector('output').textContent = item.quantity;
    row.querySelectorAll('button').forEach((button, i) =>
      button.addEventListener('click', async () => draw(await request('cart/change.js', { line: index + 1, quantity: item.quantity + (i ? 1 : -1) })))
    );
    list.append(row);
  });
}

async function add(items) {
  try {
    await request('cart/add.js', { items });
    draw(await request('cart.js'));
    if (!bag.open) bag.showModal();
  } catch (error) {
    say(error.message || 'Could not add it. Try again.');
  }
}

$$('form[data-add]').forEach((form) =>
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const data = new FormData(form);
    add([{ id: Number(data.get('id')), quantity: Number(data.get('quantity') || 1) }]);
  })
);
$$('[data-step]').forEach((button) =>
  button.addEventListener('click', () => {
    const input = button.parentElement.querySelector('input');
    input.value = Math.max(1, Math.min(10, Number(input.value) + Number(button.dataset.step)));
  })
);
$('[data-open-bag]')?.addEventListener('click', async (event) => {
  event.preventDefault();
  draw(await request('cart.js'));
  bag.showModal();
});
bag.addEventListener('click', (e) => { if (e.target === bag || e.target.closest('[data-close]')) bag.close(); });
request('cart.js').then(draw).catch(() => {});

/* ---------- routine finder ---------- */
$('#quiz')?.addEventListener('change', (event) => {
  const answers = Object.fromEntries(new FormData(event.currentTarget));
  if (!answers.skin || !answers.goal || !answers.steps) return;
  const why = {
    mist: answers.skin === 'tight' ? 'Water first, for skin that feels tight.' : 'A light first layer that calms.',
    serum: answers.goal === 'glow' ? 'The step that brings the glow.' : 'Niacinamide to keep things even.',
    cream: answers.skin === 'shiny' ? 'A thin layer at night only.' : 'Seals everything in overnight.',
  };
  // With two steps, keep the serum and add whichever the skin needs most.
  const kinds = answers.steps === '3' ? ['mist', 'serum', 'cream'] : answers.skin === 'tight' ? ['serum', 'cream'] : ['mist', 'serum'];
  const cards = kinds.map((kind) => $(`.card[data-kind="${kind}"]`)).filter(Boolean);
  const list = $('#picks');
  list.textContent = '';
  cards.forEach((card, i) => {
    const row = document.createElement('li');
    row.style.animationDelay = `${i * 0.12}s`;
    row.innerHTML = '<img alt=""><div><strong></strong><span></span></div>';
    row.querySelector('img').src = card.querySelector('img').src;
    row.querySelector('strong').textContent = card.dataset.title;
    row.querySelector('span').textContent = why[card.dataset.kind];
    list.append(row);
  });
  $('.result .empty').hidden = true;
  const button = $('#add-routine');
  button.hidden = false;
  button.textContent = `Add the routine · ${money(cards.reduce((t, c) => t + Number(c.dataset.price), 0))}`;
  button.onclick = () => add(cards.map((c) => ({ id: Number(c.dataset.id), quantity: 1 })));
});

const observer = new IntersectionObserver((entries) => entries.forEach((e) => {
  if (e.isIntersecting) { e.target.classList.add('in'); observer.unobserve(e.target); }
}), { threshold: 0.08 });
$$('.reveal').forEach((el) => observer.observe(el));

const toast = document.getElementById('toast');
let timer;
function say(text) {
  toast.textContent = text;
  toast.classList.add('show');
  clearTimeout(timer);
  timer = setTimeout(() => toast.classList.remove('show'), 2600);
}

// Morning / night ritual: recolours the whole page.
document.querySelectorAll('[data-time]').forEach((button) =>
  button.addEventListener('click', () => {
    const night = button.dataset.time === 'pm';
    document.body.classList.toggle('night', night);
    document.querySelectorAll('[data-time]').forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
    document.querySelectorAll('[data-ritual]').forEach((list) => (list.hidden = list.dataset.ritual !== button.dataset.time));
  })
);

// Add to bag without leaving the page (Shopify Ajax cart API).
document.querySelectorAll('form[data-add]').forEach((form) =>
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const response = await fetch(`${window.Shopify?.routes?.root || '/'}cart/add.js`, { method: 'POST', body: new FormData(form) });
      if (!response.ok) throw new Error((await response.json()).description);
      const count = document.getElementById('bag-count');
      count.textContent = Number(count.textContent) + 1;
      say('Added to your bag');
    } catch (error) {
      say(error.message || 'Could not add it. Try again.');
    }
  })
);

const observer = new IntersectionObserver((entries) => entries.forEach((e) => {
  if (e.isIntersecting) { e.target.classList.add('in'); observer.unobserve(e.target); }
}), { threshold: 0.1 });
document.querySelectorAll('.reveal').forEach((el) => observer.observe(el));

document.addEventListener('DOMContentLoaded', () => {
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.querySelector('#main-nav');
  const year = document.querySelector('#year');

  if (year) year.textContent = String(new Date().getFullYear());

  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const expanded = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', String(!expanded));
      nav.classList.toggle('is-open', !expanded);
    });
    nav.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => {
      toggle.setAttribute('aria-expanded', 'false');
      nav.classList.remove('is-open');
    }));
  }

  const form = document.querySelector('#lead-form');
  if (!form) return;

  const status = document.querySelector('#lead-form-status');
  const submitButton = form.querySelector('button[type="submit"]');
  let apiBaseUrl = (document.querySelector('meta[name="portfolio-api-url"]')?.content || '').trim();
  while (apiBaseUrl.endsWith('/')) apiBaseUrl = apiBaseUrl.slice(0, -1);

  const showStatus = (message, state) => {
    status.textContent = message;
    status.dataset.state = state;
  };

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;

    if (!apiBaseUrl) {
      showStatus('O envio online está em preparação. Para falar comigo agora, use o link de e-mail direto abaixo.', 'notice');
      return;
    }

    const values = new FormData(form);
    const payload = {
      name: String(values.get('name') || '').trim(),
      email: String(values.get('email') || '').trim(),
      company: String(values.get('company') || '').trim() || null,
      role: String(values.get('role') || '').trim() || null,
      interest: String(values.get('interest') || ''),
      message: String(values.get('message') || '').trim(),
      privacy_consent: values.get('privacy_consent') === 'on',
      website: String(values.get('website') || '').trim()
    };

    submitButton.disabled = true;
    submitButton.textContent = 'Enviando...';
    showStatus('Enviando sua mensagem com segurança...', 'notice');

    try {
      const response = await fetch(apiBaseUrl + '/api/v1/leads', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        cache: 'no-store',
        credentials: 'omit'
      });
      if (response.status === 429) throw new Error('Você atingiu o limite temporário de envios. Tente novamente mais tarde.');
      if (response.status === 422) throw new Error('Confira os campos e confirme a autorização de uso dos dados.');
      if (!response.ok) throw new Error('Não foi possível enviar agora. Tente novamente ou use o e-mail direto.');

      form.reset();
      showStatus('Mensagem recebida. Obrigado pelo contato! Vou retornar pelo e-mail informado.', 'success');
    } catch (error) {
      showStatus(error.message || 'Falha de conexão. Tente novamente ou use o e-mail direto.', 'error');
    } finally {
      submitButton.disabled = false;
      submitButton.innerHTML = 'Enviar mensagem <span>↗</span>';
    }
  });
});

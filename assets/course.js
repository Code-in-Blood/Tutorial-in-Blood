// Quizzes, predictions and copy buttons. Everything happens in this page:
// answers are not stored, and nothing is sent anywhere.
(() => {
  'use strict';
  const say = (box, state, nodes) => {
    box.className = 'fb ' + state;
    box.replaceChildren(...nodes);
  };
  const para = text => Object.assign(document.createElement('p'), {textContent: text});

  for (const form of document.querySelectorAll('form.quiz')) {
    const box = form.querySelector('.fb');
    form.addEventListener('change', () => { box.className = 'fb'; box.replaceChildren(); });
    form.addEventListener('submit', event => {
      event.preventDefault();
      const picked = form.querySelector('input:checked');
      if (!picked) return say(box, '', [para('Choose an answer first.')]);
      const why = picked.closest('.opt').querySelector('.why').cloneNode(true);
      why.hidden = false;
      say(box, picked.hasAttribute('data-right') ? 'yes' : 'no', [why]);
    });
  }

  const tidy = text => text.replace(/\r/g, '').split('\n').map(l => l.trimEnd()).join('\n').trim();
  for (const form of document.querySelectorAll('form.predict')) {
    const box = form.querySelector('.fb');
    const details = form.querySelector('details');
    const answer = tidy(details.querySelector('pre').textContent);
    form.addEventListener('submit', event => {
      event.preventDefault();
      const guess = tidy(form.querySelector('textarea').value);
      if (!guess) return say(box, '', [para('Write down a prediction first, even an unsure one.')]);
      if (guess === answer) return say(box, 'yes', [para('That is exactly what it prints.')]);
      const known = [...form.querySelectorAll('.known li')].find(li => tidy(li.dataset.is.replaceAll('\\n', '\n')) === guess);
      const reply = document.createElement('p');
      if (known) reply.append(...known.cloneNode(true).childNodes);
      else reply.textContent = 'It prints something else. Go through the program line by line and write down what each name holds, then try again or show the real output below.';
      say(box, 'no', [reply]);
    });
  }

  // Code and tables that are too wide for the screen can be scrolled from the
  // keyboard. The ones that fit are not stops on the way through the page.
  const wide = new ResizeObserver(entries => {
    for (const {target} of entries) {
      if (target.scrollWidth > target.clientWidth + 1) {
        target.tabIndex = 0;
        target.setAttribute('role', 'group');
        target.setAttribute('aria-label', target.dataset.name + ', scrolls sideways');
      } else if (target !== document.activeElement) {
        for (const name of ['tabindex', 'role', 'aria-label']) target.removeAttribute(name);
      }
    }
  });
  document.querySelectorAll('[data-name]').forEach(e => wide.observe(e));

  if (navigator.clipboard) {
    const news = Object.assign(document.createElement('div'), {className: 'vh'});
    news.setAttribute('role', 'status');
    document.body.append(news);
    for (const figure of document.querySelectorAll('figure.listing, figure.term[data-copy]')) {
      const button = Object.assign(document.createElement('button'), {type: 'button', className: 'copy', textContent: 'Copy'});
      const lines = figure.querySelectorAll('.ln');
      const text = lines.length ? [...lines].map(l => l.textContent).join('\n') + '\n' : figure.querySelector('pre').textContent;
      const what = figure.matches('.term') ? text.trim().split('\n')[0] : figure.getAttribute('aria-label').replace('Program ', '');
      button.setAttribute('aria-label', 'Copy ' + what);
      button.addEventListener('click', async () => {
        try { await navigator.clipboard.writeText(text); button.textContent = 'Copied'; news.textContent = 'Copied ' + what; }
        catch { button.textContent = 'Copy failed'; news.textContent = 'Copying failed. Select the text and copy it instead.'; }
        setTimeout(() => { button.textContent = 'Copy'; news.textContent = ''; }, 2500);
      });
      figure.append(button);
    }
  }

  // Chapter 0: which steps each command goes through, and the operating system switch.
  const press = (group, chosen) => group.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b === chosen));
  const steps = document.getElementById('steps');
  if (steps) {
    const group = document.getElementById('commands');
    const show = button => {
      press(group, button);
      const reach = Number(button.dataset.reach);
      steps.querySelectorAll('li').forEach((li, i) => {
        li.classList.toggle('on', i < reach);
        if (i === 3) li.querySelector('span').textContent = button.dataset.end;
      });
      document.getElementById('steps-out').textContent = '$ ' + button.textContent + '\n' + button.dataset.out;
    };
    group.addEventListener('click', e => { const b = e.target.closest('button'); if (b) show(b); });
  }
  const os = document.getElementById('os');
  if (os) {
    const show = name => {
      press(os, os.querySelector(`[data-os=${name}]`));
      document.querySelectorAll('.windows-only').forEach(e => { e.hidden = name !== 'windows'; });
    };
    os.hidden = false;
    os.addEventListener('click', e => { const b = e.target.closest('button'); if (b) show(b.dataset.os); });
    show(/Win/.test(navigator.userAgent) ? 'windows' : 'linux');
  }
})();

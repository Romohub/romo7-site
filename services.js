/* Project briefs stay on the visitor's device. Nothing is sent from this site:
   the brief is prepared locally, then copied to the clipboard when the visitor
   chooses to continue on X or Telegram (or copies it / opens GitHub manually).
   Telegram also gets the brief as a prefilled draft (t.me/<user>?text=…); the
   visitor still has to press send there. */

/* Prompt Pack launch price: from 2026-12-16 00:00 Europe/Berlin (CET, UTC+1) the
   launch-price elements ([data-price="launch"]) are hidden and the regular-price
   elements ([data-price="regular"], hidden in the HTML) are shown. Without JS the
   launch price stays visible; JSON-LD carries priceValidUntil/validFrom. */
(() => {
  'use strict';
  const REGULAR_FROM = Date.parse('2026-12-16T00:00:00+01:00');
  if (Date.now() < REGULAR_FROM) return;
  document.querySelectorAll('[data-price="launch"]').forEach(el => { el.hidden = true; });
  document.querySelectorAll('[data-price="regular"]').forEach(el => { el.hidden = false; });
})();

(() => {
  'use strict';
  const form = document.getElementById('serviceBriefForm');
  if (!form) return;
  const output = document.getElementById('preparedBrief');
  const status = document.getElementById('briefStatus');
  const fa = document.documentElement.lang === 'fa';
  const say = (en, persian) => fa ? persian : en;
  // Unicode isolates keep LTR fragments (links, Latin text, ISO dates) intact inside RTL text.
  const FSI = '⁨', PDI = '⁩';
  const iso = s => FSI + s + PDI;

  const allowedServices = new Set(['research','localization','video','ai_qa','ai_ads','clipping','other']);
  const requestedService = new URLSearchParams(window.location.search).get('service');
  if (allowedServices.has(requestedService)) form.elements.service.value = requestedService;
  document.querySelectorAll('.service-request-link').forEach(link => {
    link.addEventListener('click', () => {
      if (allowedServices.has(link.dataset.service)) form.elements.service.value = link.dataset.service;
    });
  });

  // Persian (۰-۹) and Arabic-Indic (٠-٩) digits → ASCII; drop thousands separators.
  const toAsciiDigits = s => s
    .replace(/[۰-۹]/g, d => String(d.charCodeAt(0) - 0x06F0))
    .replace(/[٠-٩]/g, d => String(d.charCodeAt(0) - 0x0660));
  const parseAmount = raw => {
    const s = toAsciiDigits(raw.trim()).replace(/[٬,\s_']/g, '').replace(/٫/g, '.');
    return /^\d+(\.\d+)?$/.test(s) ? Number(s) : NaN;
  };

  const messages = {
    question: say('Describe the question or the outcome you want.', 'سؤال یا خروجی مورد نظر را بنویسید.'),
    input: say('Use a public link that starts with http:// or https://', 'یک لینک عمومی وارد کنید که با http:// یا https:// شروع شود.'),
    budget: say('Enter a number, e.g. 120 (Persian digits are fine).', 'فقط عدد وارد کنید؛ مثلاً ۱۲۰ (رقم فارسی هم قبول است).'),
  };
  const setError = (name, msg) => {
    const el = form.elements[name];
    const err = document.getElementById('err-' + name);
    if (msg) { el.setAttribute('aria-invalid', 'true'); err.textContent = msg; err.hidden = false; }
    else { el.removeAttribute('aria-invalid'); err.textContent = ''; err.hidden = true; }
    return !msg;
  };
  ['question', 'input', 'budget'].forEach(name => {
    form.elements[name].addEventListener('input', () => {
      if (form.elements[name].getAttribute('aria-invalid')) setError(name, '');
    });
  });

  const currencyLabel = code => ({
    USD: say('USD', 'دلار'), TOMAN: say('Toman', 'تومان'), USDT: 'USDT', USDC: 'USDC'
  })[code] || code;
  const formatAmount = n => fa
    ? new Intl.NumberFormat('fa-IR', {maximumFractionDigits: 2}).format(n)
    : new Intl.NumberFormat('en-US', {maximumFractionDigits: 2}).format(n);
  const formatDate = value => {
    const [y, m, d] = value.split('-').map(Number);
    const date = new Date(Date.UTC(y, m - 1, d, 12));
    if (fa) {
      const jalali = new Intl.DateTimeFormat('fa-IR-u-ca-persian', {dateStyle: 'long', timeZone: 'UTC'}).format(date);
      return jalali + ' (' + iso(value) + ')';
    }
    return new Intl.DateTimeFormat('en-GB', {dateStyle: 'long', timeZone: 'UTC'}).format(date);
  };

  // Telegram prefilled draft: https://t.me/<username>?text=<url-encoded text> (core.telegram.org/api/links).
  // Truncated by code points (never splits a surrogate pair) to keep the URL a sane length;
  // the full brief is still copied to the clipboard on click as a fallback.
  const TELEGRAM_BASE = 'https://t.me/Romo7_base';
  const TELEGRAM_MAX = 3000;
  const telegramLink = document.getElementById('telegramContactLink');
  const setTelegramDraft = text => {
    if (!telegramLink) return;
    const chars = Array.from(text);
    const draft = chars.length > TELEGRAM_MAX ? chars.slice(0, TELEGRAM_MAX - 1).join('') + '…' : text;
    telegramLink.href = TELEGRAM_BASE + '?text=' + encodeURIComponent(draft);
  };

  form.addEventListener('submit', event => {
    event.preventDefault();
    const field = name => form.elements[name].value.trim();
    const okQuestion = setError('question', field('question') ? '' : messages.question);
    const okInput = setError('input', !field('input') || /^https?:\/\/\S+$/i.test(field('input')) ? '' : messages.input);
    const amount = field('budget') ? parseAmount(field('budget')) : null;
    const okBudget = setError('budget', amount === null || !Number.isNaN(amount) ? '' : messages.budget);
    if (!(okQuestion && okInput && okBudget)) {
      const firstBad = form.querySelector('[aria-invalid="true"]');
      if (firstBad) firstBad.focus();
      return;
    }
    const selected = form.elements.service.selectedOptions[0].textContent;
    const lines = [say('Romo7 project brief', 'شرح کار برای Romo7'),
      say('Service: ', 'خدمت: ') + (fa ? iso(selected) : selected),
      say('Desired outcome: ', 'خروجی‌ای که می‌خواهم: ') + (fa ? iso(field('question')) : field('question'))];
    if (field('input')) lines.push(say('Public input: ', 'لینک ورودی: ') + iso(field('input')));
    if (amount !== null) lines.push(say('Proposed budget: ', 'بودجه پیشنهادی: ') + formatAmount(amount) + ' ' + currencyLabel(field('currency')));
    if (field('deadline')) lines.push(say('Desired deadline: ', 'زمان تحویل دلخواه: ') + formatDate(field('deadline')));
    lines.push(say('Please confirm scope, availability and payment terms before starting.', 'لطفاً قبل از شروع، محدوده کار، امکان انجام و شرایط پرداخت را تأیید کنید.'));
    output.value = lines.join('\n\n');
    setTelegramDraft(output.value);
    document.getElementById('briefResult').hidden = false;
    status.textContent = say('Prepared locally; nothing sent. Telegram opens with the brief filled in; for X it is copied for you to paste. Do not include confidential details in the public GitHub form.',
      'متن روی دستگاه شما آماده شد و چیزی ارسال نشده است. در تلگرام متن آماده می‌شود؛ برای ایکس متن کپی می‌شود تا بچسبانید. در فرم عمومی GitHub اطلاعات محرمانه ننویسید.');
    output.focus();
  });

  const copyText = () => {
    if (!navigator.clipboard || !navigator.clipboard.writeText) return Promise.reject(new Error('no clipboard'));
    return navigator.clipboard.writeText(output.value);
  };
  const channelName = {x: say('X', 'ایکس'), telegram: say('Telegram', 'تلگرام'), github: 'GitHub'};
  const copyAndTell = channel => {
    if (!output.value) return;
    copyText().then(() => {
      status.textContent = channel === 'telegram'
        ? say('Telegram opens with your brief filled in; if not, just paste — it is copied. Nothing was sent automatically.',
          'متن در تلگرام آماده می‌شود؛ اگر نشد، فقط بچسبانید — کپی هم شده است. چیزی به‌طور خودکار ارسال نشده است.')
        : say(`Brief copied — paste it into the ${channelName[channel]} chat that just opened. Nothing was sent automatically.`,
          `متن کپی شد؛ آن را در ${channelName[channel]} که باز شد بچسبانید. چیزی به‌طور خودکار ارسال نشده است.`);
    }).catch(() => {
      output.focus(); output.select();
      status.textContent = say('Your browser blocked auto-copy: the brief is selected — copy it, then paste it in the chat.',
        'مرورگر اجازه کپی خودکار نداد؛ متن انتخاب شده است — آن را کپی کنید و در گفت‌وگو بچسبانید.');
    });
  };
  document.querySelectorAll('#briefResult [data-copy-channel]').forEach(link => {
    // The click still opens X/Telegram in a new tab; we only copy the already-prepared local text.
    link.addEventListener('click', () => copyAndTell(link.dataset.copyChannel));
  });
  const gh = document.getElementById('githubRequestLink');
  if (gh) gh.addEventListener('click', () => copyAndTell('github'));
  document.getElementById('copyBrief').addEventListener('click', () => {
    copyText().then(() => {
      status.textContent = say('Copied. Paste it into a private chat on X or Telegram, or only non-confidential parts into the public GitHub form.',
        'کپی شد. آن را در گفت‌وگوی خصوصی ایکس یا تلگرام بچسبانید، یا فقط بخش غیرمحرمانه را در فرم عمومی GitHub.');
    }).catch(() => {
      output.focus(); output.select();
      status.textContent = say('Select and copy the prepared text manually.', 'لطفاً متن آماده را انتخاب و کپی کنید.');
    });
  });
})();

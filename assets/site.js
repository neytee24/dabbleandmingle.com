/* Dabble & Mingle. Small enhancements only. The site works without JavaScript. */
(function () {
  'use strict';

  // Mobile menu
  var burger = document.getElementById('burger');
  var panel = document.getElementById('mobile-panel');
  if (burger && panel) {
    burger.addEventListener('click', function () {
      var open = panel.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Ideas and Inspiration category filter
  var fb = document.querySelectorAll('.filter');
  fb.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var f = btn.getAttribute('data-filter');
      fb.forEach(function (x) { var on = x === btn; x.classList.toggle('is-active', on); x.setAttribute('aria-pressed', on ? 'true' : 'false'); });
      document.querySelectorAll('#art-grid .art-card').forEach(function (c) {
        c.hidden = !(f === 'all' || c.getAttribute('data-cat') === f);
      });
    });
  });

  // Enquiry forms. Sent by email to the address in data-endpoint using FormSubmit (formsubmit.co).
  // Without JavaScript the same form posts normally and lands on thank-you.html.
  var forms = document.querySelectorAll('form[data-enquiry]');
  forms.forEach(function (form) {
    var status = form.querySelector('.form-status');
    var button = form.querySelector('button[type="submit"]');

    function show(kind, msg) {
      if (!status) return;
      status.className = 'form-status ' + kind;
      status.textContent = msg;
      status.setAttribute('tabindex', '-1');
      status.focus();
    }

    form.addEventListener('submit', function (e) {
      if (!window.fetch || !window.FormData) return; // fall back to normal post
      e.preventDefault();
      if (form.querySelector('[name="_honey"]') && form.querySelector('[name="_honey"]').value) return;

      var original = button ? button.textContent : '';
      if (button) { button.disabled = true; button.textContent = 'Sending...'; }
      if (status) { status.className = 'form-status'; status.textContent = ''; }

      var data = {};
      new FormData(form).forEach(function (value, key) { data[key] = value; });

      fetch(form.getAttribute('data-endpoint'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(data)
      }).then(function (res) {
        return res.json().catch(function () { return {}; }).then(function (body) {
          if (res.ok && String(body.success) !== 'false') {
            form.reset();
            show('ok', 'Thank you. Your message is on its way and we will be in touch soon.');
          } else {
            throw new Error('send failed');
          }
        });
      }).catch(function () {
        var mail = form.getAttribute('data-fallback') || '';
        show('err', 'Sorry, that did not send. Please try again, or email us directly at ' + mail + '.');
      }).then(function () {
        if (button) { button.disabled = false; button.textContent = original; }
      });
    });
  });
})();

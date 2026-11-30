// Order form helpers: prefill from ?product=&option=, show/hide concierge-only fields,
// WhatsApp fallback (no backend), thank-you message after Netlify form submit.
(function () {
  var form = document.getElementById('order-form');
  if (!form) return;
  var q = new URLSearchParams(location.search);
  if (q.get('sent')) { var s = document.getElementById('sent'); if (s) s.hidden = false; }
  if (q.get('product')) form.elements.product.value = q.get('product');
  if (q.get('option')) {
    var r = form.querySelector('input[name=option][value="' + q.get('option') + '"]');
    if (r) r.checked = true;
  }
  var extra = form.querySelector('[data-concierge-only]');
  function sync() {
    var steal = (form.querySelector('input[name=option]:checked') || {}).value === 'steal';
    extra.hidden = steal;
    extra.querySelectorAll('input,select,textarea').forEach(function (el) { el.disabled = steal; });
  }
  form.addEventListener('change', sync); sync();

  document.getElementById('wa-btn').addEventListener('click', function () {
    var f = form.elements, el = form.dataset.lang === 'el';
    var opt = (form.querySelector('input[name=option]:checked') || {}).value || '';
    var prod = f.product.options[f.product.selectedIndex];
    var lines = [
      el ? 'Αίτημα παραγγελίας Steall' : 'Steall order request',
      (el ? 'Όνομα: ' : 'Name: ') + f.name.value,
      (el ? 'Προϊόν: ' : 'Product: ') + (prod ? prod.text : ''),
      (el ? 'Επιλογή: ' : 'Option: ') + opt,
      (el ? 'Λεπτομέρειες: ' : 'Details: ') + f.details.value
    ];
    if (opt !== 'steal') lines.push((el ? 'Παράδοση: ' : 'Delivery: ') + f.delivery.value + ' ' + f.delivery_note.value);
    window.open('https://wa.me/' + form.dataset.wa + '?text=' + encodeURIComponent(lines.join('\n')), '_blank', 'noopener');
  });
})();

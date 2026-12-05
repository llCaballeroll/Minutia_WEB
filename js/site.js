// Minutia: enlaces de tienda y marcos de capturas.
// Cuando la app esté publicada, pega aquí las URL y listo:
//   ios: 'https://apps.apple.com/app/idXXXXXXXXXX'
//   mac: 'https://apps.apple.com/app/idXXXXXXXXXX'   (misma app universal: suele ser el mismo enlace)
const STORE_URL = {
  ios: '',
  mac: ''
};

(function () {
  var es = (document.documentElement.lang || '').indexOf('es') === 0;
  var LIVE = es ? 'Descárgala en' : 'Download on the';

  document.querySelectorAll('[data-store]').forEach(function (a) {
    var url = STORE_URL[a.dataset.store];
    var kicker = a.querySelector('.store-kicker');
    if (url) {
      a.href = url;
      a.removeAttribute('aria-disabled');
      if (kicker) kicker.textContent = LIVE;
    } else {
      a.setAttribute('aria-disabled', 'true');
      a.addEventListener('click', function (e) { e.preventDefault(); });
    }
  });

  // Capturas que todavía no existen: se oculta la imagen rota y queda el marco.
  function check(img) {
    if (img.complete && img.naturalWidth === 0) img.classList.add('missing');
  }
  document.querySelectorAll('.device img').forEach(function (img) {
    img.addEventListener('error', function () { img.classList.add('missing'); });
    img.addEventListener('load', function () { img.classList.remove('missing'); });
    check(img);
  });
})();

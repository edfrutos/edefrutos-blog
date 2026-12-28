(function () {
    'use strict';

    // La casilla de la imagen repetida se recuerda por destino: al elegir uno, muestra lo suyo.
    var box = document.querySelector('input[name="omit_repeated_image"]');
    if (!box) { return; }

    document.querySelectorAll('input[name="destination_id"]').forEach(function (radio) {
        radio.addEventListener('change', function () {
            box.checked = radio.dataset.omitRepeatedImage === '1';
        });
    });
})();

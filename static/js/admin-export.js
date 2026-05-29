(function () {
    'use strict';

    var SUBMIT_LABEL = 'Descargar XML para WordPress';
    var LOADING_LABEL = 'Generando…';
    var TIMEOUT_MS = 30000;

    function setSelectedOption() {
        document.querySelectorAll('.export-option').forEach(function (option) {
            option.classList.remove('export-option--selected');
        });
        var checked = document.querySelector('input[name="filter"]:checked');
        if (checked) {
            var label = checked.closest('.export-option');
            if (label) {
                label.classList.add('export-option--selected');
            }
        }
    }

    function updatePreview() {
        var preview = document.getElementById('filename-preview');
        if (!preview) return;
        var now = new Date();
        var ts = now.toISOString().slice(0, 10).replace(/-/g, '') + '-' +
            now.toTimeString().slice(0, 5).replace(':', '');
        preview.textContent = 'wordpress-export-' + ts + '.xml';
    }

    function initExportForm() {
        var form = document.getElementById('exportForm');
        var submit = document.getElementById('exportSubmit');
        if (!form || !submit) return;

        var exportBlocked = submit.getAttribute('data-export-blocked') === 'true';

        document.querySelectorAll('input[name="filter"]').forEach(function (radio) {
            radio.addEventListener('change', function () {
                setSelectedOption();
                updatePreview();
            });
        });

        setSelectedOption();
        updatePreview();

        var resetTimer = null;

        form.addEventListener('submit', function (event) {
            if (submit.disabled || exportBlocked) {
                event.preventDefault();
                return;
            }
            if (resetTimer) {
                window.clearTimeout(resetTimer);
            }
            submit.disabled = true;
            submit.textContent = LOADING_LABEL;
            submit.setAttribute('aria-busy', 'true');
            resetTimer = window.setTimeout(function () {
                resetTimer = null;
                if (exportBlocked) return;
                submit.disabled = false;
                submit.textContent = SUBMIT_LABEL;
                submit.removeAttribute('aria-busy');
            }, TIMEOUT_MS);
        });
    }

    document.addEventListener('DOMContentLoaded', initExportForm);
})();

/* Nueva entrada con IA: envía el formulario por fetch y muestra el borrador en vivo (SSE).
 * Sin JavaScript el formulario hace un POST normal y el servidor redirige al terminar. */
(function () {
    'use strict';

    var STATUS_MESSAGES = {
        400: 'Revisa el formulario.',
        403: 'No tienes permiso para usar la IA.',
        429: 'Has alcanzado el límite de peticiones de IA por hora. Inténtalo más tarde.',
        503: 'La IA no está disponible.'
    };
    var GENERIC_ERROR = 'No se ha podido generar el borrador. Inténtalo de nuevo.';

    function initAiDraft() {
        var form = document.getElementById('aiDraftForm');
        if (!form || !window.fetch || !window.TextDecoder) return;

        var submit = document.getElementById('aiDraftSubmit');
        var cancel = document.getElementById('aiDraftCancel');
        var status = document.getElementById('aiDraftStatus');
        var alertBox = document.getElementById('aiDraftAlert');
        var preview = document.getElementById('aiDraftPreview');
        var streamUrl = form.getAttribute('data-stream-url');
        var controller = null;

        function setBusy(busy) {
            form.querySelectorAll('input:not([type="hidden"]), select, textarea').forEach(function (el) {
                el.disabled = busy;
            });
            submit.disabled = busy;
            cancel.hidden = !busy;
            preview.setAttribute('aria-busy', busy ? 'true' : 'false');
        }

        function showError(message) {
            alertBox.textContent = message;
            alertBox.hidden = false;
            status.textContent = '';
        }

        function handleEvent(name, data) {
            if (name === 'chunk') {
                preview.textContent += data.text;
                preview.scrollTop = preview.scrollHeight;
            } else if (name === 'done') {
                status.textContent = 'Borrador guardado. Abriendo el editor…';
                window.location.assign(data.edit_url);
                return true;
            } else if (name === 'error') {
                showError(data.message || GENERIC_ERROR);
                return true;
            }
            return false;
        }

        /* Separa el texto recibido en eventos SSE ("event:" + "data:", terminados en línea en blanco). */
        function parseEvents(buffer, onEvent) {
            var blocks = buffer.split('\n\n');
            var rest = blocks.pop();
            var finished = false;
            blocks.forEach(function (block) {
                if (finished) return;
                var name = 'message';
                var data = '';
                block.split('\n').forEach(function (line) {
                    if (line.indexOf('event: ') === 0) name = line.slice(7);
                    else if (line.indexOf('data: ') === 0) data += line.slice(6);
                });
                try {
                    finished = onEvent(name, JSON.parse(data || '{}'));
                } catch (e) {
                    finished = onEvent('error', { message: GENERIC_ERROR });
                }
            });
            return { rest: rest, finished: finished };
        }

        function readError(response) {
            return response.json().then(function (body) {
                if (body && body.errors && body.errors.length) return body.errors.join(' ');
                if (body && body.error) return body.error;
                return STATUS_MESSAGES[response.status] || GENERIC_ERROR;
            }, function () {
                return STATUS_MESSAGES[response.status] || GENERIC_ERROR;
            });
        }

        function stream(response) {
            var reader = response.body.getReader();
            var decoder = new TextDecoder();
            var buffer = '';
            var finished = false;

            function pump() {
                return reader.read().then(function (chunk) {
                    if (chunk.done) {
                        if (!finished) showError(GENERIC_ERROR);
                        return finished;
                    }
                    buffer += decoder.decode(chunk.value, { stream: true });
                    var parsed = parseEvents(buffer, handleEvent);
                    buffer = parsed.rest;
                    finished = parsed.finished;
                    return finished ? true : pump();
                });
            }
            return pump();
        }

        form.addEventListener('submit', function (event) {
            event.preventDefault();
            if (submit.disabled) return;
            var body = new FormData(form);
            controller = new AbortController();
            alertBox.hidden = true;
            alertBox.textContent = '';
            preview.textContent = '';
            preview.hidden = false;
            var sourceUrl = String(body.get('source_url') || '').trim();
            status.textContent = sourceUrl
                ? 'Leyendo la URL de referencia y generando el borrador… puede tardar un poco.'
                : 'Generando el borrador… puede tardar un poco antes de empezar a escribir.';
            setBusy(true);

            fetch(streamUrl, {
                method: 'POST',
                body: body,
                signal: controller.signal,
                credentials: 'same-origin',
                headers: { 'Accept': 'text/event-stream' }
            }).then(function (response) {
                if (!response.ok) {
                    return readError(response).then(function (message) { showError(message); });
                }
                return stream(response);
            }).catch(function (err) {
                if (err && err.name === 'AbortError') {
                    status.textContent = 'Generación cancelada; no se ha guardado nada.';
                } else {
                    showError(GENERIC_ERROR);
                }
            }).then(function () {
                controller = null;
                setBusy(false);
            });
        });

        cancel.addEventListener('click', function () {
            if (controller) controller.abort();
        });
    }

    document.addEventListener('DOMContentLoaded', initAiDraft);
})();

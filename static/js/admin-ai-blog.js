/* Crear blog con IA: pide la propuesta, deja editarla y genera las entradas marcadas
 * de una en una. Cada entrada se guarda como borrador en cuanto termina. */
(function () {
    'use strict';

    var STATUS_MESSAGES = {
        400: 'Revisa el formulario.',
        403: 'No tienes permiso para usar la IA.',
        429: 'Has alcanzado el límite de peticiones de IA por hora. Inténtalo más tarde.',
        503: 'La IA no está disponible.'
    };
    var GENERIC_ERROR = 'No se ha podido completar la petición. Inténtalo de nuevo.';

    function readError(response) {
        var fallback = STATUS_MESSAGES[response.status] || GENERIC_ERROR;
        return response.json().then(function (body) {
            if (body && body.errors && body.errors.length) return body.errors.join(' ');
            return (body && body.error) || fallback;
        }, function () { return fallback; });
    }

    /* Error que impide seguir con las demás entradas (límite, sesión, red…). */
    function fatal(message) {
        var error = new Error(message);
        error.fatal = true;
        return error;
    }

    /* POST con respuesta SSE. Resuelve con los datos de "done"; rechaza con "error" o si se corta. */
    function postStream(url, body, signal, onChunk) {
        return fetch(url, {
            method: 'POST', body: body, signal: signal, credentials: 'same-origin',
            headers: { 'Accept': 'text/event-stream' }
        }).then(function (response) {
            if (!response.ok) {
                return readError(response).then(function (message) {
                    throw response.status === 400 ? new Error(message) : fatal(message);
                });
            }
            var type = response.headers.get('Content-Type') || '';
            if (response.redirected || type.indexOf('text/event-stream') !== 0) {
                throw fatal('La sesión ha caducado. Vuelve a entrar e inténtalo de nuevo.');
            }
            var reader = response.body.getReader();
            var decoder = new TextDecoder();
            var buffer = '';

            function handle(block) {
                var name = '';
                var data = '';
                block.split('\n').forEach(function (line) {
                    if (line.indexOf('event: ') === 0) name = line.slice(7);
                    else if (line.indexOf('data: ') === 0) data += line.slice(6);
                });
                if (!name) return null; // latido
                var payload = JSON.parse(data || '{}');
                if (name === 'error') throw new Error(payload.message || GENERIC_ERROR);
                if (name === 'chunk' && onChunk) onChunk(payload.text);
                return name === 'done' ? payload : null;
            }

            function pump() {
                return reader.read().then(function (part) {
                    if (part.done) throw fatal('Se ha cortado la conexión. Inténtalo de nuevo.');
                    buffer += decoder.decode(part.value, { stream: true });
                    var blocks = buffer.split('\n\n');
                    buffer = blocks.pop();
                    for (var i = 0; i < blocks.length; i += 1) {
                        var done = handle(blocks[i]);
                        if (done) return done;
                    }
                    return pump();
                });
            }
            return pump();
        });
    }

    function isAbort(error) { return error && error.name === 'AbortError'; }

    function errorMessage(error) {
        // TypeError = fallo de red de fetch, con un texto técnico en inglés
        return error && error.message && !(error instanceof TypeError) && !(error instanceof SyntaxError)
            ? error.message : GENERIC_ERROR;
    }

    function initBlogAi() {
        var form = document.getElementById('blogPlanForm');
        if (!form || !window.fetch || !window.TextDecoder) return;

        var submit = document.getElementById('blogPlanSubmit');
        var cancel = document.getElementById('blogPlanCancel');
        var status = document.getElementById('blogPlanStatus');
        var alertBox = document.getElementById('blogPlanAlert');
        var container = document.getElementById('blogPlan');
        var csrf = form.querySelector('input[name="csrf_token"]').value;
        var controller = null;
        var pending = false; // hay una propuesta con entradas sin generar

        if (submit.hasAttribute('data-ai-disabled')) return;
        submit.disabled = false;

        function setFormBusy(busy) {
            form.querySelectorAll('input:not([type="hidden"]), select, textarea').forEach(function (el) {
                el.disabled = busy;
            });
            submit.disabled = busy;
        }

        window.addEventListener('beforeunload', function (event) {
            if (controller) event.preventDefault();
        });

        form.addEventListener('submit', function (event) {
            event.preventDefault();
            if (submit.disabled) return;
            if (pending && !window.confirm('Se descartará la propuesta actual. Los borradores ya creados se conservan. ¿Continuar?')) return;
            var body = new FormData(form);
            controller = new AbortController();
            alertBox.hidden = true;
            container.textContent = '';
            pending = false;
            status.textContent = 'Preparando la propuesta… puede tardar un minuto o más.';
            setFormBusy(true);
            cancel.hidden = false;

            postStream(form.getAttribute('data-plan-url'), body, controller.signal).then(function (data) {
                container.innerHTML = data.html; // HTML del servidor, ya escapado por Jinja
                status.textContent = 'Propuesta lista con ' + data.entries + (data.entries === 1 ? ' entrada.' : ' entradas.') + ' Revísala antes de generar.';
                pending = true;
                initPlan(body);
                document.getElementById('blogIdentityTitle').focus();
            }).catch(function (error) {
                status.textContent = isAbort(error) ? 'Propuesta cancelada.' : '';
                if (isAbort(error)) return;
                alertBox.textContent = errorMessage(error);
                alertBox.hidden = false;
            }).then(function () {
                controller = null;
                setFormBusy(false);
                cancel.hidden = true;
            });
        });

        cancel.addEventListener('click', function () { if (controller) controller.abort(); });

        /* brief: datos del encargo con el que se hizo esta propuesta (el formulario puede cambiar después) */
        function initPlan(brief) {
            var identity = document.getElementById('blogIdentityForm');
            var identitySave = document.getElementById('blogIdentitySave');
            var identityStatus = document.getElementById('blogIdentityStatus');
            var entriesForm = document.getElementById('blogEntriesForm');
            var generate = document.getElementById('blogEntriesSubmit');
            var stop = document.getElementById('blogEntriesCancel');
            var entriesStatus = document.getElementById('blogEntriesStatus');
            var entriesAlert = document.getElementById('blogEntriesAlert');
            var entries = Array.prototype.slice.call(entriesForm.querySelectorAll('[data-entry]'));

            function field(entry, name) { return entry.querySelector('[name="' + name + '"]'); }
            function isDone(entry) { return entry.hasAttribute('data-done'); }
            function setEntryStatus(entry, text) { entry.querySelector('[data-entry-status]').textContent = text; }

            identity.addEventListener('submit', function (event) {
                event.preventDefault();
                var body = new FormData(identity);
                body.append('csrf_token', csrf);
                identitySave.disabled = true;
                identityStatus.textContent = 'Guardando…';
                fetch(form.getAttribute('data-settings-url'), {
                    method: 'POST', body: body, credentials: 'same-origin', headers: { 'Accept': 'application/json' }
                }).then(function (response) {
                    if (!response.ok) return readError(response).then(function (message) { throw new Error(message); });
                    return response.json();
                }).then(function (data) {
                    identityStatus.textContent = 'Guardado. El blog se llama ahora «' + data.name + '».';
                }).catch(function (error) {
                    identityStatus.textContent = 'No se ha guardado. ' + errorMessage(error);
                }).then(function () { identitySave.disabled = false; });
            });

            function entryBody(entry) {
                var body = new FormData();
                body.append('csrf_token', csrf);
                ['title', 'brief', 'summary', 'tags'].forEach(function (name) {
                    body.append(name, field(entry, name).value);
                });
                ['prompt', 'tone', 'length', 'audience'].forEach(function (name) {
                    body.append(name, brief.get(name) || '');
                });
                body.append('blog_name', identity.elements.namedItem('name').value);
                body.append('blog_description', identity.elements.namedItem('description').value);
                entries.forEach(function (other) {
                    if (other !== entry && (isDone(other) || field(other, 'selected').checked)) {
                        body.append('other_title', field(other, 'title').value);
                    }
                });
                return body;
            }

            function markDone(entry, data) {
                entry.setAttribute('data-done', '');
                field(entry, 'selected').checked = false;
                setEntryStatus(entry, 'Borrador guardado. ');
                var link = document.createElement('a');
                link.href = data.edit_url;
                link.target = '_blank';
                link.rel = 'noopener';
                link.textContent = 'Revisar «' + field(entry, 'title').value + '» (se abre en otra pestaña)';
                entry.querySelector('[data-entry-status]').appendChild(link);
            }

            function setEntriesBusy(busy) {
                // Los campos se bloquean uno a uno: el enlace de las terminadas sigue activo
                entries.forEach(function (entry) {
                    entry.querySelectorAll('input, textarea').forEach(function (el) {
                        el.disabled = busy || isDone(entry);
                    });
                });
                generate.disabled = busy || entries.every(isDone);
                stop.hidden = !busy;
                submit.disabled = busy;
            }

            function runEntry(entry, position, total) {
                var words = 0;
                setEntryStatus(entry, 'Escribiendo…');
                entriesStatus.textContent = 'Generando ' + position + ' de ' + total + ': ' + field(entry, 'title').value;
                return postStream(form.getAttribute('data-entry-url'), entryBody(entry), controller.signal, function (text) {
                    words += (text.match(/\s+/g) || []).length;
                    setEntryStatus(entry, 'Escribiendo… ' + words + ' palabras');
                }).then(function (data) {
                    markDone(entry, data);
                    return true;
                }, function (error) {
                    setEntryStatus(entry, isAbort(error) ? 'Detenida; no se ha guardado.' : 'No se ha generado: ' + errorMessage(error));
                    if (isAbort(error) || error.fatal || error instanceof TypeError) throw error;
                    return false;
                });
            }

            entriesForm.addEventListener('submit', function (event) {
                event.preventDefault();
                if (generate.disabled) return;
                var queue = entries.filter(function (entry) { return !isDone(entry) && field(entry, 'selected').checked; });
                entriesAlert.hidden = true;
                if (!queue.length) {
                    entriesAlert.textContent = 'Marca al menos una entrada.';
                    entriesAlert.hidden = false;
                    return;
                }
                var saved = 0;
                var stopped = false;
                controller = new AbortController();
                setEntriesBusy(true);

                queue.reduce(function (previous, entry, index) {
                    return previous.then(function () {
                        return runEntry(entry, index + 1, queue.length).then(function (ok) { if (ok) saved += 1; });
                    });
                }, Promise.resolve()).catch(function (error) {
                    stopped = true;
                    if (isAbort(error)) return;
                    entriesAlert.textContent = errorMessage(error);
                    entriesAlert.hidden = false;
                }).then(function () {
                    controller = null;
                    pending = !entries.every(isDone);
                    setEntriesBusy(false);
                    entriesStatus.textContent = (stopped ? 'Detenido. ' : '') + 'Borradores guardados: ' + saved + ' de ' + queue.length + '.' +
                        (saved < queue.length ? ' Las demás siguen marcadas para reintentar.' : ' Están en el panel, sin publicar.');
                });
            });

            stop.addEventListener('click', function () { if (controller) controller.abort(); });
        }
    }

    document.addEventListener('DOMContentLoaded', initBlogAi);
})();

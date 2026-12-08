/* Asistente de IA en el editor: reescribir, resumir o corregir (propuesta en streaming)
 * y proponer metadatos. Nada cambia en el editor ni en los campos hasta que el autor
 * acepta; descartar no toca nada. Sin JavaScript el panel queda oculto. */
(function () {
    'use strict';

    var STATUS_MESSAGES = {
        400: 'Revisa el texto enviado.',
        403: 'No tienes permiso para usar la IA.',
        429: 'Has alcanzado el límite de peticiones de IA por hora. Inténtalo más tarde.',
        503: 'La IA no está disponible.'
    };
    var GENERIC_ERROR = 'La IA no ha podido completar la propuesta. Inténtalo de nuevo.';
    var SCOPE_ALL = 'Se aplicará a todo el texto. Selecciona un fragmento para trabajar solo con él.';
    var CHANGED_ERROR = 'El texto ha cambiado mientras se generaba la propuesta, así que no se ha aplicado. ' +
        'Puedes copiarla o pedirla de nuevo.';

    function initAiAssist() {
        var panel = document.getElementById('aiAssist');
        var editor = window.postEditor;
        if (!panel || !editor || !window.fetch || !window.TextDecoder) return;
        panel.hidden = false;

        var cm = editor.codemirror;
        var form = document.getElementById('postForm');
        var assisted = document.getElementById('aiAssisted');
        var scopeHint = document.getElementById('aiAssistScope');
        var status = document.getElementById('aiAssistStatus');
        var alertBox = document.getElementById('aiAssistAlert');
        var cancel = document.getElementById('aiAssistCancel');
        var actionButtons = panel.querySelectorAll('[data-assist-action]');
        var metadataButton = document.getElementById('aiMetadataButton');

        var proposal = document.getElementById('aiProposal');
        var proposalText = document.getElementById('aiProposalText');
        var accept = document.getElementById('aiProposalAccept');
        var discard = document.getElementById('aiProposalDiscard');

        var metadata = document.getElementById('aiMetadata');
        var metaValues = {
            title: document.getElementById('aiMetaTitle'),
            summary: document.getElementById('aiMetaSummary'),
            tags: document.getElementById('aiMetaTags')
        };
        var metaApplyAll = document.getElementById('aiMetaApplyAll');
        var metaDiscard = document.getElementById('aiMetaDiscard');

        var controller = null;
        var target = null;      // {from, to, original}: dónde se aplicará la propuesta
        var proposalValue = null;
        var suggestion = null;  // {title, summary, tags}
        var lastTrigger = null;

        // ── Utilidades ──────────────────────────────────────────────────────

        function setBusy(busy) {
            actionButtons.forEach(function (button) { button.disabled = busy; });
            metadataButton.disabled = busy;
            cancel.hidden = !busy;
            proposalText.setAttribute('aria-busy', busy ? 'true' : 'false');
        }

        function clearAlert() {
            alertBox.hidden = true;
            alertBox.textContent = '';
        }

        function showError(message) {
            alertBox.textContent = message;
            alertBox.hidden = false;
            status.textContent = '';
        }

        function markAssisted() {
            if (assisted) assisted.value = '1';
        }

        function csrfToken() {
            var input = form.querySelector('input[name="csrf_token"]');
            return input ? input.value : '';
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

        function hideProposals() {
            proposal.hidden = true;
            metadata.hidden = true;
            proposalText.textContent = '';
            proposalValue = null;
            suggestion = null;
            target = null;
            accept.disabled = true;
        }

        function returnFocus() {
            if (lastTrigger && !lastTrigger.disabled) lastTrigger.focus();
            else cm.focus();
        }

        function updateScope() {
            if (!scopeHint) return;
            if (cm.somethingSelected()) {
                var length = cm.getSelection().length;
                scopeHint.textContent = 'Se aplicará a la selección (' + length + ' caracteres).';
            } else {
                scopeHint.textContent = SCOPE_ALL;
            }
        }

        // ── Reescribir / resumir / corregir ─────────────────────────────────

        function currentTarget() {
            if (cm.somethingSelected()) {
                return { from: cm.getCursor('from'), to: cm.getCursor('to'), original: cm.getSelection() };
            }
            var last = cm.lastLine();
            return { from: { line: 0, ch: 0 }, to: { line: last, ch: cm.getLine(last).length }, original: cm.getValue() };
        }

        function handleEvent(name, data) {
            if (name === 'chunk') {
                proposalText.textContent += data.text;
                proposalText.scrollTop = proposalText.scrollHeight;
                return false;
            }
            if (name === 'done') {
                proposalValue = data.text;
                proposalText.textContent = data.text;
                accept.disabled = false;
                status.textContent = 'Propuesta lista. Acéptala para aplicarla o descártala.';
                return true;
            }
            if (name === 'error') {
                proposal.hidden = true;
                showError(data.message || GENERIC_ERROR);
                return true;
            }
            return false;
        }

        /* Separa el texto recibido en eventos SSE ("event:" + "data:", terminados en línea en blanco). */
        function parseEvents(buffer) {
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
                    finished = handleEvent(name, JSON.parse(data || '{}'));
                } catch (e) {
                    finished = handleEvent('error', { message: GENERIC_ERROR });
                }
            });
            return { rest: rest, finished: finished };
        }

        function stream(response) {
            var reader = response.body.getReader();
            var decoder = new TextDecoder();
            var buffer = '';

            function pump() {
                return reader.read().then(function (chunk) {
                    if (chunk.done) {
                        handleEvent('error', { message: GENERIC_ERROR });
                        return;
                    }
                    buffer += decoder.decode(chunk.value, { stream: true });
                    var parsed = parseEvents(buffer);
                    buffer = parsed.rest;
                    if (parsed.finished) {
                        reader.cancel();
                        return;
                    }
                    return pump();
                });
            }
            return pump();
        }

        function finishRequest() {
            controller = null;
            setBusy(false);
            if (!accept.disabled) accept.focus();
        }

        function failRequest(err) {
            proposal.hidden = true;
            metadata.hidden = true;
            if (err && err.name === 'AbortError') {
                status.textContent = 'Petición cancelada; no se ha cambiado nada.';
            } else {
                showError(GENERIC_ERROR);
            }
        }

        function requestAssist(button) {
            var action = button.getAttribute('data-assist-action');
            var chosen = currentTarget();
            if (!chosen.original.trim()) {
                showError('No hay texto sobre el que trabajar.');
                return;
            }
            hideProposals();
            clearAlert();
            lastTrigger = button;
            target = chosen;
            proposal.hidden = false;
            status.textContent = button.textContent.trim() + ': generando la propuesta…';
            setBusy(true);

            var body = new FormData();
            body.append('csrf_token', csrfToken());
            body.append('action', action);
            body.append('text', chosen.original);
            controller = new AbortController();

            fetch(panel.getAttribute('data-assist-url'), {
                method: 'POST',
                body: body,
                signal: controller.signal,
                credentials: 'same-origin',
                headers: { 'Accept': 'text/event-stream' }
            }).then(function (response) {
                if (!response.ok) {
                    return readError(response).then(function (message) {
                        proposal.hidden = true;
                        showError(message);
                    });
                }
                return stream(response);
            }).catch(failRequest).then(finishRequest);
        }

        accept.addEventListener('click', function () {
            if (proposalValue === null || !target) return;
            if (cm.getRange(target.from, target.to) !== target.original) {
                showError(CHANGED_ERROR);
                return;
            }
            cm.replaceRange(proposalValue, target.from, target.to, '+ai');
            markAssisted();
            hideProposals();
            clearAlert();
            status.textContent = 'Propuesta aplicada. Puedes deshacerla con Ctrl+Z en el editor.';
            cm.focus();
        });

        discard.addEventListener('click', function () {
            if (controller) controller.abort();
            hideProposals();
            clearAlert();
            status.textContent = 'Propuesta descartada; el texto no ha cambiado.';
            returnFocus();
        });

        // ── Metadatos ───────────────────────────────────────────────────────

        function applyMeta(field) {
            if (!suggestion || !suggestion[field]) return false;
            var input = document.getElementById(field);
            input.value = suggestion[field];
            input.dispatchEvent(new Event('input', { bubbles: true }));
            markAssisted();
            return true;
        }

        function showMetadata(data) {
            suggestion = { title: data.title || '', summary: data.meta_description || '', tags: data.tags || '' };
            Object.keys(metaValues).forEach(function (field) {
                metaValues[field].textContent = suggestion[field] || '(sin propuesta)';
                var button = metadata.querySelector('[data-meta-apply="' + field + '"]');
                button.disabled = !suggestion[field];
            });
            metadata.hidden = false;
            status.textContent = 'Metadatos propuestos. Usa los que quieras; podrás editarlos después.';
            metaApplyAll.focus();
        }

        metadataButton.addEventListener('click', function () {
            var content = cm.getValue();
            if (!content.trim()) {
                showError('Escribe el contenido antes de pedir metadatos.');
                return;
            }
            hideProposals();
            clearAlert();
            lastTrigger = metadataButton;
            status.textContent = 'Proponiendo metadatos…';
            setBusy(true);

            var body = new FormData();
            body.append('csrf_token', csrfToken());
            body.append('title', document.getElementById('title').value);
            body.append('content', content);
            controller = new AbortController();

            fetch(panel.getAttribute('data-metadata-url'), {
                method: 'POST',
                body: body,
                signal: controller.signal,
                credentials: 'same-origin',
                headers: { 'Accept': 'application/json' }
            }).then(function (response) {
                if (!response.ok) {
                    return readError(response).then(showError);
                }
                return response.json().then(showMetadata);
            }).catch(failRequest).then(function () {
                controller = null;
                setBusy(false);
            });
        });

        metadata.querySelectorAll('[data-meta-apply]').forEach(function (button) {
            button.addEventListener('click', function () {
                var field = button.getAttribute('data-meta-apply');
                if (applyMeta(field)) {
                    button.disabled = true;
                    status.textContent = 'Aplicado. Puedes editar el campo cuando quieras.';
                }
            });
        });

        metaApplyAll.addEventListener('click', function () {
            ['title', 'summary', 'tags'].forEach(applyMeta);
            hideProposals();
            status.textContent = 'Metadatos aplicados al título, el resumen y las etiquetas.';
            document.getElementById('title').focus();
        });

        metaDiscard.addEventListener('click', function () {
            hideProposals();
            status.textContent = 'Metadatos descartados; los campos no han cambiado.';
            returnFocus();
        });

        // ── Eventos generales ───────────────────────────────────────────────

        actionButtons.forEach(function (button) {
            button.addEventListener('click', function () {
                if (!controller) requestAssist(button);
            });
        });

        cancel.addEventListener('click', function () {
            if (controller) controller.abort();
        });

        if (scopeHint) cm.on('cursorActivity', updateScope);
    }

    document.addEventListener('DOMContentLoaded', initAiAssist);
})();

(function() {
    'use strict';

    var MODAL_INERT_SELECTORS = ['.skip-link', 'nav', '.flash-container', 'main', 'footer'];

    function getFocusableElements(container) {
        return Array.from(container.querySelectorAll(
            'a[href], button:not([disabled]), textarea, input, select, [tabindex]:not([tabindex="-1"])'
        )).filter(function(el) {
            return !el.hasAttribute('disabled') && el.getAttribute('aria-hidden') !== 'true';
        });
    }

    var modalReturnFocus = null;

    function setBackgroundInert(inert) {
        MODAL_INERT_SELECTORS.forEach(function(selector) {
            document.querySelectorAll(selector).forEach(function(el) {
                if (inert) {
                    el.setAttribute('inert', '');
                } else {
                    el.removeAttribute('inert');
                }
            });
        });
    }

    function trapModalFocus(event) {
        if (event.key !== 'Tab') return;
        var modal = document.getElementById('infoModal');
        if (!modal || !modal.classList.contains('show')) return;
        var panel = modal.querySelector('.modal-content');
        if (!panel) return;
        var focusables = getFocusableElements(panel);
        if (focusables.length === 0) return;
        var first = focusables[0];
        var last = focusables[focusables.length - 1];
        if (event.shiftKey && document.activeElement === first) {
            event.preventDefault();
            last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
            event.preventDefault();
            first.focus();
        }
    }

    function getProfileLinks() {
        var profileDropdown = document.getElementById('profileDropdown');
        if (!profileDropdown) return [];
        return Array.from(profileDropdown.querySelectorAll('a[href]'));
    }

    function setProfileMenuOpen(isOpen) {
        var profileBtn = document.getElementById('profileBtn');
        var profileDropdown = document.getElementById('profileDropdown');
        if (!profileBtn || !profileDropdown) return;
        profileDropdown.classList.toggle('open', isOpen);
        profileBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        if (isOpen) {
            var links = getProfileLinks();
            if (links.length) links[0].focus();
        }
    }

    function setNavOpen(isOpen) {
        var navToggle = document.getElementById('navToggle');
        var navMenu = document.getElementById('navMenu');
        if (!navToggle || !navMenu) return;
        navMenu.classList.toggle('open', isOpen);
        navToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    }

    function setModalBodyLoading() {
        var body = document.getElementById('modalBody');
        if (!body) return;
        body.textContent = '';
        var p = document.createElement('p');
        p.textContent = 'Cargando...';
        body.appendChild(p);
    }

    function setModalBodyJson(data) {
        var body = document.getElementById('modalBody');
        if (!body) return;
        body.textContent = '';
        var pre = document.createElement('pre');
        pre.textContent = JSON.stringify(data, null, 2);
        body.appendChild(pre);
    }

    function setModalBodyError(message) {
        var body = document.getElementById('modalBody');
        if (!body) return;
        body.textContent = '';
        var p = document.createElement('p');
        p.className = 'text-error';
        p.textContent = 'Error: ' + message;
        body.appendChild(p);
    }

    function closeModal() {
        var modal = document.getElementById('infoModal');
        if (!modal || !modal.classList.contains('show')) return;
        modal.classList.remove('show');
        modal.setAttribute('aria-hidden', 'true');
        modal.removeEventListener('keydown', trapModalFocus);
        setBackgroundInert(false);
        if (modalReturnFocus && typeof modalReturnFocus.focus === 'function') {
            modalReturnFocus.focus();
        }
        modalReturnFocus = null;
    }

    function openModal(title, url) {
        var modal = document.getElementById('infoModal');
        if (!modal) return;
        modalReturnFocus = document.activeElement;
        var modalTitle = document.getElementById('modalTitle');
        if (modalTitle) modalTitle.textContent = title;
        setModalBodyLoading();
        modal.classList.add('show');
        modal.setAttribute('aria-hidden', 'false');
        setBackgroundInert(true);
        modal.addEventListener('keydown', trapModalFocus);
        var modalClose = document.getElementById('modalClose');
        if (modalClose) modalClose.focus();
        fetch(url)
            .then(function(r) { return r.json(); })
            .then(setModalBodyJson)
            .catch(function(e) { setModalBodyError(e.message); });
    }

    window.openModal = openModal;
    window.closeModal = closeModal;

    window.addEventListener('keydown', function(e) {
        if (e.key !== 'Escape') return;
        var profileDropdown = document.getElementById('profileDropdown');
        var profileBtn = document.getElementById('profileBtn');
        if (profileDropdown && profileDropdown.classList.contains('open')) {
            setProfileMenuOpen(false);
            if (profileBtn) profileBtn.focus();
            return;
        }
        closeModal();
        setNavOpen(false);
    });

    window.addEventListener('click', function(e) {
        if (e.target.id === 'infoModal') closeModal();
    });

    var profileBtn = document.getElementById('profileBtn');
    var profileDropdown = document.getElementById('profileDropdown');
    if (profileBtn && profileDropdown) {
        profileBtn.addEventListener('click', function(e) {
            e.stopPropagation();
            setProfileMenuOpen(!profileDropdown.classList.contains('open'));
        });
        profileBtn.addEventListener('keydown', function(e) {
            if (e.key === 'ArrowDown' && !profileDropdown.classList.contains('open')) {
                e.preventDefault();
                setProfileMenuOpen(true);
            }
        });
        profileDropdown.addEventListener('keydown', function(e) {
            var links = getProfileLinks();
            if (!links.length) return;
            var idx = links.indexOf(document.activeElement);
            if (e.key === 'ArrowDown') {
                e.preventDefault();
                links[(idx + 1 + links.length) % links.length].focus();
            } else if (e.key === 'ArrowUp') {
                e.preventDefault();
                if (idx <= 0) {
                    setProfileMenuOpen(false);
                    profileBtn.focus();
                } else {
                    links[idx - 1].focus();
                }
            } else if (e.key === 'Escape') {
                e.preventDefault();
                setProfileMenuOpen(false);
                profileBtn.focus();
            } else if (e.key === 'Tab') {
                setProfileMenuOpen(false);
            }
        });
        document.addEventListener('click', function() {
            setProfileMenuOpen(false);
        });
        profileDropdown.addEventListener('click', function(e) {
            e.stopPropagation();
        });
    }

    var navToggle = document.getElementById('navToggle');
    var navMenu = document.getElementById('navMenu');
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function() {
            setNavOpen(!navMenu.classList.contains('open'));
        });
    }

    var modalClose = document.getElementById('modalClose');
    if (modalClose) {
        modalClose.addEventListener('click', closeModal);
    }
})();

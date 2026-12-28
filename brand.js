/**
 * FRANCESCA GRANDI — MENTAL COACH
 * Navigation, Service Preselection, Accessible Contact Form (Web3Forms) & Cookie Consent
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Mobile Menu Drawer
    const mobileToggle = document.querySelector('.mobile-toggle');
    const mobileNav = document.querySelector('.mobile-nav');

    function closeMobileNav() {
        if (!mobileNav || !mobileToggle) return;
        mobileNav.classList.remove('open');
        mobileToggle.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
    }

    if (mobileToggle && mobileNav) {
        mobileToggle.addEventListener('click', () => {
            const isOpen = mobileNav.classList.contains('open');
            if (isOpen) {
                closeMobileNav();
            } else {
                mobileNav.classList.add('open');
                mobileToggle.setAttribute('aria-expanded', 'true');
                document.body.style.overflow = 'hidden';
            }
        });

        mobileNav.querySelectorAll('a').forEach((link) => {
            link.addEventListener('click', closeMobileNav);
        });

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && mobileNav.classList.contains('open')) {
                closeMobileNav();
                mobileToggle.focus();
            }
        });
    }

    // 2. Active Navigation Highlight
    const pathname = window.location.pathname;
    const currentPath = pathname.split('/').pop() || 'index.html';
    const isBlogActive = pathname.includes('/blog') || currentPath === 'blog.html';

    document.querySelectorAll('.nav-link, .mobile-links a').forEach((link) => {
        const href = link.getAttribute('href');
        if (!href || href.startsWith('#')) return;
        const linkPath = href.split('/').pop().split('#')[0];
        link.classList.remove('active');
        if (isBlogActive && (linkPath === 'blog.html' || href.includes('blog'))) {
            link.classList.add('active');
        } else if (!isBlogActive && (linkPath === currentPath || (currentPath === '' && linkPath === 'index.html'))) {
            link.classList.add('active');
        }
    });

    // 3. Service Selection Cards Sync & CTA Preselection
    const serviceRadios = document.querySelectorAll('input[name="Servizio"]');
    const serviceOptionLabels = document.querySelectorAll('.service-option');
    const servizioError = document.getElementById('servizioError');

    function syncServiceOptionStyles() {
        serviceOptionLabels.forEach((label) => {
            const radio = label.querySelector('input[type="radio"]');
            if (radio && radio.checked) {
                label.classList.add('is-selected');
            } else {
                label.classList.remove('is-selected');
            }
        });
    }

    function selectServiceByValue(serviceName) {
        if (!serviceName) return;
        let matched = false;
        serviceRadios.forEach((radio) => {
            if (radio.value.toLowerCase() === serviceName.toLowerCase()) {
                radio.checked = true;
                matched = true;
            }
        });
        if (matched) {
            syncServiceOptionStyles();
            if (servizioError) servizioError.classList.remove('is-visible');
        }
    }

    serviceRadios.forEach((radio) => {
        radio.addEventListener('change', () => {
            syncServiceOptionStyles();
            if (servizioError) servizioError.classList.remove('is-visible');
        });
    });

    // Click sui pulsanti dei 3 servizi -> scroll fluido al modulo + preselezione automatica
    document.querySelectorAll('[data-select-service]').forEach((btn) => {
        btn.addEventListener('click', (e) => {
            const serviceName = btn.getAttribute('data-select-service');
            const contactSection = document.getElementById('contatti');
            selectServiceByValue(serviceName);

            // Se il modulo era nascosto dopo un invio precedente, lo rende di nuovo compilabile
            const contactFormEl = document.getElementById('contactForm');
            const feedbackEl = document.getElementById('formFeedback');
            if (contactFormEl && contactFormEl.style.display === 'none') {
                contactFormEl.style.display = 'block';
                if (feedbackEl) {
                    feedbackEl.classList.remove('is-visible', 'is-error');
                    feedbackEl.innerHTML = '';
                }
            }

            // Tracciamento GA4 non invasivo
            if (typeof window.gtag === 'function') {
                window.gtag('event', 'select_service_cta', {
                    service_name: serviceName
                });
            }

            if (contactSection) {
                e.preventDefault();
                contactSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
                if (history.pushState) {
                    history.pushState(null, '', '#contatti');
                }
            }
        });
    });

    // Smooth scroll generico per anchor links interni (es. #servizi, #contatti dal menu)
    document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
        if (anchor.hasAttribute('data-select-service')) return;
        anchor.addEventListener('click', (e) => {
            const targetId = anchor.getAttribute('href');
            if (!targetId || targetId === '#') return;
            const targetEl = document.querySelector(targetId);
            if (targetEl) {
                e.preventDefault();
                targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
                if (history.pushState) {
                    history.pushState(null, '', targetId);
                }
            }
        });
    });

    // Supporto eventuale query parameter ?servizio=...
    const urlParams = new URLSearchParams(window.location.search);
    const paramService = urlParams.get('servizio');
    if (paramService) {
        selectServiceByValue(paramService);
    }

    // 4. Cookie Consent Manager (GDPR)
    const cookieBanner = document.getElementById('cookieBanner');
    const acceptBtn = document.getElementById('acceptCookies');
    const rejectBtn = document.getElementById('rejectCookies');
    const CONSENT_KEY = 'fg_cookie_consent_v1';

    if (cookieBanner) {
        const savedConsent = localStorage.getItem(CONSENT_KEY);
        if (!savedConsent) {
            setTimeout(() => {
                cookieBanner.classList.add('show');
            }, 900);
        }

        if (acceptBtn) {
            acceptBtn.addEventListener('click', () => {
                localStorage.setItem(CONSENT_KEY, 'accepted');
                cookieBanner.classList.remove('show');
            });
        }

        if (rejectBtn) {
            rejectBtn.addEventListener('click', () => {
                localStorage.setItem(CONSENT_KEY, 'essential_only');
                cookieBanner.classList.remove('show');
            });
        }
    }

    // 5. Contact Form Handler (Web3Forms -> hello.francescagrandi@gmail.com)
    const WEB3FORMS_ENDPOINT = 'https://api.web3forms.com/submit';
    const WEB3FORMS_KEY = 'e9c6bb0c-3701-40cc-b49e-af277294e58b';
    const contactForm = document.getElementById('contactForm');
    const formFeedback = document.getElementById('formFeedback');

    if (contactForm) {
        const nomeInput = document.getElementById('nome');
        const emailInput = document.getElementById('email');
        const messaggioInput = document.getElementById('messaggio');
        const privacyInput = document.getElementById('privacy');
        const submitBtn = document.getElementById('submitBtn');

        const nomeError = document.getElementById('nomeError');
        const emailError = document.getElementById('emailError');
        const privacyError = document.getElementById('privacyError');

        let isSubmitting = false;

        const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

        function clearInlineErrors() {
            [nomeError, emailError, servizioError, privacyError].forEach((el) => {
                if (el) el.classList.remove('is-visible');
            });
        }

        if (nomeInput && nomeError) {
            nomeInput.addEventListener('input', () => {
                if (nomeInput.value.trim().length > 0) nomeError.classList.remove('is-visible');
            });
        }

        if (emailInput && emailError) {
            emailInput.addEventListener('input', () => {
                if (EMAIL_REGEX.test(emailInput.value.trim())) emailError.classList.remove('is-visible');
            });
        }

        if (privacyInput && privacyError) {
            privacyInput.addEventListener('change', () => {
                if (privacyInput.checked) privacyError.classList.remove('is-visible');
            });
        }

        function showFeedback(type, title, lines) {
            if (!formFeedback) return;
            formFeedback.classList.remove('is-error');
            if (type === 'error') {
                formFeedback.classList.add('is-error');
            }
            const paragraphsHtml = lines.map((line) => `<p class="form-feedback-text">${line}</p>`).join('');
            formFeedback.innerHTML = `<div class="form-feedback-title">${title}</div>${paragraphsHtml}`;
            formFeedback.classList.add('is-visible');
            formFeedback.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }

        contactForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            if (isSubmitting) return;
            clearInlineErrors();

            const nomeVal = nomeInput ? nomeInput.value.trim() : '';
            const emailVal = emailInput ? emailInput.value.trim() : '';
            const selectedRadio = contactForm.querySelector('input[name="Servizio"]:checked');
            const servizioVal = selectedRadio ? selectedRadio.value : '';
            const messaggioVal = messaggioInput ? messaggioInput.value.trim() : '';
            const privacyAccepted = privacyInput ? privacyInput.checked : false;
            const botcheckInput = contactForm.querySelector('input[name="botcheck"]');
            const isBot = botcheckInput && botcheckInput.checked;

            if (isBot) {
                return;
            }

            let firstInvalid = null;

            if (!nomeVal) {
                if (nomeError) nomeError.classList.add('is-visible');
                if (!firstInvalid) firstInvalid = nomeInput;
            }

            if (!emailVal || !EMAIL_REGEX.test(emailVal)) {
                if (emailError) emailError.classList.add('is-visible');
                if (!firstInvalid) firstInvalid = emailInput;
            }

            if (!servizioVal) {
                if (servizioError) servizioError.classList.add('is-visible');
                if (!firstInvalid && serviceRadios.length > 0) firstInvalid = serviceRadios[0];
            }

            if (!privacyAccepted) {
                if (privacyError) privacyError.classList.add('is-visible');
                if (!firstInvalid) firstInvalid = privacyInput;
            }

            if (firstInvalid) {
                firstInvalid.focus();
                return;
            }

            isSubmitting = true;
            const originalBtnHtml = submitBtn ? submitBtn.innerHTML : '<span>INVIA</span>';
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span>INVIO IN CORSO...</span>';
            }

            const now = new Date();
            const dataEOra = now.toLocaleString('it-IT', {
                dateStyle: 'short',
                timeStyle: 'medium'
            });

            const payload = {
                access_key: WEB3FORMS_KEY,
                subject: `Nuova richiesta coaching (${servizioVal}) — francescagrandi.it`,
                from_name: 'Sito francescagrandi.it',
                replyto: emailVal,
                Nome_e_Cognome: nomeVal,
                Email: emailVal,
                Servizio_Selezionato: servizioVal,
                Messaggio: messaggioVal || '(Nessun messaggio aggiuntivo)',
                Data_e_Ora: dataEOra,
                Consenso_Privacy: 'Accettato'
            };

            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 12000);

            try {
                const response = await fetch(WEB3FORMS_ENDPOINT, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json'
                    },
                    body: JSON.stringify(payload),
                    signal: controller.signal
                });
                clearTimeout(timeoutId);

                const data = await response.json();

                if (response.ok && data && data.success === true) {
                    if (typeof window.gtag === 'function') {
                        window.gtag('event', 'contact_form_submit', {
                            service_selected: servizioVal
                        });
                    }
                    showFeedback('success', 'RICHIESTA INVIATA.', [
                        'Ho ricevuto la tua richiesta.',
                        'Ti risponderò appena possibile.'
                    ]);
                    contactForm.reset();
                    syncServiceOptionStyles();
                    contactForm.style.display = 'none';
                } else {
                    showFeedback('error', 'Qualcosa è andato storto.', [
                        'Non siamo riusciti a inviare la tua richiesta. Riprova tra qualche istante.'
                    ]);
                }
            } catch (err) {
                clearTimeout(timeoutId);
                showFeedback('error', 'Qualcosa è andato storto.', [
                    'Non siamo riusciti a inviare la tua richiesta. Riprova tra qualche istante.'
                ]);
            } finally {
                isSubmitting = false;
                if (submitBtn) {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalBtnHtml;
                }
            }
        });
    }
});

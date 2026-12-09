/**
 * FRANCESCA GRANDI — BRAND JAVASCRIPT
 * Performance, Mobile UX, Cookie Consent, Smooth Scroll & Form Handlers
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Mobile Menu Drawer
    const mobileToggle = document.querySelector('.mobile-toggle');
    const mobileNav = document.querySelector('.mobile-nav');

    if (mobileToggle && mobileNav) {
        mobileToggle.addEventListener('click', () => {
            const isOpen = mobileNav.classList.contains('open');
            if (isOpen) {
                mobileNav.classList.remove('open');
                mobileToggle.setAttribute('aria-expanded', 'false');
                document.body.style.overflow = '';
            } else {
                mobileNav.classList.add('open');
                mobileToggle.setAttribute('aria-expanded', 'true');
                document.body.style.overflow = 'hidden';
            }
        });

        // Close drawer on link click
        mobileNav.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                mobileNav.classList.remove('open');
                mobileToggle.setAttribute('aria-expanded', 'false');
                document.body.style.overflow = '';
            });
        });
    }

    // 2. Smooth scroll for internal anchor links (e.g., #contatti-form)
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', (e) => {
            const targetId = anchor.getAttribute('href');
            if (!targetId || targetId === '#') return;
            const targetEl = document.querySelector(targetId);
            if (targetEl) {
                e.preventDefault();
                targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
                if (history.pushState) {
                    history.pushState(null, null, targetId);
                }
            }
        });
    });

    // 3. Cookie Consent Manager (GDPR Compliance)
    const cookieBanner = document.getElementById('cookieBanner');
    const acceptBtn = document.getElementById('acceptCookies');
    const rejectBtn = document.getElementById('rejectCookies');

    const CONSENT_KEY = 'fg_cookie_consent_v1';

    if (cookieBanner) {
        const savedConsent = localStorage.getItem(CONSENT_KEY);
        if (!savedConsent) {
            setTimeout(() => {
                cookieBanner.classList.add('show');
            }, 1000);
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

    // 4. Highlight Active Navigation Item based on current URL
    const pathname = window.location.pathname;
    const currentPath = pathname.split('/').pop() || 'index.html';
    const isBlogActive = pathname.includes('/blog') || currentPath === 'blog.html';

    document.querySelectorAll('.nav-link, .mobile-links a').forEach(link => {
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

    // 5. Contact / Chiacchierata Conoscitiva Form Handler (Web3Forms -> hello.francescagrandi@gmail.com)
    const WEB3FORMS_ENDPOINT = 'https://api.web3forms.com/submit';
    const WEB3FORMS_KEY = 'e9c6bb0c-3701-40cc-b49e-af277294e58b';
    const contactForm = document.getElementById('contactForm');
    const successBox = document.getElementById('formSuccessMessage');

    if (window.location.search.includes('inviato=true') && successBox) {
        successBox.style.display = 'block';
        if (contactForm) contactForm.style.display = 'none';
    }

    if (contactForm) {
        contactForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            if (!contactForm.reportValidity()) {
                return;
            }

            const submitBtn = document.getElementById('submitBtn') || contactForm.querySelector('button[type="submit"]');
            const originalBtnHtml = submitBtn ? submitBtn.innerHTML : 'Invia la tua richiesta';

            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span>Invio in corso...</span>';
            }

            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 12000);
            const formData = new FormData(contactForm);
            const nomeVal = (formData.get('Nome') || formData.get('Nome_e_Cognome') || '').toString().trim();
            const emailVal = (formData.get('Email') || '').toString().trim();
            const telVal = (formData.get('Telefono') || '').toString().trim();
            const mexVal = (formData.get('Messaggio') || '').toString().trim();
            const waText = encodeURIComponent(`Ciao Francesca! Mi chiamo ${nomeVal} (tel: ${telVal}, email: ${emailVal}). Vorrei prenotare una chiacchierata conoscitiva gratuita: ${mexVal}`);
            const mailBody = encodeURIComponent(`Nome: ${nomeVal}\nEmail: ${emailVal}\nTelefono: ${telVal}\n\nMessaggio:\n${mexVal}`);
            const mailtoUrl = `mailto:hello.francescagrandi@gmail.com?subject=${encodeURIComponent('Richiesta chiacchierata conoscitiva gratuita')}&body=${mailBody}`;

            const payload = {
                access_key: WEB3FORMS_KEY,
                subject: 'Richiesta chiacchierata conoscitiva gratuita — francescagrandi.it',
                from_name: 'Sito francescagrandi.it',
                replyto: emailVal,
                Nome: nomeVal,
                Email: emailVal,
                Telefono: telVal,
                Messaggio: mexVal,
                Consenso_Privacy: 'Accettato'
            };

            function showFallbackBox() {
                if (!successBox) return;
                successBox.style.display = 'block';
                successBox.style.background = '#FFF9E6';
                successBox.style.borderColor = '#E6A700';
                successBox.innerHTML = `
                    <div style="width: 44px; height: 44px; border-radius: 50%; background: #E6A700; color: #fff; display: flex; align-items: center; justify-content: center; margin: 0 auto 1rem; font-size: 1.2rem; font-weight: bold;">!</div>
                    <h3 style="color: #111; font-size: 1.2rem; font-weight: 800; margin-bottom: 0.5rem;">Problema temporaneo di connessione</h3>
                    <p style="color: #444; font-size: 0.93rem; line-height: 1.55; margin-bottom: 1.25rem;">
                        Puoi riprovare tra un attimo oppure inviarmi subito il messaggio già pronto in un clic:
                    </p>
                    <div style="display: flex; gap: 0.75rem; justify-content: center; flex-wrap: wrap;">
                        <a href="${mailtoUrl}" class="btn btn-primary btn-sm" style="width: auto;">
                            <span>Invia via Email</span>
                        </a>
                        <a href="https://wa.me/message/DOIWIZUOJGNUI1?text=${waText}" target="_blank" rel="noopener noreferrer" class="btn btn-outline btn-sm" style="width: auto;">
                            <span>Invia su WhatsApp</span>
                        </a>
                    </div>
                `;
                successBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }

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

                if (response.ok && data.success === true) {
                    if (successBox) {
                        successBox.style.display = 'block';
                        successBox.style.background = '#FFF0F6';
                        successBox.style.borderColor = 'var(--magenta)';
                        successBox.innerHTML = `
                            <div style="width: 44px; height: 44px; border-radius: 50%; background: var(--magenta); color: #fff; display: flex; align-items: center; justify-content: center; margin: 0 auto 1rem; font-size: 1.2rem; font-weight: bold;">✓</div>
                            <h3 style="color: var(--black); font-size: 1.3rem; font-weight: 800; margin-bottom: 0.5rem;">Richiesta inviata con successo!</h3>
                            <p style="color: var(--text-secondary); font-size: 0.95rem; line-height: 1.5; margin-bottom: 1.25rem;">
                                Grazie per avermi scritto. Rispondo personalmente entro 24/48 ore per fissare la nostra chiacchierata conoscitiva gratuita di 20 minuti.
                            </p>
                            <div style="padding: 1.15rem; background: #fff; border-radius: 14px; border: 1px solid var(--border-light);">
                                <p style="font-size: 0.88rem; color: var(--text-secondary); margin-bottom: 0.65rem;">
                                    Se preferisci, puoi anche anticiparmi un messaggio su WhatsApp:
                                </p>
                                <a href="https://wa.me/message/DOIWIZUOJGNUI1?text=${waText}" target="_blank" rel="noopener noreferrer" class="btn btn-outline btn-sm" style="width: auto; display: inline-flex;">
                                    <span>Scrivimi su WhatsApp</span>
                                </a>
                            </div>
                        `;
                        successBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    }
                    contactForm.reset();
                    contactForm.style.display = 'none';
                } else {
                    showFallbackBox();
                }
            } catch (err) {
                clearTimeout(timeoutId);
                showFallbackBox();
            } finally {
                if (submitBtn) {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalBtnHtml;
                }
            }
        });
    }

    // 6. Free Guide Lead Magnet Form Handler (Web3Forms -> hello.francescagrandi@gmail.com + PDF auto-download)
    const guideForm = document.getElementById('guideForm');
    const guideFormHeader = document.getElementById('guideFormHeader');
    const guideSuccessBox = document.getElementById('guideSuccessMessage');
    const guideSuccessName = document.getElementById('guideSuccessName');
    const GUIDE_PDF_URL = 'Il_coraggio_di_cambiare_.pdf';
    const GUIDE_PDF_FILENAME = 'Il_coraggio_di_cambiare_.pdf';

    function triggerPdfDownload() {
        const link = document.createElement('a');
        link.href = GUIDE_PDF_URL;
        link.setAttribute('download', GUIDE_PDF_FILENAME);
        link.style.display = 'none';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }

    if (window.location.search.includes('guida=inviata') && guideSuccessBox) {
        guideSuccessBox.style.display = 'block';
        if (guideForm) guideForm.style.display = 'none';
        if (guideFormHeader) guideFormHeader.style.display = 'none';
    }

    if (guideForm) {
        guideForm.addEventListener('submit', (e) => {
            e.preventDefault();

            // Verifica validità di Nome, Email e casella Privacy
            if (!guideForm.reportValidity()) {
                return;
            }

            const guideSubmitBtn = document.getElementById('guideSubmitBtn') || guideForm.querySelector('button[type="submit"]');
            const nomeInput = document.getElementById('guide-nome');
            const emailInput = document.getElementById('guide-email');
            const nomeUtente = nomeInput ? nomeInput.value.trim() : '';
            const emailUtente = emailInput ? emailInput.value.trim() : '';
            const formData = new FormData(guideForm);
            const origineVal = (formData.get('Origine') || 'Home — Sezione Guida Gratuita').toString();

            if (guideSubmitBtn) {
                guideSubmitBtn.disabled = true;
                guideSubmitBtn.innerHTML = '<span>Preparazione della guida...</span>';
            }

            const guidePayload = {
                access_key: WEB3FORMS_KEY,
                subject: 'Nuovo download Guida Gratuita «Il coraggio di cambiare» — francescagrandi.it',
                from_name: 'Sito francescagrandi.it',
                replyto: emailUtente,
                Nome: nomeUtente,
                Email: emailUtente,
                Guida_Scaricata: 'Il coraggio di cambiare: come smettere di vivere secondo le aspettative degli altri',
                Origine: origineVal,
                Consenso_Privacy: 'Accettato'
            };

            // 1. Invia il contatto via Web3Forms a hello.francescagrandi@gmail.com (con keepalive)
            fetch(WEB3FORMS_ENDPOINT, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(guidePayload),
                keepalive: true
            }).catch(() => {
                // Non blocca il download in caso di errori di rete lato client
            });

            // 2. Avvia subito in automatico il download del PDF (sincrono rispetto al click utente)
            triggerPdfDownload();

            // 3. Mostra il messaggio di conferma personalizzato al posto del modulo
            if (guideSuccessName) {
                guideSuccessName.textContent = nomeUtente;
            }
            if (guideSuccessBox) {
                guideSuccessBox.style.display = 'block';
                guideSuccessBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
            guideForm.reset();
            guideForm.style.display = 'none';
            if (guideFormHeader) guideFormHeader.style.display = 'none';
        });
    }
});

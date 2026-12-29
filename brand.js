/**
 * FRANCESCA GRANDI — MENTAL COACH
 * Mobile Navigation, Smooth Scroll & Garante-Compliant Cookie Consent Manager
 * - Blocco preventivo GA4 (G-VEPES2CTFW iniettato solo dopo clic su "Accetta tutti")
 * - localStorage persistente per 180 giorni (6 mesi)
 * - Chiusura "X" equivalente a rifiuto ("Solo necessari")
 * - Event delegation su [data-open-cookie-prefs] / #open-cookie-prefs + window.openCookiePreferences()
 * - Revoca completa con disabilitazione GA4 e cancellazione cookie _ga / _ga_*
 */

(function () {
    const GA_ID = 'G-VEPES2CTFW';
    const CONSENT_KEY = 'fg_cookie_consent_v2';
    const CONSENT_TTL_MS = 180 * 24 * 60 * 60 * 1000; // 180 giorni (6 mesi)
    let gaLoaded = false;

    function getBannerEl() {
        return document.getElementById('fg-privacy-notice') || document.getElementById('cookieBanner');
    }

    function readStoredConsent() {
        try {
            const raw = localStorage.getItem(CONSENT_KEY);
            if (!raw) return null;
            const parsed = JSON.parse(raw);
            if (
                !parsed ||
                (parsed.choice !== 'accepted' && parsed.choice !== 'rejected') ||
                typeof parsed.timestamp !== 'number'
            ) {
                return null;
            }
            if (Date.now() - parsed.timestamp > CONSENT_TTL_MS) {
                localStorage.removeItem(CONSENT_KEY);
                return null;
            }
            return parsed;
        } catch (e) {
            return null;
        }
    }

    function saveConsent(choice) {
        try {
            localStorage.setItem(
                CONSENT_KEY,
                JSON.stringify({
                    choice: choice,
                    timestamp: Date.now()
                })
            );
        } catch (e) {
            // Storage bloccato dal browser
        }
    }

    function deleteCookieAcrossDomains(name) {
        const hostname = window.location.hostname;
        const domainParts = hostname.split('.');
        const domains = [''];

        if (hostname) {
            domains.push(hostname);
            domains.push('.' + hostname);
        }
        if (domainParts.length >= 2) {
            const apex = domainParts.slice(-2).join('.');
            domains.push(apex);
            domains.push('.' + apex);
        }

        const expiry = 'Thu, 01 Jan 1970 00:00:00 GMT';
        domains.forEach((dom) => {
            const domainAttr = dom ? `; domain=${dom}` : '';
            document.cookie = `${name}=; expires=${expiry}; path=/${domainAttr}; SameSite=Lax`;
        });
    }

    function purgeAnalyticsCookies() {
        if (!document.cookie) return;
        const pairs = document.cookie.split(';');
        pairs.forEach((pair) => {
            const eqIdx = pair.indexOf('=');
            const rawName = (eqIdx > -1 ? pair.slice(0, eqIdx) : pair).trim();
            if (
                rawName === '_ga' ||
                rawName.startsWith('_ga_') ||
                rawName === '_gid' ||
                rawName.startsWith('_gat')
            ) {
                deleteCookieAcrossDomains(rawName);
            }
        });
    }

    function loadGoogleAnalytics() {
        window[`ga-disable-${GA_ID}`] = false;
        if (gaLoaded || document.querySelector('script[data-ga-script="true"]')) {
            if (typeof window.gtag === 'function') {
                window.gtag('consent', 'update', {
                    analytics_storage: 'granted'
                });
            }
            return;
        }

        gaLoaded = true;
        window.dataLayer = window.dataLayer || [];
        window.gtag = function gtag() {
            window.dataLayer.push(arguments);
        };

        window.gtag('js', new Date());
        window.gtag('config', GA_ID, {
            anonymize_ip: true
        });

        const script = document.createElement('script');
        script.async = true;
        script.src = `https://www.googletagmanager.com/gtag/js?id=${GA_ID}`;
        script.setAttribute('data-ga-script', 'true');
        document.head.appendChild(script);
    }

    function disableAndPurgeAnalytics() {
        window[`ga-disable-${GA_ID}`] = true;
        if (typeof window.gtag === 'function') {
            window.gtag('consent', 'update', {
                analytics_storage: 'denied',
                ad_storage: 'denied',
                ad_user_data: 'denied',
                ad_personalization: 'denied'
            });
        }
        const gaScript = document.querySelector('script[data-ga-script="true"]');
        if (gaScript && gaScript.parentNode) {
            gaScript.parentNode.removeChild(gaScript);
        }
        purgeAnalyticsCookies();
        gaLoaded = false;
    }

    function showBanner() {
        const banner = getBannerEl();
        if (!banner) return;
        banner.hidden = false;
        banner.removeAttribute('hidden');
        banner.classList.remove('hidden', 'is-hidden');
        banner.classList.add('is-open', 'show');
        banner.style.setProperty('display', 'block', 'important');
        banner.style.setProperty('z-index', '99999', 'important');
    }

    function hideBanner() {
        const banner = getBannerEl();
        if (!banner) return;
        banner.classList.remove('is-open', 'show');
        banner.style.setProperty('display', 'none', 'important');
    }

    function handleAccept() {
        saveConsent('accepted');
        loadGoogleAnalytics();
        hideBanner();
    }

    function handleReject() {
        saveConsent('rejected');
        disableAndPurgeAnalytics();
        hideBanner();
    }

    // Funzione globale per riaprire le preferenze cookie in qualsiasi momento
    window.openCookiePreferences = function openCookiePreferences() {
        showBanner();
        const banner = getBannerEl();
        if (banner) {
            const firstBtn = banner.querySelector('#acceptCookies');
            if (firstBtn) firstBtn.focus();
        }
    };

    // Event delegation globale: funziona sempre anche con caricamenti asincroni o pulsanti multipli
    document.addEventListener('click', (e) => {
        const target = e.target;
        if (!target || typeof target.closest !== 'function') return;

        if (target.closest('[data-open-cookie-prefs], [data-open-cookie-preferences], #open-cookie-prefs')) {
            e.preventDefault();
            window.openCookiePreferences();
            return;
        }
        if (target.closest('#acceptCookies')) {
            e.preventDefault();
            handleAccept();
            return;
        }
        if (target.closest('#rejectCookies') || target.closest('#closeCookies')) {
            e.preventDefault();
            handleReject();
            return;
        }
    });

    document.addEventListener('DOMContentLoaded', () => {
        // 1. Dynamic Copyright Year
        const currentYear = String(new Date().getFullYear());
        document.querySelectorAll('.js-current-year').forEach((el) => {
            el.textContent = currentYear;
        });

        // 2. Mobile Menu Drawer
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

        // 3. Active Navigation Highlight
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

        // 4. Smooth scroll for internal anchor links
        document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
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

        // 5. Stripe / Skool CTA Click Tracking (solo se GA4 è stato autorizzato)
        document.querySelectorAll('[data-stripe-offer]').forEach((link) => {
            link.addEventListener('click', () => {
                const offerName = link.getAttribute('data-stripe-offer');
                if (gaLoaded && typeof window.gtag === 'function') {
                    window.gtag('event', 'begin_checkout', {
                        item_name: offerName
                    });
                }
            });
        });

        // 6. Inizializzazione stato consenso cookie
        const stored = readStoredConsent();
        if (stored && stored.choice === 'accepted') {
            loadGoogleAnalytics();
            hideBanner();
        } else if (stored && stored.choice === 'rejected') {
            window[`ga-disable-${GA_ID}`] = true;
            purgeAnalyticsCookies();
            hideBanner();
        } else {
            window[`ga-disable-${GA_ID}`] = true;
            showBanner();
        }
    });
})();

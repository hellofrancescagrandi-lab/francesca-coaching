/**
 * FRANCESCA GRANDI — MENTAL COACH
 * Mobile Navigation, Smooth Scroll, Cookie Banner (per-visit bottom-right),
 * Dynamic Copyright Year & Stripe CTA Analytics
 */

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

    // 5. Stripe CTA Click Tracking (GA4)
    document.querySelectorAll('[data-stripe-offer]').forEach((link) => {
        link.addEventListener('click', () => {
            const offerName = link.getAttribute('data-stripe-offer');
            if (typeof window.gtag === 'function') {
                window.gtag('event', 'begin_checkout', {
                    item_name: offerName
                });
            }
        });
    });

    // 6. Cookie Consent Banner (appare in basso a destra ad ogni nuovo atterraggio sul sito)
    const cookieBanner = document.getElementById('cookieBanner');
    const acceptBtn = document.getElementById('acceptCookies');
    const rejectBtn = document.getElementById('rejectCookies');
    const SESSION_CONSENT_KEY = 'fg_cookie_consent_session';

    function applyConsent(choice) {
        if (typeof window.gtag === 'function') {
            window.gtag('consent', 'update', {
                analytics_storage: choice === 'accepted' ? 'granted' : 'denied'
            });
        }
    }

    if (cookieBanner) {
        const sessionChoice = sessionStorage.getItem(SESSION_CONSENT_KEY);
        if (!sessionChoice) {
            cookieBanner.classList.add('show');
        } else {
            applyConsent(sessionChoice);
        }

        if (acceptBtn) {
            acceptBtn.addEventListener('click', () => {
                sessionStorage.setItem(SESSION_CONSENT_KEY, 'accepted');
                applyConsent('accepted');
                cookieBanner.classList.remove('show');
            });
        }

        if (rejectBtn) {
            rejectBtn.addEventListener('click', () => {
                sessionStorage.setItem(SESSION_CONSENT_KEY, 'rejected');
                applyConsent('rejected');
                cookieBanner.classList.remove('show');
            });
        }
    }
});

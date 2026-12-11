import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useCallback, useEffect, useRef, useState } from 'react';
import { useLanguage } from '../../context/LanguageContext.js';

const CACHE_KEY = 'post-gallery-v3';
const CACHE_MS = 10 * 60 * 1000;
const T = {
    title: { ar: 'برامجنا وأنشطتنا', en: 'Our programs and activities' },
    loading: { ar: 'جاري التحميل...', en: 'Loading...' },
    error: { ar: 'تعذّر تحميل الصور الآن. حاول مرة أخرى لاحقًا.', en: 'The images could not load right now. Please try again later.' },
    prev: { ar: 'السابق', en: 'Previous' },
    next: { ar: 'التالي', en: 'Next' },
    zoom: { ar: 'تكبير الصورة', en: 'Zoom the image' },
    closeZoom: { ar: 'إغلاق التكبير', en: 'Close the zoom' },
    facebook: { ar: 'فيسبوك', en: 'Facebook' },
    linkedin: { ar: 'لينكدإن', en: 'LinkedIn' },
    openOn: { ar: 'افتح المنشور على', en: 'Open the post on' },
    of: { ar: 'من', en: 'of' },
};
// Each page load starts on a random image, so a refresh shows a different one.
const randomStart = (n) => {
    var _a;
    if (n < 2)
        return 0;
    let last = -1;
    try {
        last = Number((_a = localStorage.getItem('post-gallery-start')) !== null && _a !== void 0 ? _a : -1);
    }
    catch {
        /* storage blocked */
    }
    let i = Math.floor(Math.random() * n);
    if (i === last)
        i = (i + 1 + Math.floor(Math.random() * (n - 1))) % n; // never the same as last time
    try {
        localStorage.setItem('post-gallery-start', String(i));
    }
    catch {
        /* storage blocked */
    }
    return i;
};
// Smaller, compressed copies for the carousel; the zoom shows the original file.
const thumb = (url, w) => `https://wsrv.nl/?url=${encodeURIComponent(url.replace(/^https?:\/\//, ''))}&w=${w}&output=webp&q=80`;
const formatDate = (iso, language) => {
    const d = new Date(`${iso}T12:00:00`);
    if (Number.isNaN(d.getTime()))
        return iso;
    return d.toLocaleDateString(language === 'ar' ? 'ar-EG' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
};
const PlatformIcon = ({ platform }) => platform === 'facebook' ? (_jsx("svg", { viewBox: "0 0 24 24", "aria-hidden": "true", children: _jsx("path", { d: "M14 8h3V4h-3c-2.8 0-5 2.2-5 5v2H7v4h2v9h4v-9h3l1-4h-4V9c0-.6.4-1 1-1z" }) })) : (_jsx("svg", { viewBox: "0 0 24 24", "aria-hidden": "true", children: _jsx("path", { d: "M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.2c0-1.3 0-2.9-1.8-2.9s-2 1.4-2 2.8V21h-4z" }) }));
// A small slice of the previous or next image at the carousel's edge, so it reads as scrollable.
const Peek = ({ post, side, onClick }) => (_jsx("button", { type: "button", className: `pg-peek pg-peek--${side}`, onClick: onClick, tabIndex: -1, "aria-hidden": "true", children: _jsx("img", { src: thumb(post.image, 480), alt: "", loading: "lazy", decoding: "async" }) }));
const Arrow = ({ dir }) => (_jsx("svg", { viewBox: "0 0 24 24", "aria-hidden": "true", children: _jsx("path", { d: dir === 'left' ? 'M15 5l-7 7 7 7' : 'M9 5l7 7-7 7', fill: "none", stroke: "currentColor", strokeWidth: "2.4", strokeLinecap: "round", strokeLinejoin: "round" }) }));
const SlideImage = ({ post, alt, eager }) => {
    const [useOriginal, setUseOriginal] = useState(false);
    return useOriginal ? (_jsx("img", { src: post.image, alt: alt, decoding: "async", width: 1080, height: 1350 })) : (_jsx("img", { src: thumb(post.image, 720), srcSet: `${thumb(post.image, 480)} 480w, ${thumb(post.image, 720)} 720w, ${thumb(post.image, 1080)} 1080w`, sizes: "(max-width: 480px) 84vw, 380px", alt: alt, loading: eager ? 'eager' : 'lazy', decoding: "async", width: 1080, height: 1350, onError: () => setUseOriginal(true) }));
};
const PostGallery = ({ fullPage = false }) => {
    const { language } = useLanguage();
    const rtl = language === 'ar';
    const [posts, setPosts] = useState([]);
    const [status, setStatus] = useState('loading');
    const [index, setIndex] = useState(0);
    const [zoomed, setZoomed] = useState(false);
    const touchX = useRef(null);
    const zoomRef = useRef(null);
    const t = (k) => T[k][language];
    useEffect(() => {
        let cancelled = false;
        try {
            const cached = JSON.parse(sessionStorage.getItem(CACHE_KEY) || 'null');
            if (cached && Date.now() - cached.at < CACHE_MS) {
                setPosts(cached.items);
                setIndex(randomStart(cached.items.length));
                setStatus('ready');
                return;
            }
        }
        catch {
            /* ignore a bad cache entry */
        }
        fetch('/api/post-gallery')
            .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
            .then((data) => {
            if (cancelled)
                return;
            const items = Array.isArray(data.items) ? data.items : [];
            setPosts(items);
            setIndex(randomStart(items.length));
            setStatus('ready');
            try {
                sessionStorage.setItem(CACHE_KEY, JSON.stringify({ at: Date.now(), items }));
            }
            catch {
                /* storage full or blocked */
            }
        })
            .catch(() => !cancelled && setStatus('error'));
        return () => {
            cancelled = true;
        };
    }, []);
    const count = posts.length;
    // dir is in reading order: +1 = next post, -1 = previous post.
    const go = useCallback((dir) => setIndex((i) => (count ? (i + dir + count) % count : 0)), [count]);
    // Screen-side helpers: in Arabic the next post is to the left.
    // Which side the new image slides in from, so the move reads as a scroll.
    const [slideFrom, setSlideFrom] = useState(null);
    const goLeft = useCallback(() => { setSlideFrom('left'); go(rtl ? 1 : -1); }, [go, rtl]);
    const goRight = useCallback(() => { setSlideFrom('right'); go(rtl ? -1 : 1); }, [go, rtl]);
    const goTo = (i) => {
        if (i === index)
            return;
        const forward = i > index; // later in the list: on the right in English, on the left in Arabic
        setSlideFrom(forward !== rtl ? 'right' : 'left');
        setIndex(i);
    };
    // Zoom: Escape closes, arrows still move, page scroll is locked while open.
    useEffect(() => {
        var _a;
        if (!zoomed)
            return;
        const onKey = (e) => {
            if (e.key === 'Escape')
                setZoomed(false);
            if (e.key === 'ArrowLeft')
                goLeft();
            if (e.key === 'ArrowRight')
                goRight();
        };
        document.addEventListener('keydown', onKey);
        const prev = document.body.style.overflow;
        document.body.style.overflow = 'hidden';
        (_a = zoomRef.current) === null || _a === void 0 ? void 0 : _a.focus();
        return () => {
            document.removeEventListener('keydown', onKey);
            document.body.style.overflow = prev;
        };
    }, [zoomed, goLeft, goRight]);
    // Preload the neighbours so moving feels instant.
    useEffect(() => {
        if (count < 2)
            return;
        [index + 1, index - 1].forEach((i) => {
            const p = posts[(i + count) % count];
            const img = new Image();
            img.src = thumb(p.image, 720);
        });
    }, [index, count, posts]);
    const onKeyDown = (e) => {
        if (e.key === 'ArrowLeft') {
            e.preventDefault();
            goLeft();
        }
        if (e.key === 'ArrowRight') {
            e.preventDefault();
            goRight();
        }
    };
    const onTouchStart = (e) => { touchX.current = e.touches[0].clientX; };
    const onTouchEnd = (e) => {
        if (touchX.current === null)
            return;
        const dx = e.changedTouches[0].clientX - touchX.current;
        touchX.current = null;
        if (Math.abs(dx) < 40)
            return;
        if (dx < 0)
            goRight();
        else
            goLeft(); // finger moves left: show what is on the right
    };
    const post = posts[index];
    // The slides beside the current one, by screen side (in Arabic the next slide is on the left).
    const at = (step) => posts[(index + step + count) % count];
    const leftPost = count > 2 || (count === 2 && rtl) ? at(rtl ? 1 : -1) : null;
    const rightPost = count > 2 || (count === 2 && !rtl) ? at(rtl ? -1 : 1) : null;
    const Heading = fullPage ? 'h1' : 'h2';
    return (_jsxs("section", { id: "post-gallery", className: `post-gallery${fullPage ? ' post-gallery--page' : ''}`, dir: rtl ? 'rtl' : 'ltr', children: [_jsxs("div", { className: "post-gallery__inner", children: [_jsx(Heading, { className: "post-gallery__title", children: t('title') }), status === 'loading' && (_jsx("div", { className: "pg-stage", "aria-busy": "true", children: _jsx("div", { className: "pg-card pg-card--skeleton", children: _jsx("span", { className: "sr-only", children: t('loading') }) }) })), status === 'error' && _jsx("p", { className: "post-gallery__note", children: t('error') }), status === 'ready' && post && (_jsxs("div", { className: "pg-stage", role: "region", "aria-roledescription": "carousel", "aria-label": t('title'), tabIndex: 0, onKeyDown: onKeyDown, onTouchStart: onTouchStart, onTouchEnd: onTouchEnd, children: [count > 1 && (_jsx("button", { type: "button", className: "pg-arrow pg-arrow--left", onClick: goLeft, "aria-label": rtl ? t('next') : t('prev'), children: _jsx(Arrow, { dir: "left" }) })), leftPost && _jsx(Peek, { post: leftPost, side: "left", onClick: goLeft }, leftPost.key), _jsxs("figure", { className: `pg-card${slideFrom ? ` pg-card--from-${slideFrom}` : ''}`, "aria-roledescription": "slide", "aria-label": `${index + 1} ${t('of')} ${count}`, children: [_jsxs("div", { className: "pg-card__frame", children: [_jsx("button", { type: "button", className: "pg-card__media", onClick: () => setZoomed(true), "aria-label": `${t('zoom')}: ${post.title[language]}`, children: _jsx(SlideImage, { post: post, alt: post.title[language], eager: true }) }), _jsx("span", { className: "pg-badges", children: post.platforms.map((p) => {
                                                    const href = post.links && post.links[p];
                                                    return href ? (_jsx("a", { className: `pg-badge pg-badge--${p} pg-badge--link`, href: href, target: "_blank", rel: "noopener noreferrer", title: `${t('openOn')} ${t(p)}`, "aria-label": `${t('openOn')} ${t(p)}`, onClick: (e) => e.stopPropagation(), children: _jsx(PlatformIcon, { platform: p }) }, p)) : (_jsx("span", { className: `pg-badge pg-badge--${p}`, title: t(p), "aria-label": t(p), role: "img", children: _jsx(PlatformIcon, { platform: p }) }, p));
                                                }) })] }), _jsxs("figcaption", { className: "pg-card__caption", children: [_jsx("span", { className: "pg-card__title", children: post.title[language] }), _jsx("time", { dateTime: post.date, children: formatDate(post.date, language) })] })] }, post.key), rightPost && _jsx(Peek, { post: rightPost, side: "right", onClick: goRight }, rightPost.key), count > 1 && (_jsx("button", { type: "button", className: "pg-arrow pg-arrow--right", onClick: goRight, "aria-label": rtl ? t('prev') : t('next'), children: _jsx(Arrow, { dir: "right" }) }))] })), status === 'ready' && count > 1 && (_jsx("div", { className: "pg-dots", "aria-hidden": "true", children: posts.map((p, i) => (_jsx("span", { className: `pg-dot${i === index ? ' is-active' : ''}`, onClick: () => goTo(i) }, p.key))) }))] }), zoomed && post && (_jsxs("div", { className: "pg-zoom", ref: zoomRef, role: "dialog", "aria-modal": "true", "aria-label": post.title[language], tabIndex: -1, onClick: () => setZoomed(false), onTouchStart: onTouchStart, onTouchEnd: onTouchEnd, children: [_jsx("img", { src: post.image, alt: post.title[language] }), _jsx("span", { className: "sr-only", children: t('closeZoom') })] }))] }));
};
export default PostGallery;

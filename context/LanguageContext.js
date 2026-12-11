const lang = (new URLSearchParams(window.location.search).get('lang') || 'ar');
export const useLanguage = () => ({ language: lang });

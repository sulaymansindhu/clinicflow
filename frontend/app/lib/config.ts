export const CLINIC_SLUG = typeof window==='undefined'? 'demo' : (localStorage.getItem('clinic_slug') || 'demo');
export const API_URL = 'http://localhost:8000';

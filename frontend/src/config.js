// Dev: use relative `/api` with package.json `"proxy": "http://127.0.0.1:8000"` so requests hit Django and avoid CORS/host mismatch.
// Prod: set REACT_APP_API_URL=https://your-backend.example.com (no trailing slash).
const envBase = (process.env.REACT_APP_API_URL || '').replace(/\/$/, '');
export const API_BASE = envBase ? `${envBase}/api` : '/api';

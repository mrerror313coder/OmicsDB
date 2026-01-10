# Frontend — ADBMS

Local dev

```bash
cd frontend
npm install
npm run dev
```

Build for production

```bash
cd frontend
npm run build
```

Environment

Create `.env` from `.env.example` to set `VITE_API_URL` if you want to override the API base URL (default in dev uses proxy to `http://localhost:8000`).

CI / Deploy

- The frontend is built in CI. Deploy using your preferred static hosting provider (Netlify, Vercel, or any static host).

# 🌙 DreamSeed - Piattaforma di Incubazione Onirica

Una piattaforma avanzata che genera esperienze audio-visive immersive basate su neuroscienze del sonno per facilitare l'incubazione di sogni specifici.

## 🧠 Fondamenti Scientifici

DreamSeed si basa su principi neuroscientifici validati:

- **Fase Ipnagogica**: targeting della transizione veglia-sonno
- **Frequenze Binaurali**: sincronizzazione onde cerebrali (Theta 4-8Hz, Alpha 8-13Hz)
- **Incubazione Onirica**: tecniche di priming semantico e visivo
- **Ritmo Circadiano**: adattamento agli stati fisiologici

## 🎯 Architettura dell'Esperienza (4 Fasi)

```
1. DECOMPRESSIONE (30-60s)
   └─ Riduzione stimoli → Alpha 10-12Hz

2. IMMERSIONE (60-120s)
   └─ Tema onirico → Alpha→Theta

3. AMPLIFICAZIONE (60-90s)
   └─ Massima intensità → Theta 4-6Hz

4. DISSOLUZIONE (30-60s)
   └─ Fade-out completo → Sonno
```

## 📊 Categorie Oniriche Supportate

| Categoria | Frequenza | Colori | BPM | Elementi |
|-----------|-----------|--------|-----|----------|
| Volo | 5-7 Hz | Azzurro, Bianco | 45-50 | Nuvole, altezza |
| Amore | 6-8 Hz | Rosa, Oro | 50-60 | Calore, intimità |
| Avventura | 7-10 Hz | Verde, Giallo | 55-65 | Sentieri, scoperta |
| Cosmico | 4-6 Hz | Viola, Nero | 40-45 | Stelle, infinito |
| Natura | 8-10 Hz | Verde, Blu | 55-60 | Acqua, armonia |
| Potere | 10-12 Hz | Rosso, Oro | 60-65 | Fuoco, luce |
| Erotico | 5-8 Hz | Rosso scuro, Viola | 50-55 | Tensione, intimità |

## 🏗 Stack Tecnologico

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL + Redis
- **AI**: Claude API / OpenAI (analisi semantica + generazione)
- **Audio**: Generazione procedurale + sintesi binaurale
- **Storage**: S3-compatible per media

### Frontend
- **Framework**: React 18 + TypeScript
- **3D/WebGL**: Three.js + React Three Fiber
- **Audio**: Web Audio API + Tone.js
- **Animazioni**: Framer Motion + GSAP
- **State**: Zustand + React Query

### Servizi
- **Pagamenti**: Stripe
- **CDN**: CloudFlare
- **Monitoring**: Sentry + Custom analytics

## 🚀 Quick Start

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Database
```bash
docker-compose up -d postgres redis
cd backend
alembic upgrade head
```

## 📁 Struttura Progetto

```
dreamseed/
├── backend/
│   ├── app/
│   │   ├── api/          # Endpoints REST
│   │   ├── core/         # Config, security
│   │   ├── models/       # SQLAlchemy models
│   │   ├── services/     # Business logic
│   │   │   ├── dream_analyzer.py      # Analisi semantica prompt
│   │   │   ├── visual_generator.py    # Generazione parametri visivi
│   │   │   ├── audio_generator.py     # Generazione audio binaurale
│   │   │   └── experience_composer.py # Orchestrazione 4 fasi
│   │   └── utils/        # Helper functions
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page routes
│   │   ├── services/     # API clients
│   │   └── utils/
│   └── public/
├── docs/                 # Documentazione tecnica
└── scripts/              # Utility scripts
```

## 🔐 Variabili d'Ambiente

Crea `.env` nella root di backend:

```env
DATABASE_URL=postgresql://user:password@localhost/dreamseed
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key-here
STRIPE_API_KEY=sk_test_...
CLAUDE_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
S3_BUCKET=dreamseed-media
```

## 🎨 Funzionalità Core

### v1.0 (MVP)
- ✅ Generazione esperienze oniriche base (7 categorie)
- ✅ Sistema 4 fasi scientifiche
- ✅ Audio binaurale procedurale
- ✅ Visualizzazioni WebGL
- ✅ Autenticazione + Pagamenti Stripe
- ✅ Dream Journal integrato

### v1.1 (Planned)
- 🔄 Pattern analysis AI sui sogni registrati
- 🔄 Integrazione sleep tracking (wearables)
- 🔄 Lucid dreaming mode
- 🔄 Community anonima
- 🔄 Personalizzazione avanzata

## 📚 Documentazione

- [Architettura Tecnica](./docs/architecture.md)
- [API Reference](./docs/api.md)
- [Scienza del Sonno](./docs/sleep-science.md)
- [Guida Deployment](./docs/deployment.md)

## 🔬 Ricerca e Basi Scientifiche

Il sistema si basa su:
- Studi sulla fase ipnagogica (Mavromatis, 1987)
- Tecniche di incubazione onirica (Barrett, 2001)
- Effetti frequenze binaurali (Oster, 1973; Wahbeh et al., 2007)
- Neuroscienze del sonno REM (Hobson & McCarley, 1977)

## ⚠️ Disclaimer

DreamSeed è uno strumento creativo e di benessere. **Non è un dispositivo medico** e non deve essere usato per:
- Diagnosi o trattamento di disturbi del sonno
- Sostituzione di terapie mediche
- Pazienti con epilessia (stimoli visivi)

## 📄 Licenza

MIT License - vedi LICENSE file

## 👥 Contributi

Contributi benvenuti! Vedi CONTRIBUTING.md

---

**Status**: 🚧 In sviluppo attivo
**Versione**: 0.1.0-alpha
**Ultimo aggiornamento**: 2025-11-16

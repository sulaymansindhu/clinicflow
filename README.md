
# ClinicFlow AI – v6 (Everything)
Next.js 14 + Tailwind frontend, FastAPI backend (SQLite), optional OpenAI, WebSockets, **multi-clinic**, **API key auth**, **PMS export stubs (Best Practice & Medical Director)**, **HotDoc & Heidi check-in webhooks**, and simulator page.

## Run
### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optionally set OPENAI_API_KEY
uvicorn app.main:app --reload --port 8000
# (init a demo clinic)
curl -X POST http://localhost:8000/api/admin/bootstrap
```
### Frontend
```bash
cd frontend
npm install
npm run dev
# http://localhost:3000
```

## Features
- Patient **form intake** + **chatbot intake**
- **Risk triage** (red/amber/green) + **live updates** via WebSockets
- **Multi-clinic** (use `clinic_slug`, defaults to `demo`)
- **API key auth** (use Clinic.api_key; default demo key: `demo-key`)
- GP dashboard: **Bring In / Send to Nurse / Mark Done**, **Copy SOAP**, **Export to Best Practice / Medical Director** (JSON stubs)
- **Integrations**: HotDoc/Heidi **webhooks** (simulate on `/integrations` page)
- Optional **OpenAI** for summaries/chat (stub fallback)
```json
POST /api/intake/submit
POST /api/chat/message
POST /api/chat/finalise
GET  /api/dashboard/waiting?clinic=demo
POST /api/dashboard/session/{id}/status
GET  /api/dashboard/session/{id}/summary
GET  /api/export/bestpractice/{id}
GET  /api/export/medicaldirector/{id}
POST /api/integrations/hotdoc/checkin
POST /api/integrations/heidi/checkin
WS   /ws/updates
```

## Notes
- This is an MVP; for production add: auth (OIDC), audit trails, PHI encryption at rest, consent flows, full PMS vendor certification.

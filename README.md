<div align="center">

# 🎓 V-GPT

### *The Offline AI Chatbot for College Campuses*

Ask questions in plain English. Get instant, accurate answers — **100% offline**, powered by semantic search and local LLMs.

<br/>

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Search-FF6F00?style=for-the-badge)](https://www.trychroma.com/)
[![Ollama](https://img.shields.io/badge/Ollama-Mistral_7B-4B275F?style=for-the-badge)](https://ollama.ai/)

![Status](https://img.shields.io/badge/status-Phase_1_Complete-success?style=flat-square)
![Offline](https://img.shields.io/badge/works-100%25_offline-blue?style=flat-square)
![License](https://img.shields.io/badge/license-Educational-lightgrey?style=flat-square)

</div>

---

## 📖 Overview

**V-GPT** is a fully offline AI chatbot built for college students to get instant answers to repetitive academic and administrative questions — *"What is the attendance requirement?"*, *"How do I submit a medical certificate?"*, *"What are the exam eligibility criteria?"*

Instead of matching keywords, V-GPT understands the **meaning** of a question using sentence embeddings and semantic search, then optionally rephrases the answer with a local LLM for a natural, conversational tone. No internet, no external APIs, no data leaving your machine.

> 💡 Built for campuses that want a smart help-desk assistant without the cloud costs, API keys, or privacy concerns.

---

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 🧑‍🎓 For Students
- 💬 **Natural-language Q&A** — ask anything, conversationally
- 🎯 **Department-aware** — answers scoped to your branch
- ⚡ **Instant responses** — typically under 2 seconds
- 👍👎 **Feedback system** — rate every answer
- 📊 **Confidence scores** — see how sure the bot is
- 🎨 **Modern chat UI** — clean, responsive, animated

</td>
<td width="50%" valign="top">

### 🛠️ For Administrators
- 📈 **Analytics dashboard** — trends, metrics & charts
- 📝 **Q&A management** — add / edit / delete knowledge
- 🔍 **Duplicate detection** — semantic, not just text
- 🚩 **Review unanswered** — find knowledge gaps
- 📋 **Feedback review** — see what's not working
- 🔄 **Rebuild embeddings** — one click re-index

</td>
</tr>
</table>

---

## 🏗️ Architecture

```
        ┌──────────────┐        HTTP / REST        ┌──────────────┐
        │   ⚛️ React    │ ────────────────────────▶ │   🐍 Flask    │
        │   Frontend   │                            │   Backend    │
        │  :3000       │ ◀──────────────────────── │  :5000       │
        └──────────────┘          JSON              └──────┬───────┘
                                                           │
                          ┌────────────────┬───────────────┼────────────────┐
                          ▼                ▼               ▼                 ▼
                   ┌────────────┐   ┌────────────┐  ┌────────────┐   ┌────────────┐
                   │ 🗃️ SQLite   │   │ 🧠 ChromaDB │  │ 🔤 MiniLM   │   │ 🤖 Ollama   │
                   │ Users /    │   │ Vector     │  │ Embeddings │   │ Mistral 7B │
                   │ Q&A / Logs │   │ Store      │  │ Model      │   │ (optional) │
                   └────────────┘   └────────────┘  └────────────┘   └────────────┘
```

| Layer | Technology | Role |
|-------|-----------|------|
| 🎨 Frontend | **React 18** + React Router 6 | Chat & admin UI |
| 📊 Charts | **Recharts** | Analytics visualization |
| 🌐 API | **Flask 3.0** + Flask-CORS | REST backend |
| 🗃️ Database | **SQLite** | Users, Q&A, query logs, analytics |
| 🧠 Vectors | **ChromaDB** | Persistent semantic search |
| 🔤 Embeddings | **all-MiniLM-L6-v2** | Sentence → vector |
| 🔐 Auth | **PyJWT** | Token-based sessions |
| 🤖 LLM *(optional)* | **Ollama + Mistral 7B** | Answer rephrasing |

---

## 📋 Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| 🐍 Python | `3.8+` | Backend & embeddings |
| 🟢 Node.js | `16+` | Frontend |
| 🤖 Ollama | *latest* | **Optional** — for conversational rephrasing |

---

## 🚀 Quick Start

### 1️⃣ Get the code
```bash
git clone https://github.com/i-sonu/v-gpt.git
cd v-gpt
```

### 2️⃣ Backend setup
```bash
pip install -r requirements.txt
# SQLite + ChromaDB initialize automatically on first run
```

### 3️⃣ Frontend setup
```bash
cd frontend
npm install
```

### 4️⃣ *(Optional)* Enable LLM rephrasing
```bash
# Install Ollama from https://ollama.ai, then:
ollama pull mistral
```
> ⏭️ Skip this and everything still works — answers are simply returned as-is.

---

## ▶️ Running the App

<table>
<tr><th>🐍 Backend</th><th>⚛️ Frontend</th></tr>
<tr>
<td>

```bash
cd backend
python app.py
# → http://localhost:5000
```

</td>
<td>

```bash
cd frontend
npm start
# → http://localhost:3000
```

</td>
</tr>
</table>

> 🪟 **Windows shortcut:** run `setup.bat` once, then launch with `start-backend.bat` and `start-frontend.bat`.

---

## 🔐 Default Login

| Role | Email | Password |
|------|-------|----------|
| 🛠️ **Admin** | `admin@vgpt.local` | `admin123` |
| 🧑‍🎓 **Student** | *register a new account* | *min 6 characters* |

> ⚠️ Change the admin credentials and `SECRET_KEY` before any real deployment.

---

## 📁 Project Structure

```
V-GPT/
├── 🐍 backend/
│   ├── app.py                  # Flask entry point
│   ├── config.py               # Settings & thresholds
│   ├── models.py               # SQLite models + CRUD
│   ├── auth.py                 # JWT auth & RBAC
│   ├── embeddings.py           # ChromaDB + sentence-transformers
│   ├── utils.py                # Ollama integration
│   ├── import_qa_from_excel.py # Bulk-load Q&A from .xlsx
│   └── routes/
│       ├── student.py          # Student endpoints
│       └── admin.py            # Admin endpoints
├── ⚛️ frontend/
│   ├── public/
│   └── src/
│       ├── App.js              # Routing + protected routes
│       ├── context/            # Auth context
│       ├── utils/api.js        # Axios API client
│       └── pages/              # Login / Register / Chat / Dashboard
├── 📂 data/                    # Auto-created: sqlite / chroma / logs
├── 📊 faq vgpt.xlsx            # Sample FAQ knowledge base
├── 📄 requirements.txt
└── 📘 README.md
```

---

## ⚙️ Configuration

Tune behaviour in `backend/config.py`:

```python
SIMILARITY_THRESHOLD = 0.80   # 🎯 min confidence to return an answer
DUPLICATE_THRESHOLD  = 0.90   # 🔍 similarity to flag a duplicate Q&A
OLLAMA_ENABLED       = True   # 🤖 toggle LLM rephrasing
RESPONSE_TIME_TARGET = 2.0    # ⏱️ target seconds per response
```

---

## 🎯 How It Works

```
   Student question
         │
         ▼
   🔤 Embed question  ──▶  🧠 Search ChromaDB (cosine similarity)
         │
         ▼
   confidence ≥ 0.80 ? ──── no ──▶  🚩 Log as "unanswered" for admin review
         │ yes
         ▼
   🤖 Rephrase via Ollama (if enabled)
         │
         ▼
   💬 Return answer + confidence + 👍/👎 feedback
```

---

## 📊 Performance Targets

| Metric | Target | 
|--------|--------|
| 🎯 Match accuracy | ≥ 85% (≥ 0.80 confidence) |
| 👍 Helpfulness rate | ≥ 80% |
| ⏱️ Response time | ≤ 2 seconds |
| 🛡️ Reliability | 0 crashes / 1000 queries |
| 🧑‍💼 Admin efficiency | ≤ 2 min per unresolved query |

---

## 🔧 Troubleshooting

<details>
<summary><b>🐍 Backend issues</b></summary>

- **Module not found** → `pip install -r requirements.txt --upgrade`
- **Database errors** → delete `data/sqlite/` and restart (it's recreated)
- **ChromaDB errors** → delete `data/chroma/` and restart, then rebuild embeddings
</details>

<details>
<summary><b>⚛️ Frontend issues</b></summary>

- **Dependencies fail** → `rm -rf node_modules package-lock.json && npm install`
- **CORS errors** → ensure backend runs on port 5000 and Flask-CORS is installed
</details>

<details>
<summary><b>🤖 Ollama issues</b></summary>

- **Connection refused** → make sure Ollama is running (`ollama serve`)
- **Model missing** → `ollama list` then `ollama pull mistral`
- **Don't need it?** → set `OLLAMA_ENABLED = False` in `config.py`
</details>

---

## 🗺️ Roadmap

- [x] **Phase 1** — Offline web app, chat, admin dashboard, semantic search, analytics ✅
- [ ] **Phase 2** — WhatsApp/Gmail faculty submissions, multi-department sync
- [ ] **Phase 3** — Cloud hosting, multi-language, mobile app
- [ ] **Phase 4** — Auto-retraining from queries, advanced answer generation

---

## 🛡️ Security Notes

For production use, be sure to:
- 🔑 Change `SECRET_KEY` and default admin credentials
- 🔒 Serve over HTTPS
- 🚦 Add rate limiting and input sanitization
- 🔐 Upgrade password hashing (SHA-256 → bcrypt)
- 📜 Enable proper logging & monitoring

---

<div align="center">

### 🎓 Built with ❤️ for college students and faculty

**Fully offline • Privacy-first • Production-ready**

⭐ *Star this repo if it helped you!*

</div>

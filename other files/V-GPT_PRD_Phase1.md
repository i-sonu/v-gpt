# Product Requirements Document (PRD): V-GPT

## 1. Product Overview
V-GPT is a locally running AI chatbot designed for college students to instantly answer repetitive academic and administrative queries (e.g., attendance rules, medical certificate submission, exam eligibility).
The system eliminates repetitive faculty workload by storing verified Q&A pairs submitted once by teachers or HODs (through an admin) and reusing them to respond automatically to students’ natural-language questions.

### 1.2 Vision
Reduce repetitive communication between faculty and students by creating a self-service chatbot that:
- Gives instant, accurate, and department-specific answers.
- Runs fully offline for reliability and privacy.
- Learns continuously as admins add new verified data.

## 2. Stakeholders and Users
| Role | Description | Access |
|------|--------------|--------|
| Students | End-users who ask questions to V-GPT. | Access only to chatbot interface. |
| Faculty / HODs | Information providers who send Q&A data externally to admin (WhatsApp, Gmail, etc. not part of app). | No direct access to V-GPT system. |
| Admin | From the college’s technical department. Adds, updates, and manages all Q&A pairs and reviews student feedback. | Full dashboard access. |

## 3. Scope of Phase 1

### 3.1 In Scope
- Local web application with two interfaces: /chat and /admin.
- Offline backend (Flask) + React frontend.
- Admin-managed Q&A with embeddings and ChromaDB search.
- Optional rephrasing with Mistral via Ollama.
- Student registration/login and department tagging.
- Persistent data, offline operation, feedback logs, and analytics.

### 3.2 Out of Scope
| # | Excluded Feature | Reason |
|---|------------------|--------|
| 1 | WhatsApp / Gmail integration | Manual data flow only for now. |
| 2 | Campus portal / 3rd-party integrations | Deferred. |
| 3 | Online hosting or APIs | Fully local MVP. |
| 4 | Faculty-side web interface | Faculty → admin communication outside app. |
| 5 | Auto retraining or continuous learning | Manual updates only. |
| 6 | Advanced LLM reasoning or fact generation | Mistral only rephrases. |
| 7 | Performance scaling / optimization | Not relevant for local MVP. |
| 8 | UI themes / multi-language / accessibility | Deferred until stable baseline. |

## 4. System Architecture
| Layer | Technology | Purpose |
|--------|-------------|----------|
| Frontend | HTML + React | Chat UI and Admin dashboard |
| Backend | Flask (Python) | API endpoints, logic, embedding, and search |
| Database | SQLite | Structured data: Q&A text, metadata, user info, analytics |
| Vector DB | ChromaDB | Stores embeddings for semantic similarity search |
| Embedding Model | sentence-transformers/all-MiniLM-L6-v2 | Converts questions into embeddings |
| Rephraser | Ollama + Mistral 7B | Locally reformats answers conversationally |
| Environment | Local execution, fully offline | No external APIs or network dependencies |

## 5. Functional Requirements

### 5.1 Student Flow
1. **Registration/Login**
   - New users register with email, password, and department.
   - Existing users log in using stored credentials.
2. **Chat Interface**
   - Input: student types question and hits “Ask.”
   - Backend generates embeddings and queries ChromaDB.
   - If similarity ≥ 0.80 → return canonical answer; else → fallback message.
   - Logs stored with session ID, timestamp, question, match ID, and confidence.
3. **Feedback Logging**
   - “Helpful” / “Not Helpful” feedback recorded for analytics.

### 5.2 Admin Flow
- **Login:** /admin/login (email + password)
- **Dashboard:** Summary metrics (total Q&A, per department, helpful rate, unanswered count)
- **Add/Edit Q&A:** Embedding generation, duplicate detection (>0.9 cosine)
- **Review Unanswered/Not Helpful Queries:** Add new answers or mark resolved
- **Analytics:** Charts (Q&A counts, tags, query trends, helpfulness %)
- **Backup:** Export/import SQLite + ChromaDB data

## 6. Performance & Environment
| Requirement | Target |
|--------------|---------|
| Match Accuracy | ≥ 85% (≥ 0.80 confidence) |
| Helpfulness | ≥ 80% |
| Response Time | ≤ 2 seconds |
| Reliability | 0 crashes in 1000 queries |
| Admin Efficiency | ≤ 2 minutes per unresolved query |
| Factual Drift (LLM) | 0% in 50 random tests |
| Connectivity | Fully offline |

## 7. Data Persistence
- SQLite + ChromaDB persist after restart.
- Directories:
  - /data/sqlite/
  - /data/chroma/
  - /data/logs/

## 8. Risks & Failure Points

### Technical Risks
- Similarity mismatches, threshold tuning, LLM drift, persistence failure, local bottleneck.

### Operational Risks
- Admin inconsistency, faculty → admin dependency, unanswered queue, missing backups.

### UX Risks
- Unpredictable phrasing, UI ambiguity, missing source visibility.

**Mitigations:** Handled manually in Phase 1; automation deferred.

## 9. Non-Functional Requirements
- Fully offline, no internet or API dependency.
- Works smoothly on ASUS G16 (RTX 4050).
- Minimal latency under local CPU/GPU.
- Simple, functional UI.
- Modular code ready for migration to cloud.

## 10. Definition of Done (Phase 1 Completion)
- Admin CRUD with persistence.
- Student queries return correct or fallback answers.
- Full offline flow operational.
- Logs and feedback persist.
- All metrics in Section 6 achieved.

## 11. Future Phases
- Phase 2: Gmail/WhatsApp integration, multi-department sync.
- Phase 3: Cloud hosting, multi-language support.
- Phase 4: Automatic retraining from student queries.

## 12. Appendices
- Embedding Model: sentence-transformers/all-MiniLM-L6-v2
- Vector Store: ChromaDB
- Rephraser: Mistral 7B (via Ollama)
- Backend: Flask
- Frontend: React
- Database: SQLite
- Persistence: Local storage (offline)

**Status:** Phase 1 PRD finalized — ready for development and testing.

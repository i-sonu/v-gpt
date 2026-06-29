# V-GPT Architecture Overview

## System Architecture

```
┌────────────────────────────────────────────────────────────────────┐
│                          USER INTERFACE                            │
│                        (http://localhost:3000)                     │
└────────────────────────────────────────────────────────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
              ┌─────▼──────┐          ┌──────▼──────┐
              │  STUDENT   │          │   ADMIN     │
              │  PORTAL    │          │  DASHBOARD  │
              └─────┬──────┘          └──────┬──────┘
                    │                        │
                    └────────────┬───────────┘
                                 │
                          ┌──────▼──────┐
                          │   REACT     │
                          │   ROUTER    │
                          └──────┬──────┘
                                 │
                    ┌────────────┴────────────┐
                    │    AUTH CONTEXT         │
                    │    (JWT Tokens)         │
                    └────────────┬────────────┘
                                 │
                          ┌──────▼──────┐
                          │  API CLIENT │
                          │   (Axios)   │
                          └──────┬──────┘
                                 │ HTTP/REST
                                 │
┌────────────────────────────────▼────────────────────────────────────┐
│                         FLASK BACKEND                                │
│                      (http://localhost:5000)                         │
└──────────────────────────────────────────────────────────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
           ┌────────▼─────────┐    ┌─────────▼──────────┐
           │  STUDENT ROUTES  │    │   ADMIN ROUTES     │
           │  /api/student/*  │    │   /api/admin/*     │
           └────────┬─────────┘    └─────────┬──────────┘
                    │                        │
                    └────────────┬───────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
           ┌────────▼─────────┐    ┌─────────▼──────────┐
           │   AUTH MODULE    │    │  UTILS MODULE      │
           │  (JWT, Hashing)  │    │  (Ollama, Helpers) │
           └──────────────────┘    └────────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
           ┌────────▼─────────┐    ┌─────────▼──────────┐
           │  MODELS MODULE   │    │ EMBEDDINGS MODULE  │
           │   (Database)     │    │   (ChromaDB)       │
           └────────┬─────────┘    └─────────┬──────────┘
                    │                        │
                    │                        │
┌───────────────────▼──────────┐  ┌─────────▼──────────────────────┐
│     SQLITE DATABASE          │  │     CHROMADB                   │
│  ┌────────────────────────┐  │  │  ┌──────────────────────────┐ │
│  │ users                  │  │  │  │ qa_embeddings collection │ │
│  │ - id, email, role      │  │  │  │ - embeddings (vectors)   │ │
│  │ - department           │  │  │  │ - metadata (qa_id, dept) │ │
│  └────────────────────────┘  │  │  └──────────────────────────┘ │
│  ┌────────────────────────┐  │  │                                │
│  │ qa_pairs               │  │  │  Vector Search:                │
│  │ - question, answer     │  │  │  - Cosine similarity           │
│  │ - department, tags     │  │  │  - Top-K retrieval             │
│  └────────────────────────┘  │  │  - Department filtering        │
│  ┌────────────────────────┐  │  └────────────────────────────────┘
│  │ query_logs             │  │
│  │ - question, answer     │  │
│  │ - confidence, feedback │  │
│  └────────────────────────┘  │
│  ┌────────────────────────┐  │
│  │ analytics              │  │
│  │ - date, metrics        │  │
│  └────────────────────────┘  │
└──────────────────────────────┘

                    ┌────────────┐
                    │   OLLAMA   │
                    │ (Optional) │
                    │  Mistral   │
                    │    7B      │
                    └────────────┘
```

## Data Flow: Student Query

```
1. Student Types Question
          │
          ▼
2. React Chat Component
          │
          ▼
3. API Client (with JWT token)
          │
          ▼
4. Flask: /api/student/ask
          │
          ├─────────────────────────────────────┐
          │                                     │
          ▼                                     ▼
5a. Generate Embedding              5b. Get User Department
    (sentence-transformers)             (from JWT)
          │                                     │
          └─────────────┬───────────────────────┘
                        │
                        ▼
6. Search ChromaDB (filtered by department)
          │
          ├──────── Confidence ≥ 0.80? ─────────┐
          │                                      │
        YES                                     NO
          │                                      │
          ▼                                      ▼
7a. Get Answer from SQLite           7b. Return Fallback Message
          │                                      │
          ▼                                      │
8. (Optional) Rephrase with Ollama              │
          │                                      │
          └──────────────┬───────────────────────┘
                         │
                         ▼
9. Log Query to database (with confidence)
          │
          ▼
10. Return JSON Response
    {
      answer: "...",
      confidence: 0.95,
      matched: true,
      log_id: 123,
      response_time: 0.8
    }
          │
          ▼
11. Display in Chat UI
          │
          ▼
12. Student Clicks 👍 or 👎
          │
          ▼
13. Update query_logs.feedback
```

## Data Flow: Admin Adding Q&A

```
1. Admin Enters Q&A in Form
          │
          ▼
2. React Dashboard Component
          │
          ▼
3. API Client (with Admin JWT)
          │
          ▼
4. Flask: /api/admin/qa (POST)
          │
          ▼
5. Generate Embedding for Question
          │
          ▼
6. Check for Duplicates (>0.90 similarity)
          │
          ├──── Duplicate Found? ────────────┐
          │                                   │
         NO                                  YES
          │                                   │
          ▼                                   ▼
7. Insert into SQLite (qa_pairs)    Return Error with
          │                         Similar Question
          ▼
8. Add Embedding to ChromaDB
   (with qa_id metadata)
          │
          ▼
9. Return Success + Q&A Data
          │
          ▼
10. Update Dashboard UI
```

## Component Interaction Matrix

| Component | Interacts With | Purpose |
|-----------|----------------|---------|
| Student Chat | Student API | Send questions, get answers |
| Student Chat | Auth Context | Get user info, check login |
| Admin Dashboard | Admin API | CRUD operations, analytics |
| Admin Dashboard | Auth Context | Verify admin role |
| Student API | Database | Log queries, get user info |
| Student API | Embeddings | Generate & search embeddings |
| Student API | Ollama (optional) | Rephrase answers |
| Admin API | Database | CRUD Q&A, get stats |
| Admin API | Embeddings | Add/update/delete embeddings |
| Embeddings | ChromaDB | Store & search vectors |
| Auth | Database | Verify credentials, get user |
| All APIs | Auth Module | Validate JWT tokens |

## File Dependency Graph

```
Frontend:
  App.js
    ├── AuthContext.js
    │   └── api.js
    ├── StudentLogin.js
    │   └── AuthContext.js
    ├── StudentRegister.js
    │   └── AuthContext.js
    ├── StudentChat.js
    │   ├── AuthContext.js
    │   └── api.js
    ├── AdminLogin.js
    │   └── AuthContext.js
    └── AdminDashboard.js
        ├── AuthContext.js
        └── api.js

Backend:
  app.py
    ├── config.py
    ├── routes/student.py
    │   ├── models.py
    │   │   └── config.py
    │   ├── auth.py
    │   │   └── config.py
    │   ├── embeddings.py
    │   │   └── config.py
    │   └── utils.py
    │       └── config.py
    └── routes/admin.py
        ├── models.py
        ├── auth.py
        ├── embeddings.py
        └── utils.py
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                          │
└─────────────────────────────────────────────────────────────┘

Layer 1: Authentication
  ├── Password Hashing (SHA-256)
  ├── JWT Token Generation (24h expiry)
  └── Token Storage (localStorage)

Layer 2: Authorization
  ├── Role-Based Access Control (student/admin)
  ├── @token_required decorator
  └── @admin_required decorator

Layer 3: API Protection
  ├── CORS Configuration (localhost only)
  ├── Token Validation on Every Request
  └── Error Handling (no info leakage)

Layer 4: Input Validation
  ├── Email format validation
  ├── Password strength check (min 6 chars)
  ├── Required field validation
  └── SQL injection prevention (parameterized queries)

Layer 5: Data Protection
  ├── Tokens in Authorization header only
  ├── No passwords in logs
  └── Separate student/admin namespaces
```

## Scalability Considerations

### Current (Phase 1) - Local MVP
- Single-user SQLite
- In-process ChromaDB
- Local Ollama instance
- No caching needed

### Future (Phase 2+) - Production
- PostgreSQL for multi-user
- ChromaDB server mode
- Redis caching layer
- Load balancer
- Ollama API endpoint
- CDN for frontend
- Message queue for analytics

## Technology Stack Summary

```
┌──────────────────────────────────────────────────────────────┐
│                     TECHNOLOGY STACK                         │
├──────────────────────────────────────────────────────────────┤
│ Frontend Layer                                               │
│  - React 18 (UI framework)                                   │
│  - React Router 6 (routing)                                  │
│  - Axios (HTTP client)                                       │
│  - Recharts (data visualization)                             │
│  - CSS3 (styling)                                            │
├──────────────────────────────────────────────────────────────┤
│ Backend Layer                                                │
│  - Flask 3.0 (web framework)                                 │
│  - Flask-CORS (CORS handling)                                │
│  - PyJWT (authentication)                                    │
│  - sentence-transformers (embeddings)                        │
│  - ChromaDB (vector database)                                │
│  - Requests (HTTP client)                                    │
├──────────────────────────────────────────────────────────────┤
│ Data Layer                                                   │
│  - SQLite3 (relational data)                                 │
│  - ChromaDB (vector search)                                  │
├──────────────────────────────────────────────────────────────┤
│ AI/ML Layer                                                  │
│  - all-MiniLM-L6-v2 (384-dim embeddings)                     │
│  - Ollama + Mistral 7B (optional rephrasing)                 │
└──────────────────────────────────────────────────────────────┘
```

## Performance Benchmarks

| Operation | Target | Typical | Notes |
|-----------|--------|---------|-------|
| Embedding Generation | <100ms | 50-80ms | Per question |
| ChromaDB Search | <50ms | 10-30ms | Top-5 results |
| Database Query | <20ms | 5-15ms | SQLite local |
| Ollama Rephrase | <2s | 500-1500ms | Optional, depends on GPU |
| Total Response Time | <2s | 800-1800ms | End-to-end |

---

**This architecture supports:**
- ✅ Full offline operation
- ✅ Semantic search with embeddings
- ✅ Role-based access control
- ✅ Real-time analytics
- ✅ Scalable design for future cloud deployment


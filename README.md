# TALEEM360

Scan a diagram in your Sindh Textbook Board science book. Explore it in 3D. Ask Chirag, the AI tutor. Take a quiz. Your teacher sees the results.

**Labels used in this document**

- **BUILT (step X)**: exists in the repository today and was checked in that step.
- **PLANNED**: designed but not built yet. Nothing in the repo implements it.
- **PLACEHOLDER**: a route or file exists, but it only shows a "Coming in ..." page.
- **TBD**: not decided yet. We do not guess.

## Table of contents

1. [Project overview](#1-project-overview)
2. [Status and progress](#2-status-and-progress)
3. [How it works](#3-how-it-works)
4. [Tech stack](#4-tech-stack)
5. [Repository structure](#5-repository-structure)
6. [Getting started](#6-getting-started)
7. [Frontend in detail](#7-frontend-in-detail)
8. [Environment variables](#8-environment-variables)
9. [Backend integration](#9-backend-integration)
10. [API reference summary](#10-api-reference-summary)
11. [Recognition pipeline](#11-recognition-pipeline-local-server-built-hosting-planned)
12. [RAG tutor and quiz pipeline](#12-rag-tutor-and-quiz-pipeline-planned)
13. [Data model](#13-data-model)
14. [3D assets plan](#14-3d-assets-plan)
15. [Security](#15-security)
16. [Git workflow](#16-git-workflow)
17. [Testing and verification checklist](#17-testing-and-verification-checklist)
18. [Known limitations and risks](#18-known-limitations-and-risks)
19. [Troubleshooting](#19-troubleshooting)
20. [Roadmap and glossary](#20-roadmap-and-glossary)

---

## 1. Project overview

**TALEEM360** is a STEM learning app for **STBB (Sindh Textbook Board) Classes 6 to 10**. It has two parts:

- a **student Android app** (React, packaged with Capacitor), and
- a **teacher web dashboard** (the same React project, desktop-first screens).

### The problem

Science diagrams in a printed textbook are flat. A student cannot rotate a heart, see inside a motor, or ask "why?" at home. Many students also study in both English and Urdu, and many use low-end Android phones.

### The idea

A student points the phone at a diagram in the book and takes **one photo**. The server recognises which diagram it is, and the app opens the matching **3D model**. The student can rotate and zoom it, tap parts to read short explanations in **English or Urdu**, ask an **AI tutor** that answers only from the textbook, and take a **5-question quiz**. Scores go to the teacher's dashboard.

### Who it is for

- **Students**, Classes 6 to 10, on low-end Android phones (target device: Redmi 12C).
- **Teachers**, who see class results on a laptop and can show a model on a projector.

### Team

| Role | Name |
|------|------|
| Team | Muhammad Umer Farooq, Muhammad Ebad Hafeez, Fizza Aman, Samrah Niazi |
| Supervisor | Miss Sadia Arshad |
| Co-supervisor | Dr. Usman Amjad |

### Scope: 12 models

| Class | Subject | Model |
|-------|---------|-------|
| 6 | Biology | Animal / plant cell |
| 7 | Biology | Digestive system |
| 8 | Science | Telescope |
| 6 to 8 | Science | Solar system (Ch 12 "Space and satellites" in the Class 6, 7 and 8 Science books) |
| 9 | Biology | Heart |
| 9 | Physics | Wind turbine |
| 9 | Chemistry | Bohr atom |
| 9 | Computer Science | Computer / motherboard |
| 10 | Biology | Lungs |
| 10 | Physics | DC motor |
| 10 | Chemistry | Hydrocarbon molecules |
| 10 | Computer Science | Logic gates / half-adder |

**Pilot = the heart only.** Everything is built and tested end to end on the heart first. The other 11 models reuse the same pipeline.

Exact chapter names for each model are TBD until the content is written.

---

## 2. Status and progress

Status by feature. The old step-weight percentages (steps 0 to 9, "20% complete") are retired: the backend was decided as **Supabase** and the work was re-planned around it. What was built, step by step, is in [docs/PROGRESS.md](docs/PROGRESS.md).

**Done and running live (real mode: Supabase + Vercel)**

| Area | Status | Notes |
|------|--------|-------|
| Login with Supabase Auth, three login types | Done (4D, 5A) | Teacher (email + password), independent learner (email + password), class student (class code + roll number + 6-digit PIN). Protected routes by role. Email confirmation stays off |
| Classes and join codes | Done (4E) | A teacher creates a class and gets a 6-character code; a student joins with it (code + roll number since 5A) or stays an independent learner |
| Quiz attempts and real dashboards | Done (4F) | Each finished quiz is saved to `attempts`; students get "My progress", teachers get real results per class (weak topics, per-student breakdown) |
| Seed of models and quiz questions | Done (4G) | `backend/db/seed_models.sql`: 4 models and 20 quiz questions in Supabase |
| Class login with roll number + PIN | Done (5A) | `enrollments.roll_no`, unique per class; `join_class_with_roll`; hidden login address, never shown |
| Teacher "Reset PIN" and "Remove student" | Done (5B) | Supabase Edge Function `manage-student`; the service-role key exists only inside Supabase |
| Live deploy on Vercel, in real mode | Done | Three PUBLIC variables set in Vercel (see "Deploy to Vercel" in section 6). Live end-to-end check: a class student's quiz is saved and shown on the teacher dashboard |

**Built on mock or sample data (screens work; content is not real yet)**

| Area | Status | Notes |
|------|--------|-------|
| Scan, Fetching, Viewer, Ask (Chirag), Quiz, Result, Projector screens | Built (steps 1A to 1C) | The photo is matched by colour against one sample picture (mock); tutor answers are mock; quiz questions and the answer key are in the browser |
| Scan box crop | Done (P6) | The live camera photo is cut to the scan box plus about 4% on each side, at full camera resolution (`app/src/lib/scanCrop.ts`). The "Open camera" fallback photo is not cropped (D14). Tested with a fake camera in Chrome, not yet on a phone |
| 3D models | Heart real, 3 stand-ins | Real `heart.glb` in `<model-viewer>` (checked on a laptop, not on a phone). Atom, generator/motor and computer board are `Stage3D` stand-ins |
| Voice-over | Generator only | English and Urdu mp3 files, computer voice |

**Still mock or pending (PLANNED)**

| Area | Status |
|------|--------|
| Real diagram recognition (photo to model on a server) | PARTLY. The research notebook (P6) and a recognition server that runs only on the laptop (P7a) are BUILT, see section 11. The app can use it with a login check (P7b), switched on only by `VITE_RECOGNITION_URL`. The live site still uses the colour matcher. Still to do: test on a real phone, hosting, and the real test on printouts |
| RAG tutor (Chirag) over the textbook + Gemini | PLANNED |
| Models and audio in Supabase Storage | PLANNED (today only `heart.glb` ships inside the app) |
| Capacitor Android APK, real camera, test on a Redmi 12C | PLANNED |
| Server-side quiz marking (answers not readable by the browser) | PLANNED |
| Final diagrams: ERD, use-case, sequence, architecture, methodology | PLANNED, at the end (see "Diagrams still to update" in section 3) |

Git tags: one per finished step, `step-0` up to `step-5b`.

Teacher dashboard and projector use the same Sticker lab look through `app/src/styles-teacher.css`. Logo: Planet Taleem, vector in `app/public/logo-planet.svg` (copy in `brand/`), used via `app/src/components/Logo.tsx` everywhere the brand shows. Camera and demo scan (branch ebad-work): Scan opens the back camera (`npm run dev:https` for the live camera on a phone over Wi-Fi); the photo is checked against `app/public/scan-pics/magnetic-bulb.png` by `app/src/mock/matcher.ts` (mock only, colour and patch check) and a match opens the Physics demo model, the electricity generator, with a bulb that has Off / Slow / Fast. Any other photo shows Diagram not found. See docs/PROGRESS.md. Sticker lab identity in `app/src/styles-sticker.css` (paper background with the doodle SVG `app/public/doodles.svg`, ink outlines, offset shadows, colour-block tiles, Baloo 2 headings), applied to all student screens. UI polish pass (not pushed): student type scale reduced about 10%, tighter spacing, soft card shadows, Login fits one screen with no scrollbar, scrollbars hidden inside the student column. Styles stay in `app/src/styles*.css`.

Also done: 1A responsive layout fix, Docs-1, Docs-1b and Docs-1c (documentation and contract fixes). The same table is kept in [docs/PROGRESS.md](docs/PROGRESS.md).

---

## 3. How it works

### End-to-end flow

1. **Login.** BUILT with Supabase Auth (steps 4D and 5A) and used when the env vars are set (see "Real sign-in" in section 7): a teacher or independent learner signs in with email and password, a class student with class code + roll number + PIN. The old demo login (mock) still works when the env vars are missing. **Classes and join codes are BUILT (step 4E):** a teacher creates a class and gets a 6-character code, a student joins with it. Saved quiz results and real dashboards are BUILT (step 4F).
2. **Scan one photo.** The student frames one diagram and presses the shutter. The camera closes after one photo. The live back camera works in the browser and only the part inside the scan box is kept (P6). The Capacitor camera for the APK is PLANNED.
3. **Server recognition.** The photo is uploaded; the server decides which diagram it is. PLANNED. A mock does this today.
4. **"Fetching 3D Model from Database."** An animated screen shows three steps while the app recognises the diagram and fetches the model. BUILT (step 1B). If the diagram is unknown, the student sees "Diagram not found" and can retake the photo. BUILT (step 1B).
5. **Download and cache the `.glb` file.** PLANNED. The mock model has an empty `glbUrl`.
6. **In-app viewer.** Title, parts list, an explanation card, an English/Urdu toggle and an audio button are BUILT (step 1B). **The heart is now the real 3D model** (`heart.glb` in `<model-viewer>`: drag to rotate, pinch or wheel to zoom, tap a part to select it, the chosen part glows teal, and floating name labels with a Labels button), BUILT (steps 2C and 2D). The heart has 9 selectable parts. Checked on a laptop only, not yet on a phone. The atom, DC motor and computer board are still stand-ins (`Stage3D`). Voice-over for the Electricity generator (English and Urdu) is BUILT (step 3A); the other models are PLANNED.
7. **AI tutor, named Chirag in the app** (RAG over the textbook + Gemini). The chat screen is BUILT (step 1C) on mock answers (grounded answers with a source line, and a "not found in your book" answer). The real RAG + Gemini backend is PLANNED.
8. **5-question multiple-choice quiz**, marked automatically. The quiz and result screens are BUILT (step 1C) on mock data; the mock server marks the quiz with a private answer key. Real server-side marking is PLANNED.
9. **Results saved.** BUILT (step 4F, real sign-in only): when a signed-in student finishes a quiz, one row is saved to the Supabase `attempts` table. Marking is still done in the browser (see Known gaps). The earlier plan said Firestore; the project now uses Supabase.
10. **Teacher dashboard and projector.** BUILT (step 1C) on sample data. **With real sign-in the dashboard shows real quiz results for the selected class (step 4F), and students have a "My progress" screen.** The projector is unchanged.

> The two diagrams below are the **original target design**, drawn when the plan was Firebase and FastAPI. Authentication, the database and the teacher/student data now run on **Supabase** (Postgres, Auth, Row Level Security, Edge Functions; Storage later). Only the recognition and tutor parts of the diagrams are still the plan. They will be redrawn at the end (see "Diagrams still to update" below).

### Sequence diagram (target design)

```mermaid
sequenceDiagram
    actor S as Student
    participant A as App (React + Capacitor)
    participant F as Firebase (Auth, Firestore, Storage)
    participant B as Backend (FastAPI)
    participant G as Gemini

    S->>A: Sign in
    A->>F: Firebase Auth sign-in
    F-->>A: ID token
    S->>A: Take one photo of a diagram
    A->>B: POST /recognize (photo + token)
    B->>B: Embedding search, geometric check
    B-->>A: modelId, label, confidence
    A->>B: GET /models/heart
    B-->>A: signed .glb URL, hotspots
    A->>F: Download .glb from Storage
    A->>B: GET /models/heart/content
    B-->>A: part texts (English, Urdu), audio URLs
    S->>A: Rotate, zoom, tap a part
    S->>A: Ask a question
    A->>B: POST /ask
    B->>B: Retrieve textbook chunks (ChromaDB)
    B->>G: Question + retrieved chunks only
    G-->>B: Answer
    B-->>A: answer, grounded, sources
    S->>A: Take the quiz
    A->>B: GET /models/heart/quiz
    B-->>A: 5 questions (no answers)
    S->>A: Submit answers
    A->>B: POST /quizzes/quizId/submit
    B->>F: Save result in Firestore
    B-->>A: score, per-question results
    Note over F: Teacher dashboard reads results
```

### Architecture diagram (target design)

```mermaid
flowchart LR
    subgraph Client["Client (BUILT: web app on mock data)"]
        APP["React app<br/>student screens + teacher screens"]
        API["app/src/api.ts<br/>the only network layer"]
        APP --> API
    end

    subgraph Phone["Android phone (PLANNED)"]
        CAP["Capacitor wrapper<br/>camera + file cache"]
    end

    subgraph Server["Backend (PLANNED)"]
        FAST["FastAPI"]
        REC["Recognition service<br/>embeddings + geometry"]
        RAG["RAG service<br/>ChromaDB"]
        QUIZ["Quiz service"]
        FAST --> REC
        FAST --> RAG
        FAST --> QUIZ
    end

    subgraph Cloud["Cloud services (PLANNED)"]
        FBA["Firebase Auth"]
        FS["Firestore"]
        ST["Firebase Storage<br/>.glb, audio, thumbnails"]
        GEM["Gemini Flash"]
    end

    API -->|"HTTPS /api/v1 + Bearer token"| FAST
    APP --> FBA
    APP --> ST
    CAP --- APP
    FAST --> FS
    FAST --> ST
    RAG --> GEM
    FAST -->|"verify ID token"| FBA
```

### Diagrams still to update (planned for the end)

- [ ] **ERD:** add `enrollments.roll_no` (unique per class) and the `join_attempts` table; show `profiles`, `classes`, `enrollments`, `models`, `model_parts`, `quiz_questions`, `attempts`.
- [ ] **Use-case diagram:** class login (code + roll + PIN), independent learner, teacher Reset PIN, teacher Remove student.
- [ ] **Sequence diagrams:** the `join_class_with_roll` flow (sign up with the hidden address, then join) and the `manage-student` flow (teacher, Edge Function, checks, service-role client).
- [ ] **Architecture diagram:** replace Firebase and FastAPI with Supabase (Auth, Postgres + RLS, Edge Function, later Storage) and Vercel; keep recognition and RAG marked PLANNED.
- [ ] **Methodology diagram:** add the identity decision (why class students use class code + roll + PIN, and why a server function holds the service-role key).

### Why one-time image recognition replaced continuous AR tracking

The original idea was live AR: keep tracking the diagram through the camera and draw the model on top (Unity with Vuforia or ARCore). We **dropped that** for three reasons:

- **Low-end phones.** Continuous tracking and 3D rendering together are heavy on a Redmi 12C.
- **Complexity and size.** A Unity app is large and slow to build; a React + Capacitor app is small and quick to change.
- **Reliability.** Textbook photos taken in classrooms are hard to track continuously. One good photo, checked on the server, is easier to make reliable.

The new design takes **one photo, recognises it once on the server, and opens a normal 3D viewer**. The earlier AR pilot repository **taleem360-pilot** is kept as a fallback. The change of approach still needs the supervisor's approval (see [Known limitations](#18-known-limitations-and-risks)).

---

## 4. Tech stack

Versions in the "Frontend (BUILT)" table are read from `app/package.json` (the `^` means "this version or a compatible newer one"). Planned versions are TBD until installed.

### Frontend (BUILT, step 1A and 1B)

| Layer | Tool | Version | Why chosen | Limitations |
|-------|------|---------|-----------|-------------|
| UI library | React | ^19.3.0 | Familiar to the team, large ecosystem | Needs a build step |
| UI library | react-dom | ^19.3.0 | Pairs with React | |
| Language | TypeScript | ^7.0.2 | Typed `api.ts` contract catches mistakes early | Slightly more setup |
| Build tool | Vite | ^8.3.4 | Fast dev server and small builds | |
| Vite plugin | @vitejs/plugin-react | ^6.1.2 | React support in Vite | |
| Routing | react-router-dom | ^7.18.4 | Simple client-side routes | |
| 3D viewer (heart only) | @google/model-viewer | 4.4.0 (pinned) | Loads a `.glb`, rotate, zoom and tap-on-part. Loaded on demand (its own 1 MB chunk, about 290 kB gzipped) so other screens stay small. BUILT (step 2C) | WebView 3D speed on a Redmi 12C is untested. Brings the `three` library with it |
| Font (English UI) | @fontsource/plus-jakarta-sans | ^5.3.0 | Bundled, works offline. Weights 400, 600, 700, 800 | Adds font files to the build |
| Font (Urdu) | @fontsource/noto-nastaliq-urdu | ^5.3.0 | Bundled, works offline. Weights 400, 600 | Large font files (about 160 to 220 kB each for the Arabic subset) |
| Styling | Plain CSS with CSS variables (design tokens) | n/a | No heavy UI library, small bundle | Hand-written styles |

### Backend and data (BUILT, steps 4D to 5B)

| Layer | Tool | Version | Why chosen | Limitations |
|-------|------|---------|-----------|-------------|
| Database | Supabase Postgres | hosted | Real tables, SQL, one place for users, classes and results (section 13) | The free plan pauses a project after about a week of inactivity |
| Auth | Supabase Auth (email + password) | `@supabase/supabase-js` ^2.118.0 | Ready-made sign-in; roles are stored in `profiles` and enforced by the database | No email password recovery until custom SMTP is set up; email confirmation must stay off |
| Access rules | Row Level Security, column privileges and `SECURITY DEFINER` functions | n/a | The database, not the browser, decides who may read or write what | Rules must be reviewed by hand (`backend/db/audit_policies.sql`) |
| Server functions | Supabase Edge Functions (Deno, `npm:@supabase/supabase-js@2`) | n/a | The only place the service-role key exists (injected by Supabase). Used for `manage-student` | Deployed by hand from `backend/functions/` |
| Web hosting | Vercel | n/a | Free, builds from the repository, fallback to `index.html` | Variables changed in Vercel need a redeploy |

### Planned layers

| Layer | Tool | Version | Why chosen | Limitations |
|-------|------|---------|-----------|-------------|
| Android packaging | Capacitor | TBD | Wraps the React app as an APK, gives camera and file access | Camera plugin quirks, WebView speed on low-end phones |
| Recognition server | FastAPI + Uvicorn, Python 3.11, PyTorch (CPU) | pinned in `backend/requirements.txt` | BUILT for the laptop only (P7a). The tutor will need server-side code too. The host is not decided | Free hosting may sleep or have little RAM |
| Recognition | DINOv2-small and CLIP ViT-B/32 embeddings, average of both scores | fixed model versions | Match a photo to registered diagrams without training | Only registered diagrams are recognised |
| Recognition (check) | ORB or SIFT + RANSAC (OpenCV) | TBD | Geometric proof that the photo really shows the matched diagram | Can fail on blurry or dark photos |
| Recognition (optional) | Caption OCR | TBD | Reads "Fig 9.4" as an extra clue | OCR can misread; optional only |
| Vector store | TBD (earlier plan: ChromaDB) | TBD | Store textbook chunks for the tutor | Needs persistence on the host |
| LLM | Gemini Flash via `google-genai` | TBD | Fast and has a free tier | Free-tier limits; must be kept grounded in textbook text |
| File storage | Supabase Storage | TBD | Will store `.glb`, audio and thumbnails (PLANNED) | Free-plan storage and transfer limits |
| Hosting | Web app: Vercel (BUILT). Recognition and RAG server: TBD | n/a | | Server host not chosen yet |

---

## 5. Repository structure

Real tree at the end of step 1C (folders that only hold a `.gitkeep` are reserved for later steps).

```text
taleem360/
├── CLAUDE.md                 Rules for every Claude Code session (safety, responsive, git)
├── README.md                 This file
├── .env.example              Placeholder names for variables (no values). Some entries are old Firebase names, superseded by Supabase
├── .gitignore                Keeps secrets, build output and local data out of git
├── docs/
│   ├── README.md             One-line note about this folder
│   ├── PROGRESS.md           Progress table for steps 0 to 9
│   ├── API.md                Full API contract (PLANNED)
│   └── ui-preview/           READ-ONLY UI reference (screenshots/ and source/*.dc.html)
├── brand/
│   └── README.md             Reserved for logos and brand assets
├── app/                      The React project (package.json lives here, not in the root)
│   ├── README.md             One-line note
│   ├── package.json          Dependencies and scripts (dev, build, preview)
│   ├── package-lock.json     Exact installed versions
│   ├── index.html            Page shell (viewport-fit=cover, theme colour)
│   ├── vercel.json           Vercel: send every path to index.html (single-page app routing)
│   ├── vite.config.ts        Vite config with the React plugin
│   ├── tsconfig.json         TypeScript settings (strict)
│   ├── .env.example          VITE_USE_MOCK and VITE_BACKEND_URL placeholders
│   ├── .gitignore            node_modules, dist, .env files
│   ├── tools/make_voice.py       Makes the voice-over mp3 files from the part texts (edge-tts, step 3A)
│   ├── public/audio/generator/   The 10 voice-over mp3 files (5 parts x English and Urdu)
│   ├── public/models/heart.glb   The real heart model (1.1 MB, not compressed). Author and licence unknown (see Known gaps)
│   ├── public/fonts/         Reserved (fonts currently come from @fontsource)
│   └── src/
│       ├── main.tsx          Starts React, router, fonts and stylesheets
│       ├── App.tsx           Route table (every route is a real screen)
│       ├── api.ts            The ONLY place that talks to a backend (mock or real), follows docs/API.md
│       ├── types.ts          TypeScript types for the API contract
│       ├── config.ts         App-wide settings: ASSISTANT_NAME (the AI assistant is called Chirag)
│       ├── styles-auth.css   Real sign-in: login modes, role choice, messages, sign-out buttons
│       ├── styles-classes.css  Classes and join codes: Join card, code display, class pages
│       ├── styles-insights.css My progress and the real teacher dashboard (weak / OK / strong colours)
│       ├── lib/
│       │   ├── scanCrop.ts       Which camera pixels are inside the scan box (pure function)
│       │   ├── insights.ts   THE weak / strong rule (WEAK_BELOW = 50, STRONG_AT_LEAST = 75) and the pure functions that apply it
│       │   ├── attempts.ts   Save one quiz attempt (once), read attempts, read model titles (cached)
│       │   ├── classes.ts    Classes and join codes: create_class / join_class / join_class_with_roll, the class lists, and manageStudent() which calls the manage-student Edge Function (real sign-in only)
│       │   ├── studentAuth.ts  Pure identity rules for class students: normalise class code and roll, hidden login address, PIN rules (step 5A)
│       │   └── supabase.ts   The Supabase client (public key from env) and the REAL_AUTH switch
│       ├── auth/
│       │   ├── AuthProvider.tsx  useAuth(): user, profile, loading, signUp, signIn, signOut
│       │   └── ProtectedRoute.tsx  Keeps logged-out people out and each role on its own side
│       ├── vite-env.d.ts     Types for the VITE_* variables
│       ├── model-viewer.d.ts Lets TypeScript accept the <model-viewer> element in JSX
│       ├── styles.css        Design tokens, StudentShell, Login, Home, tab bar
│       ├── styles-1b.css     Scan, Fetching and Viewer styles
│       ├── styles-1c.css     Ask, Quiz, Result, teacher dashboard and projector styles
│       ├── styles-2c.css     The real 3D heart (viewer size, loading spinner)
│       ├── mock/
│       │   ├── data.ts       Sample data in the shape of the API responses
│       │   ├── subjects.ts   Sample models for Chemistry, Physics and Computer Science, and the id lookups
│       │   ├── answerKey.ts  PRIVATE quiz answer key (only the mock server reads it)
│       │   └── server.ts     The fake server: marks quizzes, answers tutor questions
│       ├── components/
│       │   ├── StudentShell.tsx   The one layout for every student screen
│       │   ├── JoinClassCard.tsx  Student Home card: your classes or "Independent learner", and Join a class with code + roll number (real sign-in only)
│       │   ├── CodeCopy.tsx       A class code in large text with a Copy button
│       │   ├── TeacherLayout.tsx  Teacher layout: sidebar, or top bar with menu on narrow screens
│       │   ├── TabBar.tsx         Bottom tab bar (Home, Scan, Quizzes)
│       │   ├── ModelStage.tsx     The 3D area: the heart gets HeartViewer, the other three models get Stage3D; the flat SVG heart is the fallback
│       │   ├── HeartViewer.tsx    The real heart: <model-viewer>, part mapping, highlight, tap-to-select, camera aim, spinner, fallback
│       │   ├── glbSplit.ts        Gives each mesh in a .glb its own material in memory (the file on disk is not changed)
│       │   ├── Stage3D.tsx        Turnable 3D stand-in for the atom, motor and computer (drag, pinch/wheel, arrow keys)
│       │   ├── scene3d.ts         Tiny shaded-3D engine and the three scenes (no libraries)
│       │   ├── subjectArt.tsx     Flat textbook-page drawings of those models (Scan screen only)
│       │   └── Icons.tsx          Inline SVG icons
│       └── screens/
│           ├── Placeholder.tsx    "Coming in ..." page (no route uses it any more)
│           ├── student/
│           │   ├── Login.tsx      BUILT (1A)
│           │   ├── Home.tsx       BUILT (1A)
│           │   ├── Scan.tsx       BUILT (1B)
│           │   ├── Fetching.tsx   BUILT (1B)
│           │   ├── Viewer.tsx     BUILT (1B)
│           │   ├── Ask.tsx        BUILT (1C)
│           │   ├── Quiz.tsx       BUILT (1C)
│           │   ├── Result.tsx     BUILT (1C; 4F also saves the attempt)
│           │   └── Progress.tsx   BUILT (4F) My progress (real sign-in only)
│           └── teacher/
│               ├── TeacherDashboard.tsx  BUILT (1C)
│               ├── TeacherRealDashboard.tsx  BUILT (4F) The dashboard with real data (real sign-in only)
│               ├── TeacherProjector.tsx  BUILT (1C)
│               ├── TeacherClasses.tsx      BUILT (4E) Create a class, list your classes (real sign-in only)
│               └── TeacherClassDetail.tsx  BUILT (4E) One class: join code and enrolled students (read only)
├── backend/                  Supabase files (db/, functions/) and the local recognition server (app/, P7a) are BUILT; the tutor is PLANNED
│   ├── README.md
│   ├── requirements.txt      Python packages, pinned, CPU only (installed in backend/venv, not in git)
│   ├── app/                  Recognition server (P7a): main.py, config.py (limits, addresses), errors.py, __main__.py (start)
│   ├── app/data/             Index of the 10 figures as numbers, figure names and the locked cutoff. No pictures
│   ├── app/routers/          health.py, recognize.py
│   ├── app/services/         photo.py (safe reading), embedder.py (AI models), recognizer.py (scores and answer)
│   ├── functions/            Supabase Edge Functions (step 5B): manage-student/index.ts (reset a class student's PIN, remove a student) and README.md with the deploy steps. Files to review and deploy yourself
│   ├── db/                   Database files for Supabase: seed_models.sql puts the models and quiz questions into the database (4G); migrations/ holds SQL to review and run yourself (5A: roll numbers); audit_policies.sql is a read-only list of the row-level security policies and grants (5B); README.md says how to run them
│   ├── scripts/              download_models.py, build_index.py, check_screen_photos.py
│   └── tests/                Server tests with generated pictures
├── research/recognition-test/  Recognition test notebook (P6). Not part of the app
│   ├── recognition_test.ipynb  The test (saved without outputs)
│   ├── requirements.txt      Python packages, CPU only
│   ├── results/              Result tables (CSV) and threshold.json
│   ├── data/                 NOT in git: textbook images, photos, crops.csv, HTML report
│   └── venv/                 NOT in git: Python environment and downloaded AI models
└── content/                  PLANNED learning content (folders only, no files yet)
    ├── README.md
    ├── models/               .glb files
    ├── references/           Reference images of textbook diagrams
    ├── test_photos/          Our own test photos for the recognition target
    ├── textbook_chunks/      Textbook text split into chunks for RAG
    └── quiz/                 Reviewed quiz questions
```

---

## 6. Getting started

Commands are for **Windows PowerShell**, one per line.

### Prerequisites

- **Node.js 18 or newer** (the project was built and checked with Node 24).
- **npm** (comes with Node).
- **git**.

Check them:

```powershell
node -v
npm -v
git --version
```

### Clone and install

```powershell
git clone <your-repository-url>
cd taleem360
cd app
npm install
```

`package.json` is in `app/`. Always run npm commands inside `app/`.

### Run the dev server

```powershell
npm run dev
```

Open the address Vite prints (usually `http://localhost:5173`). The app starts at the Login screen.

### Build for production

```powershell
npm run build
```

This runs the TypeScript check (`tsc -b`) and then `vite build`. The output goes to `app/dist/` (ignored by git). To look at the built version:

```powershell
npm run preview
```

### Deploy to Vercel

`app/vercel.json` makes every path fall back to `index.html`, so a page reload or a shared link such as `/viewer?model=generator` works with the app's `BrowserRouter` (without it, Vercel would answer 404 for any path except `/`). Real files (`/assets/...`, `/models/heart.glb`, `/audio/...`) are still served as files first.

Settings when you import the repository in Vercel:

| Setting | Value |
|---------|-------|
| Root Directory | `app` |
| Framework preset | Vite (Vercel detects it) |
| Build Command | `npm run build` |
| Output Directory | `dist` |
| Environment variables | **None needed** for the demo (mock) site. For the live real-mode site set the three variables below. Never put a secret in a `VITE_*` variable |

**The live site runs in real mode.** In Vercel (Project > Settings > Environment Variables) three **public** variables are set, each as type **Config** (plain, not "Sensitive"; they are visible in the browser anyway):

| Variable | Value |
|----------|-------|
| `VITE_USE_MOCK` | `false` |
| `VITE_SUPABASE_URL` | your project URL, for example `https://your-project.supabase.co` |
| `VITE_SUPABASE_ANON_KEY` | the **public** anon / publishable key |

- `VITE_BACKEND_URL` stays **empty** (there is no recognition or tutor server yet; those screens keep their sample data).
- **The service-role key must never go into Vercel or into any `VITE_` variable.** Anything starting with `VITE_` is public. The service-role key exists only inside the Supabase Edge Function environment.
- **A redeploy is needed after changing variables.** Vite reads them at build time, so the old deployment keeps the old values until you redeploy.
- If the variables are missing the app falls back to mock mode (the demo login), so a wrong deploy never exposes data.

### Try it on a real phone (same Wi-Fi)

```powershell
npm run dev -- --host
```

Vite prints a **Network** address such as `http://192.168.x.x:5173`. Open it in the phone's browser. The phone and the computer must be on the same Wi-Fi. If it does not load, allow Node through the Windows firewall when Windows asks.

### Test the recognition server on a phone (P7b, same Wi-Fi)

The phone only talks to Vite on your laptop. Vite passes `/recognition/...` on to the recognition server, which itself stays on `127.0.0.1`.

1. **Once:** set up the server (section 11). Copy `backend/.env.example` to `backend/.env` and fill in `SUPABASE_URL`.
2. **Once:** in `app/.env.local` set `VITE_RECOGNITION_URL=/recognition`. Real sign-in must be on there too: `VITE_USE_MOCK=false`, `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` filled in, `VITE_BACKEND_URL` empty.
3. PowerShell window 1:

```powershell
cd backend
.\venv\Scripts\python -m app
```

4. PowerShell window 2 (needs Node.js; https is needed for the live camera):

```powershell
cd app
npm run dev:https
```

5. On the phone open the **Network** address Vite prints, for example `https://192.168.x.x:5173`. The browser warns about the certificate because it is made by Vite: choose Advanced, then Proceed. If the page does not load, allow Node through the Windows firewall for **private** networks.
6. Check the connection: open `https://192.168.x.x:5173/recognition/api/v1/health` on the phone. It should show `{"status":"ok","version":"0.1.0"}`.
7. Sign in as a student, press Scan, fill the box with **one** figure, press the shutter. The generator opens its 3D model; one of the other 9 figures shows its name and "We know this diagram, but its 3D model is not ready yet"; anything else shows "Diagram not found".
8. Stop the recognition server (Ctrl+C) and scan again: it must show "Something went wrong", never a model.

To go back to the colour matcher, empty `VITE_RECOGNITION_URL` and restart Vite. **Do not set `VITE_RECOGNITION_URL` on Vercel:** the server is not online. While Vite runs with `--host`, anyone on the same Wi-Fi can open the dev site, so use your own Wi-Fi and stop it afterwards.

### Mock mode

The app uses **mock data** by default (`VITE_USE_MOCK` is `true` unless it is exactly `false`). No backend is needed. Every call returns sample data after a short fake delay (350 ms).

### Test URLs

| URL | What it does |
|-----|--------------|
| `/login` | Start screen. Any email and password work in mock mode |
| `/home` | Home screen with sample student "Ayesha", Class 9 |
| `/scan` | Placeholder camera screen. `?subject=biology`, `chemistry`, `physics` or `cs` shows that subject's textbook page (the Home subject cards open these). No `subject` shows Biology |
| `/fetching?subject=physics` | **Mock only.** Recognises that subject's sample diagram (Biology: heart, Chemistry: carbon atom, Physics: electric motor, Computer Science: inside a computer) and opens its viewer |
| `/viewer?model=carbon-atom` | Chemistry sample. Also `dc-motor` (Physics) and `computer-hardware` (Computer Science). `/ask` and `/quiz` take the same `?model=` ids |
| `/fetching` | Normal flow: three steps, then opens `/viewer?model=heart` by itself (about 3 seconds) |
| `/fetching?fail=1` | **Mock only.** Forces "Diagram not found" with a "Retake photo" button |
| `/viewer?model=heart` | The viewer for the heart. `/viewer` with no `model` also opens the heart |
| `/ask?model=heart&part=aorta` | Chat with Chirag (the mock tutor). Try "What is photosynthesis?" to see the "not found in your book" answer |
| `/quiz?model=heart` | The 5-question heart quiz. Submitting opens `/result` |
| `/result` | Opened without a quiz result it redirects to `/home` |
| `/progress` | My progress (real sign-in only; demo mode shows a short message) |
| `/teacher` | Teacher dashboard (also opened by "I am a teacher" on the Login screen) |
| `/teacher/projector?model=heart` | Teacher projector screen |

---

## 7. Frontend in detail

### Routes

Defined in `app/src/App.tsx`. Every route is a real screen. Any unknown path redirects to `/login`.

| Path | Screen file | Status | What it does | Where its buttons go |
|------|-------------|--------|--------------|----------------------|
| `/` | none | BUILT (1A) | Redirects | `/login` |
| `/login` | `screens/student/Login.tsx` (demo) / `AuthLogin.tsx` (real, 4D + 5A) | BUILT (1A) | Demo: email and password form, calls the mock `login`. **Real sign-in:** "I'm a student in a class" (class code, roll number, PIN; `ClassLoginForm.tsx`) or "Teacher or independent learner" (email and password) | "Sign in as student" goes to `/home`. "I am a teacher" goes to `/teacher` |
| `/home` | `screens/student/Home.tsx` | BUILT (1A) | Greeting, scan card, four subject cards, recently opened, tab bar | Scan card goes to `/scan`. Subject cards go to `/scan`. Recently opened goes to `/viewer?model=<id>`. Tabs: Home `/home`, Scan `/scan`, Quizzes `/quiz` |
| `/scan` | `screens/student/Scan.tsx` | BUILT (1B, crop in P6) | Live back camera with a framing box, hint and shutter; the photo is cut to the box. Without a live camera: an "Open camera" button for the phone's own camera app (not cropped) | Close (X) goes to `/home`. Shutter goes to `/fetching` |
| `/fetching` | `screens/student/Fetching.tsx` | BUILT (1B) | Calls `recognize` then `getModel`, shows three animated steps, then opens the viewer. Shows "Diagram not found" or "Something went wrong" on failure | Automatic to `/viewer?model=<id>`. "Open the model" (enabled when done) goes to the viewer. "Wrong diagram? Scan again" goes to `/scan`. On failure: "Retake photo" goes to `/scan`, "Back to home" goes to `/home` |
| `/viewer` | `screens/student/Viewer.tsx` | BUILT (1B) | Title line, `ModelStage`, part buttons, explanation card, EN/Urdu toggle, audio button (reads the part aloud, generator only). Loads `getModel` and `getContent` | Back goes to `/home`. "Ask Chirag" goes to `/ask?model=<id>&part=<partId>`. "Take quiz" goes to `/quiz?model=<id>` |
| `/ask` | `screens/student/Ask.tsx` | BUILT (1C) | Chat with Chirag (the AI tutor) about the model (and the part from `?part=`). Suggestion chips, user and tutor bubbles, typing indicator, source line under grounded answers, a distinct "Not found in your book" style when `grounded` is false. Urdu questions get `lang: ur`; Urdu answers use Noto Nastaliq Urdu, right to left. Input bar fixed at the bottom | Back goes to `/viewer?model=<id>` |
| `/quiz` | `screens/student/Quiz.tsx` | BUILT (1C) | Five questions one at a time, "Question N of 5" progress bar, options A to D, selected state, Next / Submit and finish. Calls `submitQuiz`. No correct answers are in the data the screen receives | Close (X) goes to `/viewer?model=<id>`. Submit goes to `/result` with the result in router state |
| `/result` | `screens/student/Result.tsx` | BUILT (1C) | Score ring, per-topic list (correct or "Review"), message by score, student name from `getMe`. Redirects to `/home` if opened without a result | "Review ... in 3D" goes to `/viewer?model=<id>`. "Back to home" goes to `/home` |
| `/progress` | `screens/student/Progress.tsx` | BUILT (4F) | **Real sign-in only** (demo mode shows a short message). The student's own quiz results: average, number of quizzes, a Weak / OK / Strong tag per topic, "Practice these first", and the 10 most recent quizzes. Same screen for every student, in a class or not | Practice links open `/viewer?model=<id>`. Reached from the Home card and the fourth tab "Progress" |
| `/teacher` | `screens/teacher/TeacherDashboard.tsx` | BUILT (1C) | Dashboard on mock data: class filter (from `getTeacherClasses`), three stat cards, results table with Strong / Okay / Needs help chips, "Where the class struggles" bars, "Sample data" badge. No `StudentShell` | "Scan a diagram" goes to `/teacher/projector?model=heart`. Sidebar: Overview, Scan to projector, Student results and Classes (scroll to the section), Model library (disabled, not built), Sign out goes to `/login` |
| `/teacher/projector` | `screens/teacher/TeacherProjector.tsx` | BUILT (1C) | Big `ModelStage`, parts list, explanation. Reads `?model=` (default `heart`). Client-only, no endpoint. No `StudentShell` | Back and "Stop presenting" go to `/teacher`. "Start class quiz on this model" goes to `/teacher` (placeholder action: there is no endpoint for it yet) |
| `/teacher/classes` | `screens/teacher/TeacherClasses.tsx` | BUILT (4E) | **Real sign-in only** (demo mode shows a short message). "Create a class" form (name, grade 6 to 10) that shows the new join code in large text with a Copy button, and the teacher's own classes (name, grade, code, student count) | Each class opens `/teacher/classes/<id>`. Sidebar "Classes" opens this page when real sign-in is on |
| `/teacher/classes/:classId` | `screens/teacher/TeacherClassDetail.tsx` | BUILT (4E) | **Real sign-in only.** The class's join code (with Copy) and its enrolled students: roll, name, email, joined date. Step 5B: "Reset PIN" (class-login students) and "Remove student" buttons, each with a confirmation dialog | "All classes" goes back to `/teacher/classes` |

### Real sign-in (step 4D)

BUILT: email and password sign-in with **Supabase Auth**. **Auth only**: no class creation, join codes, saved quiz results or dashboards on real data yet (later steps).

**When it is on.** Real sign-in is used **only** when `VITE_USE_MOCK` is `false` **and** both `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` are set. In every other case (including the live Vercel demo until you add the variables) the app uses the old demo login, exactly as before.

**Environment variables** (see section 8; only the PUBLIC anon / publishable key is ever used, never the project's secret key):

| Name | Meaning |
|------|---------|
| `VITE_USE_MOCK` | Set to `false` to switch real sign-in on |
| `VITE_SUPABASE_URL` | Your Supabase project URL |
| `VITE_SUPABASE_ANON_KEY` | The public anon / publishable key |

Put them in `app/.env.local` for your own computer (it is ignored by git; `app/.env.example` lists the names with empty values) and in the Vercel project settings for the live site.

**How it works**
- `lib/supabase.ts` makes the client and exports `REAL_AUTH`. The session is saved in the browser by the library, so a reload keeps you signed in.
- `auth/AuthProvider.tsx` gives `useAuth()`: `user`, `profile` (`id`, `role`, `display_name`, `email`), `loading`, `signUp`, `signIn`, `signOut`. On sign-up it passes `role` and `display_name` as sign-up metadata, and a database trigger creates the `profiles` row. After sign-in or sign-up the app reads the person's own `profiles` row (and tries once more after a short wait if the trigger is a moment late).
- `screens/student/Login.tsx` shows the real screen (`AuthLogin.tsx`) when real sign-in is on, and the old demo login otherwise. The real screen has two modes: **Sign in**, and **Create account** (name, email, password of at least 8 characters, and "I'm a student" or "I'm a teacher"). Errors are shown in simple language ("That email and password do not match", "This email is already registered", "That password is too weak"), never as raw error text. Students see "Joining a class with a code comes next."
- `auth/ProtectedRoute.tsx` wraps every screen. Logged-out people go to `/login`. Teachers go to `/teacher`; students go to `/home`. A student who opens `/teacher` is sent to `/home`, and a teacher who opens a student screen (`/home`, `/scan`, `/fetching`, `/viewer`, `/ask`, `/quiz`, `/result`) is sent to `/teacher`. In demo mode it does nothing.
- **Sign out:** a "Sign out" button replaces the "Class" chip in the Home header, and the teacher sidebar has a Sign out button. Both return to `/login`.
- **Name shown:** the Home header, its avatar letter, the Result greeting and the teacher sidebar ("Signed in as ...") show the profile's display name.
- "Independent student" is not a role: it is a student with no classes.

**How to test**
1. In Supabase (Authentication settings) email confirmation must be off, and the trigger and `profiles` table must exist.
2. Create `app/.env.local` with the three variables above, then in `app` run `npm run dev`.
3. Open the login screen, choose **Create account**, make a student, and check you land on Home with your name. Reload (still signed in). Sign out. Try a wrong password and an email that is already registered. Then make a teacher and check you land on `/teacher`, that `/home` sends you back, and that a student cannot open `/teacher`.
4. Remove `.env.local` (or set `VITE_USE_MOCK=true`) and check the old demo login is back.

**Mock mode versus real mode**

| | Demo mode (default) | Real sign-in |
|-|---------------------|--------------|
| Login screen | Old screen: prefilled demo email, "Sign in as student", "I am a teacher" | Sign in / Create account |
| Who can open which page | Everything opens | Only the right role; logged-out goes to `/login` |
| Name on Home | Sample student "Ayesha" | The profile's display name |
| "Class 9" chip on Home | Shown | Replaced by Sign out (class data comes with class joining, later) |
| Teacher "Sign out" | Link to `/login` | Really signs out |
| App data (home, models, quiz, tutor, teacher results) | Sample data | **Still sample data** (see below) |

**One change outside auth:** `VITE_USE_MOCK=false` used to switch the data calls to a real backend that does not exist yet, so Home and the other screens would have broken. In `api.ts`, sample data is now used unless mock mode is off **and** `VITE_BACKEND_URL` is set (`USE_MOCK = VITE_USE_MOCK !== 'false' || !BACKEND_URL`). Mock mode behaves exactly as before. When a real backend exists, set `VITE_BACKEND_URL` too.

### Classes and join codes (step 4E)

BUILT, **real sign-in only** (with demo mode switched on, none of this shows and the app is exactly as before). A student with no classes is an **independent learner**: not a separate role, just zero enrollments.

**Teacher** (`/teacher/classes`, linked from the dashboard card "Your classes" and the sidebar):
- **Create a class:** name (trimmed, up to 60 characters) and grade (6 to 10). It calls the database function `create_class(p_name, p_grade)` and shows the new 6-character join code in large text with a **Copy** button.
- **Your classes:** name, grade, code and number of students for each class. Tap one to open it.
- **Class detail** (`/teacher/classes/:classId`): the join code and a read-only list of enrolled students (name, email, joined date).

**Student** (the "Join a class" card on Home):
- A code box that upper-cases as you type, drops spaces and symbols, and keeps 6 characters (so a pasted `ab c-12 3` works). The Join button stays off until there are 6.
- It calls `join_class(p_code)`. Messages in simple language: wrong code ("That code does not match any class"), already joined, too many wrong tries (try again later), network error.
- After joining, the card shows the class name (and the teacher, when the database allows it). With no classes it shows an **Independent learner** badge.

**How it talks to the database.** Only the Supabase client with the public anon key and the signed-in person's own session (`lib/classes.ts`). Nothing is trusted for roles: the database decides who may create or join. No admin key is used anywhere, and no SQL or migration was written. Inputs are cleaned and checked on the client first.

**What the code assumes about the database** (it reads rows defensively, so a missing column shows a placeholder instead of an error):

| Thing | Assumed |
|-------|---------|
| `create_class(p_name, p_grade)` | Returns the new class row (or a one-row list) including `join_code`. Raises a permission error for a non-teacher |
| `join_class(p_code)` | Returns the joined class (row, one-row list or an id), or NULL for a wrong code. Raises an error that contains "too many" or "attempt" when locked, and one containing "already" for a repeat join |
| `classes` | Columns `id`, `name`, `grade`, `join_code`, `teacher_id`, `created_at` |
| `enrollments` | Columns `class_id`, `student_id` and `joined_at` (or `created_at`) |
| What each role may read | A teacher can read their own classes and the enrollments of those classes. A student can read their own enrollments and the classes they are in |

**Blocked by the current database rules (found while building).** `profiles` may only be read by its owner, so:
1. **A teacher cannot see a student's name or email.** The class detail shows "Name not available" and "—".
2. **A student cannot see their teacher's name.** The Home card shows the class and grade without a teacher line.

Nothing was worked around. **Proposed SQL (not applied; for you to review).** Two ways; the second shows only what is needed (no extra emails):

```sql
-- Option A: let each side read the other's profile row (this also exposes the email column).
-- Use a SECURITY DEFINER helper or these policies carefully: policies on classes and enrollments that
-- refer to each other can cause "infinite recursion detected in policy".
create policy "teachers read their students' profiles" on public.profiles
  for select to authenticated using (
    exists (select 1 from public.enrollments e join public.classes c on c.id = e.class_id
            where e.student_id = profiles.id and c.teacher_id = auth.uid()));

create policy "students read their teachers' profiles" on public.profiles
  for select to authenticated using (
    exists (select 1 from public.enrollments e join public.classes c on c.id = e.class_id
            where e.student_id = auth.uid() and c.teacher_id = profiles.id));

-- Option B (recommended): small functions that return only what the screen needs.
create or replace function public.class_roster(p_class_id uuid)
returns table (student_id uuid, display_name text, email text, joined_at timestamptz)
language sql security definer set search_path = public as $$
  select e.student_id, p.display_name, p.email, e.joined_at
  from enrollments e
  join classes c on c.id = e.class_id and c.teacher_id = auth.uid()
  join profiles p on p.id = e.student_id
  where e.class_id = p_class_id;
$$;

create or replace function public.my_classes()
returns table (class_id uuid, name text, grade int, teacher_name text, joined_at timestamptz)
language sql security definer set search_path = public as $$
  select c.id, c.name, c.grade, t.display_name, e.joined_at
  from enrollments e
  join classes c on c.id = e.class_id
  join profiles t on t.id = c.teacher_id
  where e.student_id = auth.uid();
$$;
```

If the `classes` or `enrollments` tables turn out not to be readable the way assumed above (a student cannot read the classes they joined, or a teacher cannot read the enrollments of their classes), the screens still work but show less: the student card says "Your class" and the teacher's student count shows "not available". The matching read policies are the same idea (a student reads their own enrollments and the classes they are in; a teacher reads their own classes and their enrollments), written with helper functions to avoid the recursion noted above. If you choose Option B, the screens should call `class_roster` and `my_classes` instead of reading the tables, which is a small change in `lib/classes.ts`.

**How to test (real project)**
1. Sign in as a **teacher**, open **Your classes**, create "9-A Science" (grade 9). Check a 6-character code appears, tap **Copy**, and check the class is in the list with 0 students.
2. Sign in as a **student** (a new account is an independent learner): Home shows "Independent learner" and the join box.
3. Type a wrong code (for example `ZZZZZZ`): "That code does not match any class". Then type the real code in lower case: it joins, and the card shows the class name (and the teacher once the database allows it).
4. Join the same code again: "You are already in this class." Enter several wrong codes in a row: "Too many wrong tries" (the database locks after its own limit).
5. Back as the **teacher**: the class shows 1 student, and the detail page lists them with the joined date (name and email appear once the profile rule above is relaxed).
6. A student opening `/teacher/classes` is sent to `/home`. Turn the Wi-Fi off and press Join: a network message appears.

### Saving quiz attempts and real dashboards (step 4F)

BUILT, **real sign-in only**. With demo mode on, none of this shows and the app (including the sample teacher dashboard and its "Sample data" chip) is exactly as before. **Quiz marking is still done in the browser** and the quiz still comes from the sample data (it does **not** read `quiz_questions`, which holds the right answers).

**Saving.** When a signed-in **student** finishes a quiz, the result screen inserts one row into `attempts` (`model_id`, `score`, `max_score`; `student_id` is filled in by the database). The values are checked first (whole numbers, 0 <= score <= max_score, max_score > 0). It is saved **once** per finished quiz (a re-render or a page refresh does not save again). If saving fails the screen still shows normally with "Could not save your result" and a **Retry** button.

**The rule** (one file, `lib/insights.ts`, pure functions):

| | |
|-|-|
| Percentage | `sum(score) / sum(max_score) * 100` (not the average of percentages) |
| Topic (model) level | Judged by the average of **all** of that student's attempts on it: **Weak** below `WEAK_BELOW = 50`, **Strong** at `STRONG_AT_LEAST = 75` or more, **OK** in between |
| Student status | **Needs attention** if the overall average is below 50; **Strong** at 75 or more; **OK** in between; **No quizzes yet** with no attempts |
| Class topic | The same rule, using all the class's students' attempts on that model added together |

**Student: My progress** (`/progress`; a card on Home and a fourth "Progress" tab, both only with real sign-in). Overall average, number of quizzes, status, a list per topic (title, subject, average, number of quizzes, tag), "Practice these first" (the weak topics, each opens that model) and the 10 most recent quizzes. A student with no class (an independent learner) sees the same screen: it is their self-evaluation. Friendly empty, loading and error states.

**Teacher: Overview and Student results** (`/teacher`, real data for the selected class; a class picker shows when there is more than one): class average, number of students, number of quizzes; a student list sorted weakest first (name, email, quizzes, average, status), where tapping a student shows their topic-by-topic breakdown; and "Where the class struggles" (weak topics named, plus a bar per topic with the average and how many students tried it).

**Topic names** come from the `models` table (`id`, `title`, `subject`, `grade`), cached in memory for the session. If the table cannot be read, the screens show the model id instead (for example `generator`).

**Only the Supabase client with the public anon key and the signed-in session is used.** No SQL was written and no admin key is used.

**What it assumes the database allows** (the screens degrade quietly if not):
- anyone signed in can read `models`;
- a student can insert their own `attempts` and read their own;
- a teacher can read the `attempts` of students enrolled in their classes, and (as you said) those students' profiles.

If one of these is missing, this is what you would see, and the SQL I would propose (**not applied**):

| If this is blocked | What the app shows |
|--------------------|--------------------|
| Reading `models` | Topic names show as ids (`generator`) |
| A student inserting `attempts` | "Could not save your result" with Retry |
| A teacher reading students' `attempts` | **No error**: row-level security just returns nothing, so every student shows "No quizzes yet" and the class average shows "—" |

```sql
-- anyone signed in may read the model list
create policy "signed-in users read models" on public.models
  for select to authenticated using (true);

-- students save and read their own attempts (student_id defaults to auth.uid())
create policy "students insert own attempts" on public.attempts
  for insert to authenticated with check (student_id = auth.uid());
create policy "students read own attempts" on public.attempts
  for select to authenticated using (student_id = auth.uid());

-- teachers read the attempts of students enrolled in their classes
-- (if classes and enrollments policies refer to each other, use a SECURITY DEFINER helper to avoid recursion)
create policy "teachers read their students' attempts" on public.attempts
  for select to authenticated using (
    exists (select 1 from public.enrollments e join public.classes c on c.id = e.class_id
            where e.student_id = attempts.student_id and c.teacher_id = auth.uid()));
```

**Things to know**
- An attempt belongs to the **student**, not to a class: a class's numbers include all of its students' attempts, also ones taken before they joined, and a student in two classes counts in both.
- Reads use the default row limit of the API (1000 rows per request). That is plenty for now; a very large class would need paging.
- Anyone can send any score for themselves (the database only checks `0 <= score <= max_score`), because marking is on the device. Server-side marking is the fix (see Known gaps).

**How to test (real project)**
1. As a **student**, open a model and take its quiz. On the result screen check "Saved. See it in My progress." appears. Refresh the page: it must not save a second time (check the `attempts` table in Supabase).
2. Open **My progress** (Home card or the Progress tab): average, number of quizzes, the topic with its tag, "Practice these first" (a weak topic is below 50%), and the latest quizzes. A brand-new student sees "No quizzes yet".
3. Turn off the Wi-Fi, finish a quiz: the score still shows, with "Could not save your result" and Retry. Turn it on and press Retry: one new row.
4. As the **teacher** (with that student in a class), open the dashboard: class average, student count, quiz count, the student in the list (weakest first), tap them for the per-topic breakdown, and the weak topic under "Where the class struggles".
5. As an **independent student** (no class) take a quiz and open My progress: it works the same.
6. Demo mode (`VITE_USE_MOCK` not `false`): no Progress card or tab, the old sample teacher dashboard with its "Sample data" chip.

### Seeding models and quiz questions (step 4G)

BUILT as **one SQL file; nothing in the app changed**. `backend/db/seed_models.sql` copies the app's sample **models** and **quiz questions** into the Supabase tables `models` and `quiz_questions`, so the next step (saving quiz attempts, which point at `models.id`) has rows to refer to. The app still reads its sample content from `app/src/mock`.

| | |
|-|-|
| What it does | `INSERT ... ON CONFLICT DO UPDATE` for **4 models** and **20 quiz questions** (5 each). Data only: no tables, columns, policies or grants |
| Safe to re-run | Models are matched by `id`; each question has a fixed id `md5(model_id || ':' || question number)::uuid`, so a second run makes no duplicates |
| How to run | Supabase Dashboard > SQL Editor > New query > paste the file > Run. Full steps and expected counts: [backend/db/README.md](backend/db/README.md) |
| Model ids | `heart`, `carbon-atom`, `generator`, `computer-hardware` (exactly the ids the app uses) |
| Expected after running | `select count(*) from public.models` = 4, and 5 questions for each of the 4 models (20 in total) |

**How the columns were filled**
- `glb_path`: `models/heart.glb` for the heart (the only `.glb` in the app, loaded as `${BASE_URL}models/heart.glb`). The other three models have **no `.glb`** (they use built-in 3D stand-ins), so it is NULL until their files exist. No file was moved or uploaded.
- `options`: `[{"id":"a","text":"..."}, ...]`, the same shape the quiz screen reads. `correct_index` is the 0-based position of the right option, taken from the sample answer key.
- `question_ur` and `explanation` are NULL: the sample quiz has no Urdu question text and no explanations yet.
- Not stored (no column for them): the topic of each question, the part texts and audio, and the chapter and book references.

**Before the app reads questions from the database:** `quiz_questions` holds `correct_index`, so students must not be able to read that column directly (hand out the questions without it through a view or function, and mark answers on the server).

### Identity model and class login (step 5A)

BUILT (real sign-in only; demo mode is untouched). Students in a class no longer need an email: they use **class code + roll number + a 6-digit PIN**. Teachers and independent learners keep **email + password**.

**Who logs in how**

| Person | Signs in with | Notes |
|--------|---------------|-------|
| Student in a class | Class code + roll number + 6-digit PIN | First time also types their full name (2 to 60 characters) and chooses the PIN (typed twice). Their identity is (class code, roll number) |
| Independent learner | Email + password (8+ characters) | Email is required. Can join a class later from Home with the class code **and** a roll number |
| Teacher | Email + password | Unchanged |

**How it works under the hood.** A class student is a normal Supabase Auth user. The app builds a hidden login address from the class code and the normalised roll (`<code>.<roll>@<VITE_CLASS_LOGIN_DOMAIN or students.taleem360.example>`) and uses the PIN as the password. The address is never shown, mailed or logged: the teacher sees "Class login" instead, and no error message or console line contains it. Only the public anon key is used.

**First-time flow:** sign up with the hidden address and the PIN, then call the database function `join_class_with_roll(code, roll)`. If the address is already registered, the app tries to sign in with the PIN instead (same PIN = the same student coming back). Wrong class code: the app signs out and says "That class code was not found." Roll already used: signs out and says "That roll number is already used in this class. Ask your teacher." **Returning flow:** sign in with the hidden address and PIN; every failure shows the one message "The class code, roll number or PIN is not right." The login screen says "Forgot your PIN? Ask your teacher to reset it." (the teacher resets it in step 5B).

**Roll numbers.** Normalised the same way in the app (`lib/studentAuth.ts`) and in SQL: trim, upper case, collapse spaces, strip leading zeros when all digits (`007` becomes `7`); only A to Z, 0 to 9, `-` and `/`, 1 to 20 characters. So `a12`, ` A12 ` and `A12` are one roll, and an inner space (`1 2`) is rejected. Rolls are unique inside a class (a unique index on `(class_id, roll_no)`).

**PIN rules.** Exactly 6 digits; all-the-same (`111111`) and straight runs (`123456`, `654321`, `890123`) are refused. Boundary tests: `node app/tests/studentAuth.test.mjs`.

**The migration (file only, not applied).** `backend/db/migrations/2026-11-01_roll_numbers.sql` adds `enrollments.roll_no`, its length check, the unique partial index, and the function `join_class_with_roll(p_code text, p_roll text) returns jsonb` (SECURITY DEFINER, `set search_path = public, pg_temp`, execute for `authenticated` only). It calls the existing `join_class` (so its role checks and wrong-code lockout stay) and then stores the roll; a roll clash raises `roll_taken` and the whole join rolls back. Review it, then run it as described in [backend/db/README.md](backend/db/README.md). Assumptions it makes are listed A1 to A7 in its header (existing columns, what `join_class` returns, that it uses `auth.uid()`, that the function owner can update `enrollments`).

**Teacher screens.** Class detail: a **Roll** column (sorted numerically first, then letters), and "Class login" in the email column for class students. Overview > Student results shows "Roll 7 · Class login" under the name.

**Student Home.** The name shows as before; **Sign out** is in the header. A class-login student who already has a class sees "This login is for your class only" instead of the join form.

**Known limitations (step 5A)**
- A 6-digit PIN is guessable (1,000,000 combinations). Protection relies on Supabase's own sign-in rate limits; set them sensibly in the Supabase dashboard. Anyone who knows a class code and a roll number can try PINs.
- PIN reset and student removal are step 5B (below). They only work after the `manage-student` Edge Function is deployed.
- **No password recovery by email yet** (needs custom SMTP in Supabase). Independent learners who forget the password cannot reset it from the app.
- A failed join (wrong class code, roll taken) can leave an **unused auth user** behind. It is harmless but not cleaned up.
- A student in a **second class** needs a separate class login (new code + roll + PIN).
- Guessing class codes by signing up a new user each time bypasses `join_class`'s per-user lockout; only the Supabase sign-up rate limit slows it down.
- Supabase may refuse the default `.example` domain ("email address is invalid"). If so, set `VITE_CLASS_LOGIN_DOMAIN` to a domain you control (no mailbox needed) and rebuild. Changing it later locks existing class students out (their hidden address changes).
- Rolls with an inner space are rejected; use `-` or `/`.
- Verified on the real Supabase project after the roll-numbers migration was run (see "Reset a PIN or remove a student" below for the 5B checks done at the same time).

**Manual test list (real project, after running the migration)**
1. Teacher creates a class and copies the code.
2. Class student, first time: code + name + roll + PIN twice leads to Home with the name and the class card.
3. Sign out, then returning: code + roll + same PIN signs in (try lower-case code and `007` for roll 7).
4. Wrong class code on first-time sign-up: "That class code was not found." and not signed in.
5. A second student with the same roll in the same class (different PIN): "That roll number is already used in this class. Ask your teacher."
6. Returning with a wrong PIN, wrong roll or wrong code: the same single message each time.
7. Independent learner (email) still signs up and signs in; joins a class with code + roll from Home.
8. Teacher still signs in with email; class detail shows Roll and "Class login", never an email-like address for class students.
9. Mock mode (`VITE_USE_MOCK` not `false`): the old demo login and sample dashboards are unchanged.

### Reset a PIN or remove a student (step 5B)

BUILT as **files to review and deploy yourself** (real sign-in only; demo mode untouched). A class student who forgets their PIN, or a student who has left, is handled by the teacher on the class page. Changing someone else's password and deleting a login need Supabase's **service-role key**, which must never be in the app, so the work happens in a Supabase **Edge Function**.

| | |
|-|-|
| The function | `backend/functions/manage-student/index.ts` (Deno, one file). Deploy steps (dashboard or CLI): [backend/functions/README.md](backend/functions/README.md) |
| The service-role key | Supabase **injects** it into the function's environment. It is not in the repo, the app, any `.env` file, the docs or any log, and must not be copied anywhere. Keep "Verify JWT" on |
| The app side | `manageStudent()` in `app/src/lib/classes.ts` calls `supabase.functions.invoke('manage-student', ...)` with the teacher's own session. Teacher class page: `TeacherClassDetail.tsx` |
| Optional setting | Function secret `CLASS_LOGIN_DOMAIN` only if you changed `VITE_CLASS_LOGIN_DOMAIN` (the two must match) |

**What the teacher sees (class page, each student row)**
- **Reset PIN** (class-login students): confirm dialog, then one large copyable box: "Tell this student their new PIN. It is shown only once. They should write it down." The PIN is held in the page only until the teacher presses Done. Refused by the function for email learners.
- **Remove student** (every student), with a dialog that depends on the case: a class-login student is **deleted for good** with their quiz history and their roll becomes free; an email learner only **leaves this class** (account and quiz results stay). If the teacher cannot read a student's profile the dialog explains both cases. The list refreshes afterwards.
- Loading, errors and "function not deployed yet" (a 404 or a network failure) show a message inside the dialog; the page never crashes. Buttons are disabled while a request runs.

**Permission checks inside the function** (nothing in the request body is trusted; every failed check gives the same `403 Not allowed`): (1) a valid user session in the Authorization header; (2) that user has role `teacher` in `profiles`; (3) that user owns `class_id` (`classes.teacher_id`); (4) `student_id` is enrolled in `class_id`; (5) `student_id` is not the caller and its profile role is `student`. Then: `reset_pin` needs a class-login student (auth email ends with the hidden domain) and sets a random 6-digit PIN made with `crypto.getRandomValues` (never all the same digit or a run); `remove_student` deletes the enrolment rows and then the auth user for a class login (the rows are put back if the user cannot be deleted), or only this class's enrolment for an email learner. Only the action, teacher id and student id are logged.

**Small fixes in this step**
- Result screen: with real sign-in, "Your score has been sent to your teacher." only if the student is in at least one class; otherwise "Saved to your progress." The line "Sample result (mock mode)" no longer shows with real sign-in.
- Names (class first-time form and email sign-up): letters of any language (Urdu included), combining marks, spaces, `-`, `'` (straight or curly) and `.`, 2 to 60 characters after trimming, with at least one letter; anything else (digits, backtick, `<`, `;`, emoji) is refused. Tests in `app/tests/studentAuth.test.mjs`.
- `backend/db/audit_policies.sql`: read-only SELECTs that list the row-level security policies, grants and function rights for `profiles`, `classes`, `enrollments`, `attempts`, `models` and `quiz_questions`, so you can check who may update or delete what.

**Known limitations (step 5B)**
- A student's **existing sessions on other devices stay valid** until they expire after a PIN reset (the function cannot sign them out).
- **No rate limit on teacher actions** yet.
- **PIN reset and removal need the deployed function.** Until then the buttons show "not deployed yet".
- **No student self-service PIN change yet.**
- Removing a class-login student **permanently deletes their quiz history** (through the existing cascades). If your foreign keys do not cascade, the delete is blocked and the function says so without changing anything (assumptions are listed in `backend/functions/README.md`).
- Verified on the real Supabase project (see "Verified on the real project" below). Deno is not installed on the development machine, so local tests use a fake `supabase-js` in Node.

**Verified on the real project** (function deployed, `service_role` grants migration run):
- **Reset PIN:** the teacher gets a new 6-digit PIN once; the **old PIN fails** and the **new PIN works**.
- **Remove student:** a class-login student is removed and the **same roll can be registered again**; an **email learner** removed from a class **keeps the account** (and quiz history).
- **Names:** a **Unicode (Urdu) name is accepted** and a name with a **backtick is refused**.
- **Column privileges checked:** students **cannot update `profiles.role`** or **`classes.teacher_id`**.

**Manual test list (to repeat after changes)**
1. Deploy `manage-student` (dashboard or CLI) and keep Verify JWT on.
2. Teacher opens a class, presses **Reset PIN** for a class student, confirms: a 6-digit PIN appears once; the student signs in with the new PIN, and the old PIN no longer works.
3. A second teacher cannot reset a PIN or remove a student of the first teacher's class (call the function with that teacher's session: 403).
4. Reset PIN is not offered for an email learner (and the function refuses it).
5. Remove a class-login student: confirm; they disappear, cannot sign in, and a new student can register the same roll.
6. Remove an email learner: only the class place goes; they can still sign in and are now independent.
7. Stop the function (or use the wrong name): the dialog shows the "not deployed" message and nothing breaks.
8. Result screen: an independent learner sees "Saved to your progress."; a class student sees the teacher line; no "Sample result" line with real sign-in; mock mode still shows it.
9. Names: an Urdu name is accepted; a name with a backtick or digit is refused (class form and email sign-up).
10. Run `backend/db/audit_policies.sql` in the SQL Editor and read the policies and grants.

### Lessons learned (step 5B): grants for every role

After the default table grants were revoked (hardening), the `manage-student` function failed: the log showed outcome `error:profile`, because the function's `service_role` client had **no table privileges**. Bypassing Row Level Security does not give table access; the role still needs `GRANT`. It was fixed by `backend/db/migrations/2026-11-01_service_role_grants.sql`, which follows least privilege: `usage` on schema `public`, `select` on `profiles` and `classes`, and `select, insert, delete` on `enrollments` (nothing else). The service-role key exists only inside Edge Functions, never in the browser.

**Lesson:** after **any** `REVOKE`, verify grants for **every** role (`anon`, `authenticated`, `service_role`), not only the ones the browser uses. `backend/db/audit_policies.sql` (blocks 3 and 4) lists them.

### The assistant's name (Chirag)

The AI assistant is called **Chirag**. The name lives in one constant, `ASSISTANT_NAME` in `app/src/config.ts`, and is used by the Ask screen (header, first greeting, input placeholder, typing indicator label) and by the "Ask Chirag" button in the Viewer. To rename it, change that one line. Internal names are **not** renamed: the `/ask` route, the `role: 'tutor'` and `bubble tutor` names in the code and CSS, file names and mock data keys.

### Layout and responsive rules

All student screens use **one** layout component, `components/StudentShell.tsx`. It takes a `tone` (`light`, `dark`, `camera` or `stage`), an optional `bottomBar` (the tab bar) and optional `decor` (such as the Login rings).

| Width | Behaviour |
|-------|-----------|
| 480 px or less (phone) | The screen fills the whole viewport, edge to edge, using `100dvh` so mobile browser bars do not cut it off |
| 481 px or more (tablet, laptop) | One centred column, `max-width: 430px`, full height, on a dark page (`#0B1624`) with a subtle border and shadow |

More rules (also in [CLAUDE.md](CLAUDE.md)):

- Content scrolls vertically **inside** the column. The bottom tab bar stays fixed at the bottom of the column.
- Decorations are clipped to the column, not the window.
- Safe areas: `viewport-fit=cover` is set in `index.html`; headers and bottom bars use `env(safe-area-inset-top)` and `env(safe-area-inset-bottom)`.
- Landscape phones (height under 500 px): the content scrolls, and the tab bar shrinks to 56 px with its icon and label side by side.
- No horizontal scroll anywhere.
- Teacher routes do **not** use `StudentShell`. They are full-width and desktop-first (BUILT, step 1C). The dashboard uses `components/TeacherLayout.tsx`: a dark sidebar on wide screens, and on screens 900 px wide or less a top bar with a menu button. The results table scrolls sideways inside its card, so the page never scrolls sideways. The projector page is a single full-width page with the same wrapping rules.

### ModelStage, HeartViewer and the 3D models

`components/ModelStage.tsx` draws the 3D area. It is used by the student Viewer and by the teacher projector. Its props did not change when the real heart was added:

```ts
interface ModelStageProps {
  model: ModelInfo          // from getModel (title, glbUrl, hotspots ...)
  parts: ContentPart[]      // from getContent (id, names, texts, colour)
  selectedPartId: string    // which part is highlighted
  onSelectPart: (partId: string) => void
}
```

Which component draws the model:

| Model | Drawn by | Status |
|-------|----------|--------|
| Heart | `HeartViewer` (real `heart.glb` in `<model-viewer>`) | BUILT (step 2C), checked on a laptop only |
| Carbon atom, DC motor, computer board | `Stage3D` (a lit, shaded stand-in drawn as SVG by `scene3d.ts`, turn by dragging, zoom with pinch or wheel) | BUILT stand-ins, real `.glb` files PLANNED |
| Anything else, or if the heart cannot load | The flat SVG heart (kept as the fallback) | BUILT |

The screens only know the four props above. They do not know how the 3D is drawn.

**HeartViewer (step 2C).** It loads `<model-viewer>` with a dynamic `import()` only when the heart is shown. In mock mode the model is the local file `${BASE_URL}models/heart.glb`; in real mode it is the `glbUrl` from `GET /models/{id}` (`api.ts` was not changed). Settings: camera controls on, auto-rotate off, `touch-action: pan-y` (vertical swipes still scroll the page), neutral lighting, transparent background, no interaction prompt. A small spinner shows while it loads. If the `.glb` fails to load or WebGL is not available, the flat heart is shown instead and one console warning is logged.

**Part mapping.** One constant, `HEART_PART_TO_MESH` in `HeartViewer.tsx`, maps content part ids to mesh names inside `heart.glb`. The heart has **9 selectable parts** (the first four are the original ones). Before trusting the mapping, each mesh was rendered on its own (and again with everything else made see-through) and checked by eye (step 2D):

| Content part id | Mesh in `heart.glb` | What the mesh looks like |
|-----------------|---------------------|--------------------------|
| `veins` | `Veins` | Thin blue-white vessels on the surface of the heart (the cardiac veins) |
| `pulmonary-trunk` | `Pulmonary_trunk` | The short, thick vessel at the top front |
| `valves` | `Valves` | A small cluster at the root of the great vessels, **inside** the heart |
| `aorta` | `Aorta` | The large arch and the vessel running down the back |
| `heart-muscle` | `Hart_basis` | The main muscle body of the heart |
| `coronary-vessels` | `Arteries2` | Red branching vessels on the surface |
| `av-valves` | `Avvalves` | Leaflets with thin strings, between the chambers, **inside** the heart |
| `atrial-appendage` | `Heartear` | The small ear-shaped pouch |
| `ligament` | `Ligament` | The thin yellow cord between the aorta and the pulmonary trunk |

A content part id that is not in the table gets no highlight and no label (the viewer just keeps the normal look).

**Selecting.** When the selected part changes (chip tap or tap on the model), that mesh gets a teal glow (`#14B8A6` at 40% strength), the other meshes get 40% darker, and the camera moves halfway toward the part and zooms in slightly, smoothly. A tap on the model uses `materialFromPoint`; a drag (more than 6 px) is ignored, so turning the heart never changes the selection. The two valve meshes sit inside the heart, so they cannot be tapped (or seen glowing); use their chips.

**Floating labels (step 2D).** Each of the 9 parts has a label (the part's English name and a dot in the part colour) made with a `<model-viewer>` hotspot (`slot="hotspot-<partId>"`). The label is anchored at the **centre of the mesh**, worked out once from the mesh's `POSITION` min and max in the `.glb` JSON (`glbSplit.ts` already reads it).
- The **selected part's label is always shown**. A **Labels** button in the corner of the stage turns on all labels; off by default and kept in component state only (nothing is saved).
- Labels hide when their part faces away from the camera, using `<model-viewer>`'s own hotspot visibility (`data-visibility-attribute`). The direction each label faces is found once after load by looking for the part's own surface next to its anchor; the two inside valve meshes use the direction "away from the middle of the heart".
- Labels never block taps (`pointer-events: none`), use 12 px text, are kept inside the stage, and are moved apart when they would overlap.
- Labels are English only for now: the Urdu toggle is not passed down to the stage.

**Why `glbSplit.ts` exists.** `heart.glb` has only two materials: one called `Veins` is shared by eight meshes, and `Ligament` has its own. So a tap or a highlight on "one material" would hit every shared mesh. `glbSplit.ts` reads the `.glb`, copies the shared material once per mesh (named after the mesh) in the JSON part of the file, and gives `<model-viewer>` a blob URL. The binary data is not touched and **the file on disk is never changed**. A `.glb` that already has one material per part passes through unchanged. The only network request is the `.glb` itself.

**How to add a new `.glb`:**

1. Export a plain `.glb`. **Do not compress it with meshopt or draco** (the viewer would have to download decoder files from the internet, and this app makes no extra network calls).
2. Keep it **under 3 MB** (heart.glb is 1.1 MB).
3. Give every part its own **named mesh** (node). Names must be unique. A shared material is fine (`glbSplit.ts` splits it), but the mesh names matter.
4. Put the file in `app/public/models/` (mock mode) or serve it from Storage (real mode, `glbUrl`).
5. Add a part-id to mesh-name table for the model (today `HEART_PART_TO_MESH`; copy the idea for the new model), make sure every content part id you want selectable is in it, and check each mapping by rendering the mesh on its own.
6. Check the licence and the author and write them down before the final demo.

### Design tokens

Defined as CSS variables in `app/src/styles.css`.

| Token | Value | Use |
|-------|-------|-----|
| `--ink` | `#0E1B2C` | Dark background, text on teal |
| `--primary` | `#0F766E` | Main brand colour, buttons, active tab |
| `--teal` | `#14B8A6` | Accent, shutter, primary button on dark |
| `--amber` | `#F59E0B` | Framing box, warnings |
| `--heart` | `#D6304A` | Heart / Biology icon colour |
| `--bg` | `#F4F7FA` | Light page background |
| `--card-border` | `#E3E9F0` | Card and chip borders |
| `--text` | `#12263A` | Body text |
| `--muted` | `#5B6B7D` | Secondary text |
| `--dark-muted` | `#B8C7D9` | Secondary text on dark |
| `--dark-faint` | `#8DA2BA` | Faint text on dark |
| `--dark-field` | `#15263B` | Input background on dark |
| `--dark-border` | `#2B3F57` | Input border on dark |

Other fixed colours: page behind the column `#0B1624`, camera screen `#0A121C`, viewer background gradient `#16283F` to `#0E1B2C`.

| Font | Use | Weights |
|------|-----|---------|
| Plus Jakarta Sans | All English UI text | 400, 600, 700, 800 |
| Noto Nastaliq Urdu | All Urdu text (class `.urdu`) | 400, 600 |

Spacing is hand-written in CSS (screen side padding 24 to 28 px, card radius 16 px, buttons 52 to 54 px high). The reference screens are in `docs/ui-preview/` (read-only).

### Mock data shapes

The mock data in `app/src/mock/data.ts` has exactly the shape of the responses in [docs/API.md](docs/API.md); the TypeScript types are in `app/src/types.ts`. All names and scores are sample data. The Biology sample (heart) is in `data.ts`. The Chemistry (`carbon-atom`), Physics (`dc-motor`) and Computer Science (`computer-hardware`) samples are in `app/src/mock/subjects.ts`, in the same shapes, each with four parts, a 5-question quiz (its answer key is in `answerKey.ts`) and mock tutor answers (in `server.ts`). **Their chapter names, figure numbers and page numbers are sample placeholders**: replace them with the real STBB book references when the content is checked. Main shapes:

```ts
Me             { uid, name, role, classLevel, classId }
HomeData       { student: { name, classLevel }, subjects: [{ id, name, examples }], recent: [{ modelId, title, subject, chapter }] }
RecognizeResult  { status: 'ok', modelId, label, confidence, matchedBy, figure } | { status: 'not_found', reason, tip }
ModelInfo      { id, title, titleUr, subject, classLevel, chapter, glbUrl, glbExpiresAt, glbSizeBytes, version, hotspots }
ModelContent   { modelId, source, defaultPartId?, parts: [{ id, nameEn, nameUr, textEn, textUr, audioEnUrl, audioUrUrl, color }] }
AskAnswer      { answer, lang, grounded, sources: [{ book, chapter, page }] }
Quiz           { quizId, modelId, questions: [{ id, text, options: [{ id, text }] }] }     // no correct answers
QuizSubmitResult { score, total, results: [{ questionId, correct, correctOptionId, topic }], savedResultId }
TeacherClasses { classes: [{ id, name, subject, studentCount }] }
TeacherResults { summary, rows: [{ studentName, modelId, score, total, label }], weakTopics }
```

The mock heart has **nine parts**: Veins, Pulmonary trunk, Valves, Aorta (the part selected first), Heart muscle, Coronary vessels, AV valves, Atrial appendage, Arterial ligament. The mock quiz has 5 heart questions. There are two mock classes (9-A and 9-B, Biology).

**The quiz answer key is private to the mock.** It lives in `app/src/mock/answerKey.ts` and is read only by `app/src/mock/server.ts` (the fake server). Screens never import it, and `getQuiz` never returns correct answers.

### How `api.ts` works

`app/src/api.ts` is the **only** file that talks to a backend. Screens import its functions and never call `fetch` themselves. It follows [docs/API.md](docs/API.md) (aligned in step 1C).

- `VITE_USE_MOCK`: mock mode is on unless the value is exactly `false`. `USE_MOCK` is exported so a screen can show "Sample data".
- `VITE_BACKEND_URL`: real requests go to `${VITE_BACKEND_URL}/api/v1<path>`.
- `getAuthToken()`: a **stub** that returns `null`. When it returns a token, `api.ts` sends `Authorization: Bearer <token>`. The planned recognition and tutor server will get the Supabase access token here (real sign-in itself already uses the Supabase client in `app/src/lib/`).
- Errors: a non-2xx response body `{"error": {"code", "message"}}` becomes a typed `ApiError` with `code` (`invalid_request`, `invalid_image`, `unauthorized`, `forbidden`, `not_found`, `too_large`, `rate_limited` or `server_error`) and `status`. A network failure becomes `server_error`.
- `recognize` (real mode): the photo is resized to 1024 px (longest side) and re-encoded as JPEG before upload; a photo that cannot be read gives `invalid_image`, and one over 5 MB gives `too_large`.
- In mock mode every function waits 350 ms (the tutor 900 ms, so the typing indicator is visible) and returns sample data. The mock `submitQuiz` and `askQuestion` call the fake server in `mock/server.ts`.

| Function | Mock behaviour | Real endpoint (real mode) |
|----------|----------------|---------------------------|
| `login(email, password)` | **Mock only.** Returns a mock token for any input. Real sign-in uses the Supabase Auth SDK (step 4D) and does not go through `api.login`; there is no backend login endpoint | none |
| `getMe()` | Sample student Ayesha, Class 9, class `9a` | `GET /me` |
| `getHomeData()` | Sample home data | `GET /home` |
| `listModels(params)` | The heart only, filtered by `subject` and `classLevel` | `GET /models` |
| `recognize(photo, { mockFail? })` | `ok` for the heart (confidence 0.94, `figure` "Fig 9.4"), or `not_found` with a tip if `mockFail` is true | `POST /recognize` (multipart, field `photo`) |
| `getModel(id)` | The heart model. Any other id gives `not_found` | `GET /models/{id}` |
| `getContent(id)` | The heart parts (English and Urdu) and source. Any other id gives `not_found` | `GET /models/{id}/content` |
| `askQuestion({ modelId, partId?, question, lang })` | Grounded answers with a source for three sample topics (aorta wall, valves, arteries and veins) in English or Urdu; anything else returns `grounded: false` and a "could not find this in your textbook" answer. An empty question gives `invalid_request` | `POST /ask` |
| `getQuiz(id)` | The 5 heart questions, **no correct answers** | `GET /models/{id}/quiz` |
| `submitQuiz(quizId, answers)` | The fake server marks the answers with its private key and returns per-question results. A malformed body gives `invalid_request`; an unknown quiz gives `not_found` | `POST /quizzes/{quizId}/submit` |
| `getTeacherClasses()` | Two sample classes | `GET /teacher/classes` |
| `getTeacherResults({ classId?, modelId? })` | Sample results for the chosen class | `GET /teacher/results` |

The mock server does **not** save quiz results, so the teacher dashboard numbers do not change when a student submits a quiz.

### Urdu and language handling

- There is **no i18n library**. English and Urdu text both come from the data (`name` / `nameUr`, `description` / `descriptionUr`).
- The Viewer has an **EN / اردو** toggle. In Urdu mode the part name and explanation are shown in Urdu only.
- Urdu text uses the `.urdu` class: font Noto Nastaliq Urdu, `direction: rtl`, `dir="rtl"` and `lang="ur"` on the element, and a roomy line height (about 2.3 on the explanation) so the tall script is not clipped.
- Both fonts are bundled by `@fontsource`, so they work offline.
- The app's own labels (buttons, hints, headings) are **English only** today. Translating the interface is TBD.
- Voice-over: the audio button reads the selected part aloud in the chosen language. BUILT for the Electricity generator only (step 3A, see below). The other models have no recordings yet, so for them the button does nothing.

### Voice-over (step 3A)

The audio button next to the part name reads the **selected part** aloud, in **English or Urdu** depending on the EN / اردو toggle. BUILT for the **Electricity generator (Physics) only**: 5 parts x 2 languages = 10 files. The other models keep `audioEnUrl` and `audioUrUrl` as `null`.

| Part | Files in `app/public/audio/generator/` |
|------|-----------------------------------------|
| Magnet, Coil, Slip rings, Brushes, Bulb | `magnet-en.mp3`, `magnet-ur.mp3`, `coil-en.mp3`, `coil-ur.mp3`, `slip-rings-en.mp3`, `slip-rings-ur.mp3`, `brushes-en.mp3`, `brushes-ur.mp3`, `bulb-en.mp3`, `bulb-ur.mp3` |

The files are about 585 KB in total (each 48 to 79 KB, 8 to 13 seconds, mono). The speech is **made by a computer voice** (free `edge-tts`, no API key): English `en-US-AriaNeural`, Urdu `ur-PK-UzmaNeural` (fallbacks `en-GB-SoniaNeural` and `ur-PK-AsadNeural`). It reads the existing `textEn` and `textUr`; the text was not rewritten.

How the button behaves (`screens/student/Viewer.tsx`):
- **Tap** = play the selected part in the current language. **Tap again** = stop. The button shows the real state (`onended`, `onpause`, `onerror`).
- Choosing another part, switching EN / اردو, or leaving the screen **stops** the voice.
- Sound starts **only after a tap**, never by itself (phones require this).
- One `HTMLAudioElement` is reused for all parts.
- If the mp3 cannot be loaded or played, it falls back silently to the browser's own speech (`speechSynthesis`, `en-US` or `ur-PK`) with the same text. If that fails too, nothing happens: no alert, no crash.
- A part with no audio URL (every model except the generator): the button does nothing and shows no error.

**How to make the files again** (needs an internet connection while it runs; nothing is sent except the part text). From the `app/` folder:

```powershell
pip install edge-tts
python tools/make_voice.py
```

`python tools/make_voice.py --list` only prints the texts. The script reads the texts from `src/mock/subjects.ts` (`generatorContent`), so after you change a text, run it again and the mp3 files are overwritten. To add voice for another model, add its content constant name to `CONTENT_CONST` in `tools/make_voice.py`, run it, and set the `audioEnUrl` and `audioUrUrl` of its parts (the path is `/audio/<model>/<partId>-en.mp3`).

### Accessibility and tap targets

- Every tappable element is at least **44 x 44 px**. Hotspots are 44 px buttons around a smaller visible dot.
- Inputs use a font size of at least 16 px (this also stops iOS-style zoom on focus).
- No hover-only behaviour.
- Icon-only buttons have `aria-label`; toggle buttons use `aria-pressed`; the Fetching progress bar has `role="progressbar"` and the status line is `aria-live`.
- The pulsing step animation and the progress transition are turned off when the user prefers reduced motion.
- Decorative SVGs are `aria-hidden`; the figure drawings have text labels.

---

## 8. Environment variables

**Never put real values in this file, in git, or in chat.** Real values live only in `.env` files, which are in `.gitignore`. Only `.env.example` files (placeholders) are committed.

### App (`app/.env`)

| Name | Status | Meaning | Example placeholder |
|------|--------|---------|---------------------|
| `VITE_USE_MOCK` | BUILT (1A) | `true` uses mock data. Set to `false` to call the real backend | `true` |
| `VITE_BACKEND_URL` | BUILT (1A) | Backend origin, no trailing slash. When the contract is applied the code will add `/api/v1` | `http://localhost:8000` |
| `VITE_RECOGNITION_URL` | BUILT (P7b) | Address of the photo recognition server, used **only** by the scan and only with real sign-in on. Empty = colour matcher (keep it empty on Vercel). `/recognition` = through the Vite dev server on this laptop. Any other address must be https, because the sign-in token is sent to it | `/recognition` |
| `VITE_SUPABASE_URL` | BUILT (4D) | Supabase project URL. With the next value and `VITE_USE_MOCK=false` it switches on real sign-in | `https://your-project.supabase.co` |
| `VITE_SUPABASE_ANON_KEY` | BUILT (4D) | The **public** anon / publishable key. Never the secret (admin) key | `your-public-anon-key` |
| `VITE_CLASS_LOGIN_DOMAIN` | BUILT (5A) | Optional. The domain of the hidden login address class students get (never shown or mailed). Empty = built-in default `students.taleem360.example`. Change it only if Supabase refuses the default ("email address is invalid") | *(empty)* |
| `VITE_FIREBASE_API_KEY` | NOT USED (superseded by Supabase) | Firebase web config for Auth, Firestore and Storage | `your-firebase-api-key` |
| `VITE_FIREBASE_AUTH_DOMAIN` | NOT USED (superseded by Supabase) | Same | `your-project.firebaseapp.com` |
| `VITE_FIREBASE_PROJECT_ID` | NOT USED (superseded by Supabase) | Same | `your-project-id` |
| `VITE_FIREBASE_STORAGE_BUCKET` | NOT USED (superseded by Supabase) | Same | `your-project.appspot.com` |
| `VITE_FIREBASE_MESSAGING_SENDER_ID` | NOT USED (superseded by Supabase) | Same | `your-sender-id` |
| `VITE_FIREBASE_APP_ID` | NOT USED (superseded by Supabase) | Same | `your-app-id` |

Anything starting with `VITE_` is visible to anyone who opens the app, so it must never be a secret. The Supabase anon key is public by design: what it may do is limited by Row Level Security in the database. The **service-role key must never** be in the app, a `VITE_` variable, Vercel, a `.env` file or the repository.

### Backend (`backend/.env`; the two Supabase values are BUILT in P7b, the rest PLANNED)

| Name | Meaning | Example placeholder |
|------|---------|---------------------|
| `GEMINI_API_KEY` | Key for Gemini. **Secret** | `your-gemini-api-key` |
| `SUPABASE_URL` | BUILT (P7b), required. Supabase project URL, used to check who is signed in. Without it the recognition server does not start | `https://your-project.supabase.co` |
| `SUPABASE_ANON_KEY` | BUILT (P7b), only if the server asks for it at start: the **public** anon / publishable key, for projects that sign logins with a shared secret. Never the service-role key (the server refuses to start with it) | *(empty)* |
| `CHROMA_PATH` | Folder where ChromaDB stores its data (only if ChromaDB is chosen) | `./chroma_db` |
| `ALLOWED_ORIGINS` | Comma-separated list of allowed web origins for CORS | `http://localhost:5173` |

The recognition server reads only the two Supabase names, from `backend/.env` (template: `backend/.env.example`). Its other settings are in `backend/app/config.py`.

### Supabase Edge Function environment (BUILT, step 5B)

`SUPABASE_URL`, `SUPABASE_ANON_KEY` and `SUPABASE_SERVICE_ROLE_KEY` are **injected by Supabase** into every Edge Function. You do not set them, copy them or commit them. The only value you may set yourself is the optional function secret `CLASS_LOGIN_DOMAIN` (it must match `VITE_CLASS_LOGIN_DOMAIN`). See [backend/functions/README.md](backend/functions/README.md).

### Root `.env.example` (BUILT, step 0; names updated in Docs-1b)

The root file lists the same placeholder names as the two tables above: the `VITE_*` variables for the app (copy them into `app/.env`) and the backend variables (copy them into `backend/.env`). It contains placeholders only.

---

## 9. Backend integration

### Rules

- The React app talks to the backend **only** through `app/src/api.ts`. No screen calls `fetch`.
- Mock data first: every feature is built and checked on mock data before a backend exists.
- Base URL: `${VITE_BACKEND_URL}/api/v1`. The version is in the path.
- Auth (planned recognition and tutor server): the signed-in person's **Supabase access token** (JWT) in `Authorization: Bearer <token>` on every endpoint except `GET /health`. The role (`student` or `teacher`) comes from `profiles`. Teacher endpoints return 403 to students.
- Login is done by the Supabase Auth SDK in the app (BUILT, steps 4D and 5A), not by a backend endpoint. Supabase calls (login, classes, attempts, dashboards, `manage-student`) live in `app/src/lib/*`; `api.ts` keeps the contract for the planned recognition, tutor and content server.
- Requests and responses are JSON, except the photo upload (`multipart/form-data`).
- Errors use one format for every non-2xx response:

```json
{ "error": { "code": "not_found", "message": "Model 'xyz' does not exist." } }
```

  Codes: `invalid_image`, `invalid_request` (malformed body), `too_large`, `unauthorized`, `forbidden`, `not_found`, `rate_limited`, `server_error`. A "diagram not recognised" result is a normal `200` with `"status": "not_found"`.
- **CORS:** the backend allows only the origins in `ALLOWED_ORIGINS` (the dev server and the real dashboard origin). The Android app runs from a Capacitor origin, which must be added to the list (exact value TBD in step 7).

### Switching from mock to real

1. Start the backend. **This is for the future full backend, not for the recognition server.** `VITE_BACKEND_URL` turns off the sample data for every screen, and only `/health` and `/recognize` exist today. For the scan use `VITE_RECOGNITION_URL` (section 6, "Test the recognition server on a phone").
2. In `app/.env` set:

```text
VITE_USE_MOCK=false
VITE_BACKEND_URL=http://localhost:8000
```

3. Restart `npm run dev` (Vite reads `.env` at start).

No screen code changes. That is the point of `api.ts`. Step 4 will first align `api.ts` with the contract (see the gaps below).

### Known gaps: current real-mode `api.ts` versus the contract

Step 1C aligned `api.ts` and the mock data with [docs/API.md](docs/API.md). **Fixed in step 1C:** the `/api/v1` prefix, every path and request or response shape in the contract, the `invalid_request` code and the typed `ApiError`, the `Authorization` header hook, the 1024 px JPEG resize for photos, `getMe` with `classId`, `listModels`, `getTeacherClasses`, `classId` in `getTeacherResults`, parts moved from `getModel` to `getContent`, and the quiz answer key moved out of the data the screens see. The invented `POST /auth/login` is removed.

**What is still different or untested:**

1. **Real mode has never run against a backend.** No backend exists yet, so every real-mode call is untested.
2. **The token goes only to the recognition server (P7b).** `getAuthToken()` still returns `null` (stub) for the planned tutor and content server at `VITE_BACKEND_URL`.
3. **`api.login` is mock only.** There is no endpoint for it; real sign-in uses the Supabase Auth SDK (step 4D). `GET /health` has no function in `api.ts`.
4. **The Fetching screen still sends an empty placeholder blob.** In real mode `recognize` would reject it with `invalid_image` until the real camera photo is wired in (a later step). The resize helper (`createImageBitmap` and a canvas) is untested on real photos and in Android WebView.
5. **One addition to the contract:** `GET /models/{id}/content` may include an optional `defaultPartId` (the part selected first in the viewer). It is documented in `docs/API.md` as an addition; if the backend does not send it the viewer selects the first part.
6. **Screens use generic error messages.** Only the Ask screen treats `rate_limited` differently. Other codes (`unauthorized`, `forbidden`) are not handled yet; step 5 should send an unauthorised user to the login screen.
7. **Unused or action-less pieces:** `listModels` has no screen yet (Model library is not built); "Start class quiz on this model" on the projector has no endpoint and only returns to the dashboard; the teacher's "Student results" and "Classes" sidebar items only scroll to a section.
8. **The mock server is simple.** The tutor knows three sample topics, the mock does not save quiz results, and `savedResultId` is fake.
9. **heart.glb author and license unknown - must be credited or replaced before the final demo.**
10. **The real heart is untested on a phone.** Step 2C was checked on a laptop (Chrome with software WebGL). Speed in Android WebView on a Redmi 12C, and real touch pinch and drag, are not tested.
11. **Only the heart is a real model.** The atom, DC motor and computer board are still `Stage3D` stand-ins until their `.glb` files exist.
12. **Real mode for the model URL is untested.** In real mode the heart uses `glbUrl` from `GET /models/{id}` and downloads it with `fetch`, so the file host must allow it (CORS).
13. **Content for the 5 new heart parts (and their Urdu) was written from general anatomy, not from the textbook: verify against Class 9 Biology Ch 9 and ask the teacher.** (Heart muscle, Coronary vessels, AV valves, Atrial appendage, Arterial ligament.)
14. **The mesh called `Veins` is the thin cardiac veins on the surface of the heart, not the great veins** (vena cava, pulmonary veins), which are not in this model. The text of the existing "Veins" chip ("Vessels that carry blood back to the heart") is general, so check that it fits what students see.
15. **Labels are approximate.** A label sits at the centre of its mesh's box, which can be away from the visible part (the aorta's centre is inside the heart body). A label also hides once its part faces away from the camera as it was first seen, even if another side of the part is visible (the aorta is visible from the back but its label hides). The two inside valve meshes cannot be seen or tapped.
16. **Voice-over is a computer voice and only for the Electricity generator (Physics).** Listen to the Urdu files before showing them: check how "Coil", "Slip rings", "Brushes" and "Bulb" are pronounced (they are English words written in Urdu letters). A human recording can replace any file with the same name. Not yet tested on a real iPhone or Android phone.
17. **Real sign-in (step 4D) was first tested with a local stand-in, and now runs on the real Supabase project** (live site, three login types). Home subjects, models, the tutor and the quiz content are still sample data; classes, quiz results and dashboards are real (4E, 4F).
18. **Email confirmation must stay off** in Supabase for now: with it on, sign-up returns no session and the app tells the person to confirm their email and sign in.
19. **Dev-only console warnings.** In `npm run dev` the console shows two Lit warnings from `<model-viewer>` (dev build notice, and a property set after load). They do not appear in the production build.
20. **Classes: names are hidden by the database rules (step 4E).** A teacher sees "Name not available" for students, and a student does not see the teacher's name. See "Classes and join codes" in section 7 for the proposed SQL. The exact column names and what `create_class` / `join_class` return were assumed (see the table there) and are read defensively; they have not been checked against the real database.
21. **Classes (4E) now run on the real project** (class created, joined, shown on the teacher dashboard in the live end-to-end check). The wrong-code lock message is matched by text ("too many", "attempt") in `joinErrorKind`; if you reword the message in the database, update it there.
22. **The seed file (4G) was written from the mock data and is part of the live data** (the live check saved a quiz attempt for a seeded model). `glb_path` is NULL for three models, and Urdu question text, explanations and question topics are not in the database yet.
23. **Quiz marking is still client-side (step 4F).** The quiz and its answer key are the sample data in the browser, so the score saved to `attempts` is whatever the device sends. It is checked only for `0 <= score <= max_score`. Real marking has to move to the server (a function that reads `quiz_questions`, marks the answers and writes the attempt), and students must not be able to read `correct_index`.
24. **Step 4F (attempts and dashboards) was first tested with a local stand-in and then checked live:** a class student's quiz was saved and shown on the teacher dashboard. A missing read policy for teachers is silent (they just see "No quizzes yet"), so check the dashboard shows the student you expect. The rule (50 and 75) is a first guess; adjust `WEAK_BELOW` and `STRONG_AT_LEAST` in `lib/insights.ts`.
25. **Step 5A (class login) is verified on the real Supabase project** after `backend/db/migrations/2026-11-01_roll_numbers.sql` was run (class-student sign-up and sign-in with code, roll and PIN). Its assumptions A1 to A7 are in the file header. If the migration is not run, first-time class sign-up shows "Joining with a roll number is not ready yet" and signs the person out. See "Identity model and class login (step 5A)" in section 7 for the limitations.
26. **Step 5B (reset PIN, remove student) is verified on the real Supabase project** (see the verified list under step 5B in section 7). Deno was not available locally, so the function was first tested in Node against a fake `supabase-js` (16 checks) and then deployed and tested for real. It needed the `service_role` grants migration (see "Lessons learned" under step 5B).

---

## 10. API reference summary

`/health` and `/recognize` are **BUILT on the laptop only** (P7a; login check and app connection in P7b). All other endpoints in this table are **PLANNED**. Every one is mocked in `api.ts` today, and every `api.ts` function already follows this contract. This table is **not** the Supabase part: tables, functions and the Edge Function that are already built are in [section 13](#13-data-model). Base URL `${VITE_BACKEND_URL}/api/v1`. Full details, request and response examples: **[docs/API.md](docs/API.md)**.

| Method | Path | Auth | Purpose | `api.ts` function | Status |
|--------|------|------|---------|-------------------|--------|
| GET | `/health` | none | Liveness and version | none (not needed by a screen) | BUILT (P7a, laptop only) |
| GET | `/me` | student or teacher | Current user, role, class level and class id | `getMe` | PLANNED |
| GET | `/home` | student | Home screen data | `getHomeData` | PLANNED |
| GET | `/models?subject=&classLevel=` | student or teacher | List models | `listModels` | PLANNED |
| POST | `/recognize` | any signed-in person (P7b; the student role is not checked yet) | Photo to model id | `recognize` | BUILT (P7a, P7b, laptop only) |
| GET | `/models/{id}` | student or teacher | Model info and signed `.glb` URL | `getModel` | PLANNED |
| GET | `/models/{id}/content` | student or teacher | Part texts (English, Urdu), audio URLs | `getContent` | PLANNED |
| POST | `/ask` | student | AI tutor answer from the textbook | `askQuestion` | PLANNED |
| GET | `/models/{id}/quiz` | student | 5 questions, no answers | `getQuiz` | PLANNED |
| POST | `/quizzes/{quizId}/submit` | student | Mark quiz, save result | `submitQuiz` | PLANNED |
| GET | `/teacher/classes` | teacher only | The teacher's classes (ids used as `classId`) | `getTeacherClasses` | PLANNED |
| GET | `/teacher/results?classId=&modelId=` | teacher only | Class results (`classId` comes from `/teacher/classes`) | `getTeacherResults` | PLANNED |
| none | `/teacher/projector?model=<id>` (a screen, not an endpoint) | teacher | Client-only projector view | none | PLANNED |

Rate limit: 20 photos per minute per user on `/recognize` (BUILT, P7b). Planned: 30 per minute on `/ask`.

---

## 11. Recognition pipeline (local server BUILT, hosting PLANNED)

Goal: given one photo, say which registered textbook diagram it shows, or say "not found". A research notebook (P6) and a server that runs only on the laptop (P7a) are built, see below. The numbered list is the full target design; the server does steps 2, 3 (it uses the single best match), 5 (without the geometric check) and 7. Steps 4 and 6 are not built.

1. **Reference images.** For each diagram we keep one or more clean reference images in `content/references/`, listed in the registry (see [section 13](#13-data-model)).
2. **Embeddings.** Each reference image is turned into a vector with DINOv2-small or CLIP (we choose by testing on our own photos). The vectors are stored in an index.
3. **Search.** The uploaded photo (resized to a longest side of 1024 px) gets a vector. We find the **top 5** closest references.
4. **Geometric verification.** For the best candidates we match ORB or SIFT keypoints between the photo and the reference and run **RANSAC** to check that the two images really share the same layout. This stops "looks similar" mistakes.
5. **"Not found" rule.** If the best candidate has low similarity, or the geometric check fails, the server returns `status: "not_found"` with a tip. It never guesses. Exact thresholds are TBD and will be set from test results.
6. **Optional caption OCR.** Reading a caption such as "Fig 9.4" can add a clue or break a tie. Optional, only if testing shows it helps.
7. **Result.** On success the server returns the model id, label, confidence, which method matched (`matchedBy`) and the figure name.

**Target:** at least **90% top-1 accuracy on our own test photos** (photos of the real textbook pages taken with the target phone in normal classroom light, kept in `content/test_photos/`). This is a **goal, not a result**. No measurement on paper exists yet; the notebook has only been run on setup photos of a laptop screen, which do not count.

**Evaluation script plan:** `backend/scripts/` will get a script that runs every test photo through the pipeline and prints top-1 accuracy, top-5 accuracy, the not-found rate and a list of wrong answers, so thresholds can be tuned.

**Risks:** blurry or dark photos; glare on glossy pages; photos that cut off part of the figure; diagrams that look alike across chapters; needing permission to use the textbook images; only registered diagrams can ever be recognised.

### Recognition server (P7a and P7b, laptop only)

`backend/app/` is a small FastAPI server that does what the notebook's **Average, version B** does: DINOv2-small and CLIP ViT-B/32, white padding to a square, no centre crop, average of the two scores, and the locked "not found" cutoff (0.7247).

> **This server is still for the laptop only.** It listens on `127.0.0.1`. The login check and a limit per person are built (P7b), but before it goes online it still needs a host with enough memory, https, a check of the student role and a rate limit that survives a restart. The live site does **not** use it.

**Set up once** (PowerShell, Python 3.11, about 700 MB of AI models are downloaded into `backend/venv/`, no key needed):

```powershell
cd backend
py -3.11 -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
.\venv\Scripts\python scripts\download_models.py
```

**Start it** (stop with Ctrl+C):

```powershell
cd backend
.\venv\Scripts\python -m app
```

It needs `SUPABASE_URL` in `backend/.env` and the internet at start (to read the project's public signing keys). If something is missing it says what and stops. Then open `http://127.0.0.1:8000/api/v1/health`. It should show `{"status":"ok","version":"0.1.0"}`.

**Test it:** `.\venv\Scripts\python -m pytest` (generated pictures only, no textbook images; it needs the downloaded models). With the local photos present, `.\venv\Scripts\python scripts\check_screen_photos.py` compares it with the notebook (SETUP ONLY - NOT A RESULT).

| Answer (`POST /api/v1/recognize`, form field `photo`) | When |
|------|------|
| `ok` with `modelId` | The figure is known and has a 3D model. Today only the generator |
| `no_model` with the figure name, no `modelId` | The figure is known but has no 3D model yet. Today the other 9 figures |
| `not_found` | The best score is below the cutoff. The server does not guess |

- **Index:** `scripts/build_index.py` turns the 10 reference pictures into numbers in `backend/app/data/` (`index.npz`, `figures.json`, and an unchanged copy of `threshold.json`). No picture is stored there, so these files can be committed. Run it again only when the references change.
- **Photos:** real JPEG or PNG only (the content is checked, not the name), at most 5 MB, 6000 px on the longest side and 25 million pixels. They stay in memory and are never saved or logged.
- **Login check (P7b):** every photo needs the signed-in person's Supabase access token, checked before the photo is read: signature with the project's public signing keys, expiry, issuer and audience. Projects that still sign with a shared secret are checked by asking Supabase (`/auth/v1/user`). There is no way to switch the check off. At most 20 photos per minute per person. Tokens and user details are never logged.
- **Internet:** only Supabase is contacted (public keys, or the login question). Photos are never sent on. Allowed browser addresses (CORS) are only the local Vite ones.
- **Measured on this laptop (CPU):** start-up about 5 to 6 s, about 0.1 s per photo, 790 MB of memory in use after the check (815 MB at the peak).

### Recognition test notebook (P6)

`research/recognition-test/recognition_test.ipynb` tests whether AI can match a phone photo to one of 10 textbook figures. It compares DINOv2, CLIP and the average of both, on the full photo (version A) and on the photo cropped to the figure (version B). It runs on the CPU and needs no API key and no Supabase.

| Part | Status |
|------|--------|
| Notebook, sanity check (references against themselves) | BUILT, passes 10/10 |
| `photos_screen` (15 photos of a laptop screen) | Run. **SETUP ONLY - NOT A RESULT**; also used to choose the "not found" cutoff |
| `photos_print` (25 photos of colour printouts, the real test) | WAITING for photos |

**Set up once** (PowerShell, Python 3.11; the first run also downloads about 700 MB of models into `venv/`):

```powershell
cd research\recognition-test
py -3.11 -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
```

**Run it:**

```powershell
cd research\recognition-test
.\venv\Scripts\python -m jupyter nbconvert --to html --execute recognition_test.ipynb --output-dir data --output recognition_test_output
```

Then open `data/recognition_test_output.html`. This way the notebook file itself stays free of outputs. If you run it in VS Code or Jupyter instead, **clear all outputs before saving**: they show textbook images, which must not be pushed.

**Add the print photos:** put them in `data/photos_print/` as `01_a`, `01_b` ... `10_a`, `10_b`, `unknown_1` ... `unknown_5` (jpg, jpeg, png or heic). For version B also add `data/photos_print/crops.csv` with the columns `file,x1,y1,x2,y2` (pixels, after EXIF rotation, figure only). Then run it again. The cutoff in `results/threshold.json` was chosen on the screen photos and must not be changed after seeing print results.

**Pass rule** (top-1, 20 known print photos): 18 or more = pass; 16 or 17 = add a shape check; below 16 = fall back to a chapter/figure picker.

The limits of this test are D9 to D13 in [docs/LIMITATIONS.md](docs/LIMITATIONS.md).

---

## 12. RAG tutor and quiz pipeline (PLANNED)

The server technology for recognition and the tutor is **not final** (the earlier plan was FastAPI + ChromaDB). The quiz questions and the saved results already live in Supabase (section 13).

### Tutor (RAG)

1. **Chunking.** The textbook text for each model's chapter is split into short chunks (a few sentences each) with the book, chapter and page kept as metadata. Chunks go in `content/textbook_chunks/`.
2. **Store.** Chunks are embedded and stored in **ChromaDB** (`CHROMA_PATH`).
3. **Retrieve.** For each question the backend retrieves the closest chunks, filtered by the current model.
4. **Prompt.** Gemini Flash gets the question and **only the retrieved chunks**, with the instruction to answer only from them, in the student's language (English or Urdu).
5. **"Not in your book" fallback.** If nothing relevant is retrieved, or the model says the chunks do not contain the answer, the backend returns `grounded: false` and an answer that says it was not found in the book. It must not answer from general knowledge.
6. **Sources.** Every grounded answer lists its sources (book, chapter, page).

### Quiz

- Each model has a **5-question multiple-choice quiz**, generated **once** per model (with Gemini from the textbook chunks), then **stored** (`content/quiz/` and the Supabase `quiz_questions` table).
- A teacher or team member **reviews** the questions before they go live.
- `GET /models/{id}/quiz` returns the questions and options only. **Correct answers are never sent to the client before submitting.**
- `POST /quizzes/{quizId}/submit` marks the answers on the server, saves the result and then returns which answers were right.

---

## 13. Data model

BUILT in **Supabase Postgres** (steps 4D to 5B) unless a part is marked PLANNED. Row Level Security is on; who may do what is listed by `backend/db/audit_policies.sql` (read only). Column lists below are what the app uses; check the database for the full definition.

### Tables

**`profiles`**: one row per auth user.

| Column | Notes |
|--------|-------|
| `id` | = the Supabase Auth user id |
| `role` | `student` or `teacher`. A user cannot change their own role (column privileges, verified in 5B) |
| `display_name` | Shown on Home, Result and the teacher screens |
| `email` | For a class student this is the **hidden login address**; the app never shows it |

**`classes`**

| Column | Notes |
|--------|-------|
| `id` | |
| `name` | For example "9-A" |
| `grade` | 6 to 10 |
| `join_code` | 6 characters, shown to the teacher |
| `teacher_id` | The owning teacher. Nobody can change it from the app (column privileges, verified in 5B) |
| `created_at` | |

**`enrollments`**: which student is in which class.

| Column | Notes |
|--------|-------|
| `class_id`, `student_id` | |
| `roll_no` | Added in 5A. Text, 1 to 20 characters, **unique per class** (unique index on `(class_id, roll_no)` where not null) |
| `joined_at` | |

**`models`**: `id` (`heart`, `carbon-atom`, `generator`, `computer-hardware`), `grade`, `subject`, `title`, `glb_path` (NULL where there is no `.glb` yet). Seeded by `backend/db/seed_models.sql`.

**`model_parts`**: the selectable parts of a model. Columns are not listed here yet (to be filled in when the ERD is drawn). The app still reads part texts from sample data.

**`quiz_questions`**: `id`, `model_id`, `question_en`, `question_ur`, `options` (jsonb), `correct_index`, `explanation`. 20 rows (5 per model) from the seed. **Known limitation:** `correct_index` can be read without logging in, and the quiz is marked in the browser (section 18).

**`attempts`**: one row per finished quiz: `student_id` (filled in by the database from the signed-in session), `model_id`, `score`, `max_score`, `taken_at`. An attempt belongs to the **student**, not to a class: if a student leaves or changes class, the attempt stays with the student.

**`join_attempts`**: records failed join-code tries so `join_class` can lock a student out after too many wrong codes. Columns are not listed here yet.

### Functions and RPCs

| Name | Who may call | What it does |
|------|--------------|--------------|
| `create_class(p_name, p_grade)` | teachers | Creates a class and returns it with its join code |
| `join_class(p_code)` | students | Joins a class by code (with the wrong-code lock) |
| `join_class_with_roll(p_code, p_roll)` | students | Step 5A. Calls `join_class`, then stores the normalised roll; raises `roll_taken` on a clash and rolls everything back. Defined in `backend/db/migrations/2026-11-01_roll_numbers.sql` |
| `teaches_student`, `is_class_teacher`, `is_enrolled` | used inside Row Level Security rules | Helper functions the access rules call (is this teacher the teacher of this student or class; is this student in this class). Read the exact definitions with `audit_policies.sql` or in the SQL Editor |

### Edge Function

`manage-student` (step 5B, `backend/functions/manage-student/index.ts`): `reset_pin` and `remove_student`, run with the service-role client after checking the caller. It needs table privileges for `service_role`, given by `backend/db/migrations/2026-11-01_service_role_grants.sql` (least privilege: `select` on `profiles` and `classes`; `select`, `insert`, `delete` on `enrollments`).

### Not built yet (PLANNED)

- **`scans`** (a student id, a model id, a confidence and a time; the photo itself is **not** stored), once real recognition exists.
- **Supabase Storage** for models, audio and thumbnails. Planned layout:

```text
models/{modelId}.glb             3D models (version in metadata)
thumbs/{modelId}.webp            Thumbnails
audio/{modelId}/{partId}-en.mp3  English audio
audio/{modelId}/{partId}-ur.mp3  Urdu audio
```

### `content/registry.json` schema

One file links everything. Illustrative example (TBD until step 3):

```json
{
  "diagrams": [
    {
      "id": "heart-fig-9-4",
      "figure": "Fig 9.4",
      "referenceImages": ["references/heart-fig-9-4.jpg"],
      "modelId": "heart",
      "model": "models/heart.glb",
      "subject": "Biology",
      "classLevel": 9,
      "chapter": "Ch 9 Transport",
      "topic": "Human heart",
      "chunks": ["textbook_chunks/class9-bio-ch9.jsonl"],
      "quiz": "quiz/heart.json"
    }
  ]
}
```

The chain is: diagram, reference image, model, subject / class / topic, textbook chunks.

### `.glb` requirements

- **Not compressed with meshopt or draco**, and **under about 3 MB** per model so it loads on a weak connection and phone. (The real `heart.glb` is 1.1 MB and uncompressed.)
- **One named mesh per part.** Material names do not matter (shared materials are split at load time, see `glbSplit.ts`), but every selectable part needs its own mesh with a unique name.
- Mesh names must be listed in the part-id to mesh-name table used by the viewer (`HEART_PART_TO_MESH` for the heart), and the part ids must match the `part.id` values in the content endpoint.

---

## 14. 3D assets plan

| Phase | Models | Method |
|-------|--------|--------|
| Phase 1 | Cell, digestive system, telescope, heart, lungs | **Meshy** (AI generation) for organic and object models, or **Sketchfab** models that are already split into parts |
| Phase 2 | The other 7 (solar system, wind turbine, Bohr atom, computer / motherboard, DC motor, hydrocarbon molecules, logic gates / half-adder) | Mix of Meshy, Sketchfab and hand-built models |

Models that are better **built by hand** (for example in Blender): DC motor, atom, molecules, logic gates, because they must be exact and split into named parts.

**Where the files live:** today only `heart.glb` ships inside the app (`app/public/models/`). Models and audio will move to **Supabase Storage** (PLANNED); `models.glb_path` already holds the path.

Checks for every model:

- **Licence:** the licence allows use in an educational app (Sketchfab models must be CC-licensed for reuse; note the credit).
- **Textbook accuracy:** the parts and their names match the STBB textbook and a teacher agrees.
- **Size and parts:** under about 3 MB, one named material per part (Meshy often outputs a **single mesh**, which must be split before it is useful).

---

## 15. Security

- **Secrets policy:** never commit `.env`, API keys, passwords, tokens, the Supabase service-role key, other service-account files or keys of any kind. Only `.env.example` with placeholder names is committed. Before every commit run `git status` and `git diff --staged` and check for secrets.
- **`.gitignore` covers:** `node_modules`, `.env`, `.env.*` (except `.env.example`), `*.pem`, `*.key`, `serviceAccount*.json`, `firebase-adminsdk*.json`, `google-services.json`, `GoogleService-Info.plist`, `.firebase/`, `__pycache__`, `venv`, `dist`, `app/android/build`, `*.pdf`, ChromaDB folders (`chroma/`, `chroma_db/`, `.chroma/`), `*.sqlite3`, `*.tsbuildinfo`, `.vscode/`, `Thumbs.db`, `.DS_Store`.
- **Row Level Security (BUILT):** Supabase Postgres enforces who may read and write each table. Students read and write only their own rows; teachers read their own classes and the students enrolled in them; roles and class ownership cannot be changed from the app (column privileges). Table privileges must be checked for **every** role (`anon`, `authenticated`, `service_role`), not only the ones the app uses (see "Lessons learned" under step 5B). `backend/db/audit_policies.sql` lists the policies and grants.
- **Token auth for the planned recognition/tutor server (PLANNED):** every endpoint except `/health` needs the Supabase access token, verified on the server. Teacher endpoints return 403 to students.
- **Rate limiting (PLANNED):** for example 30 requests per minute per user on `/recognize` and `/ask`.
- **Photo handling:** the photo is used for recognition and then discarded. It is **not stored** unless we later decide we need it for improving recognition (TBD, would need consent).
- **Textbook content:** STBB diagrams are used for **internal matching only** and are not republished. Permission is still to be confirmed (see risks).
- **VITE variables are public.** Never put a secret in a `VITE_*` variable.
- **The Supabase service-role key exists only inside the Supabase Edge Function environment** (injected by Supabase). Never put it in the app, `.env` files, the repo, docs or logs. The `manage-student` function checks the caller itself (teacher, owns the class, student is enrolled) and answers every failed check with the same 403.
- **No real personal data in the repository or docs.** Names in mock data and examples are samples.

---

## 16. Git workflow

- **One step at a time.** Each step is small and checked before the next.
- **Claude Code never commits.** It must not run `git add`, `git commit`, `git tag` or `git push`. The user does that in PowerShell after each step.
- **Before committing,** check for secrets:

```powershell
git status
git diff --staged
```

- **Commit message format:** `Step N: short description`, for example `Step 1B: Scan, Fetching, Viewer screens with ModelStage`.
- **Tags:** `step-0`, `step-1a`, `step-1b`, and so on, one per finished step.
- **Typical sequence:**

```powershell
git add .
git status
git commit -m "Step N: short description"
git tag step-n
git push origin main --tags
```

- **Branches:** work is on `main` for now. When Muhammad Ebad Hafeez joins, use `feature/*` branches and merge them through pull requests.
- **CRLF warnings** such as "LF will be replaced by CRLF" on Windows are harmless.

---

## 17. Testing and verification checklist

Do these at the end of **every** step.

- [ ] `cd app` then `npm run build` finishes with no errors.
- [ ] `npm run dev` starts and the changed screens open.
- [ ] Layout checked at 360x640, 390x844, 412x915, 844x390 (landscape), 768x1024, 1366x768 and 1920x1080: no horizontal scroll, nothing overlapped by the tab bar.
- [ ] Every tappable element is at least 44 x 44 px; inputs are at least 16 px.
- [ ] Urdu text (if shown) is not clipped and reads right to left.
- [ ] Mock mode works with no backend running.
- [ ] No change to code that already worked (compare with `git diff`).
- [ ] `.gitignore` still covers `.env`, `node_modules` and `dist`; no secrets in `git status` or `git diff --staged`.
- [ ] `README.md` and `docs/PROGRESS.md` updated.
- [ ] Commit, tag and push done by the user.

Backend steps (PLANNED) add: every endpoint in `docs/API.md` returns the documented shape and error format; the quiz response contains no correct answers; the teacher endpoint returns 403 for a student token.

---

## 18. Known limitations and risks

The full, tracked list with viva answers, planned fixes and statuses is in [docs/LIMITATIONS.md](docs/LIMITATIONS.md). It is updated after every phase. The table below is the short version.

| Risk | Detail |
|------|--------|
| WebView 3D speed | A 3D model inside Android WebView on a Redmi 12C may be slow or stutter. Not tested yet. This is why models are kept under about 3 MB |
| Capacitor camera plugin | Camera plugins have quirks across Android versions (permissions, orientation, image size). The real camera is not built yet |
| Free hosting | Free backend hosting may have little RAM (embedding models are heavy) and may sleep, making the first request slow |
| Free tiers | Gemini and Supabase free plans have limits. A whole class using the app at once could hit them |
| Only registered diagrams | Recognition only knows diagrams we registered. Anything else returns "not found" |
| Meshy single mesh | Meshy often outputs one mesh with one material. It must be split into named parts before tapping parts works |
| Urdu font bundling | The Urdu font files are large (about 160 to 220 kB each), which adds to the app size. They are bundled so Urdu works offline |
| Audio | Only the Electricity generator has voice-over, and it is a computer voice. The other models have none yet. Urdu pronunciation must be checked by ear |
| Textbook diagram permission | We need permission (or a safe way) to use STBB diagrams as reference images |
| Supervisor approval | The change from live AR to one-time recognition must be approved by the supervisor |
| Quiz marked in the browser | The quiz and its answer key are in the app, so a student could change their score. `quiz_questions.correct_index` is also readable without logging in. Real marking needs a server function that reads `quiz_questions` and writes the attempt, and `correct_index` must be hidden from the browser |
| 6-digit PIN is guessable | A class student's PIN has 1,000,000 possibilities. Protection relies on Supabase's own rate limits (set them sensibly in the dashboard). Guessing class codes by signing up new users only slows down at the Supabase sign-up limit |
| No email password recovery | An independent learner or teacher who forgets their password cannot reset it by email until custom SMTP is set up in Supabase. A class student asks the teacher (Reset PIN) |
| No student PIN self-change | Only the teacher can reset a PIN. A student cannot choose a new one |
| An attempt belongs to the student, not the class | Quiz results follow the student. Moving or removing a student from a class does not move their attempts; the class dashboard shows attempts of the students currently enrolled |
| Second class needs a separate login | A class-login student who joins another class needs another class login (new code + roll + PIN). Independent (email) learners can join with a code and a roll |
| Existing sessions survive a PIN reset | After Reset PIN a student's other signed-in devices stay signed in until their session expires. There is no rate limit on teacher actions yet |
| Supabase free plan pauses | A free Supabase project pauses after about a week of inactivity. The live site then fails to sign in until the project is resumed in the dashboard |
| Mostly real, partly mock | Sign-in, classes, quiz results and dashboards use the real Supabase project. Recognition, the tutor (Chirag), 3D models (except the heart), audio and the quiz content are still mock or in the app. The recognition and tutor server does not exist, so its network behaviour, errors and speed are untested |
| Mock server stands in for the recognition and tutor server | In mock mode `api.ts` simulates that server (marks quizzes with a private answer key, answers from three sample topics). Real server behaviour, errors and speed are untested |

---

## 19. Troubleshooting

**"Repository not found" when pushing, even though the repo exists.** A stale GitHub credential is stored in Windows. Clear it, then push again and sign in when asked:

```powershell
git credential-manager erase
```

When it waits for input, type these two lines, then press Enter on an empty line:

```text
protocol=https
host=github.com
```

**`npm` says it cannot find `package.json`.** You are in the wrong folder. `package.json` is in `app/`, not the repository root:

```powershell
cd app
npm install
```

**Line-ending warnings ("LF will be replaced by CRLF").** Harmless on Windows. You can ignore them.

**Port 5173 is busy.** Another dev server is running. Vite will normally pick the next port (5174) and print it; use that address. Or stop the other one, or choose a port:

```powershell
npm run dev -- --port 5180
```

**The phone cannot open the dev address.** Start with `npm run dev -- --host`, make sure the phone and computer are on the same Wi-Fi, and allow Node through the Windows firewall.

**Changed `.env` but nothing happened.** Stop and restart `npm run dev`. Vite reads `.env` only at start.

---

## 20. Roadmap and glossary

### Roadmap

**Confirmed** means the scope was decided for this project; **proposed** means a suggestion for the team to confirm; **TBD** means not decided. Weights are from the progress table.

| Step | Weight | Scope | Test (proposed) |
|------|--------|-------|-----------------|
| 1C | (part of 15%) | Done: `api.ts` aligned with `docs/API.md`; Ask, Quiz, Result, Teacher dashboard and Projector screens on mock data | All routes are real screens; build passes; full flow walked at 390x844 and 1366x768 |
| 2 | 10% | Confirmed: real `<model-viewer>`. Heart done on a laptop (steps 2C and 2D: 9 parts, labels); phone test and the other models still to do | Heart `.glb` rotates, zooms and a tapped part updates the text; smooth on a real phone |
| 3 | 15% | Confirmed: recognition spike (a script plus about 20 real photos) | At least 90% top-1 on those photos |
| 4 | 10% | DONE for the data side (steps 4D to 4G): Supabase Auth, Postgres, Row Level Security, classes, join codes, saved quiz attempts, real dashboards, seed data. The planned recognition/tutor server (earlier: FastAPI following `docs/API.md`) is still open | Sign-in, classes and results work on the real project; the app works with `VITE_USE_MOCK=false` |
| 5 | 10% | DONE (steps 5A and 5B): class login with roll number + PIN, teacher Reset PIN and Remove student (Edge Function). Auth itself is Supabase Auth, not Firebase | Class student signs in with the PIN; a teacher cannot manage another teacher's student |
| 6 | 10% | PLANNED: RAG tutor (Class 9 Biology Ch 9 text in a vector store, ChromaDB was the plan; the ask-a-question endpoint answers from the book) | Answers come only from the book; "not in your book" fallback works |
| 7 | 5% | PARTLY DONE: quiz questions and saved results are in Supabase (4F, 4G). PLANNED: marking on the server and hiding `correct_index` from the browser | Quiz is marked on the server and the result is saved; correct answers are not sent before submitting |
| 8 | 10% | DONE for the dashboard on real data (4F); the projector is unchanged (client-only) | Teacher sees real results for a class; projector opens a model |
| 9 | 10% | PLANNED: polish (logo, Urdu font and text, audio, full-flow phone test, APK, demo video), models and audio in Supabase Storage, final diagrams | Full flow works on a real phone from the APK |

### Glossary

| Term | Meaning |
|------|---------|
| STBB | Sindh Textbook Board, which publishes the textbooks for Classes 6 to 10 |
| GLB | A single-file 3D model format (binary glTF). The viewer loads `.glb` files |
| RAG | Retrieval-Augmented Generation: find relevant textbook text first, then let the AI answer using only that text |
| Embedding | A list of numbers that represents an image or text, so similar things are close together |
| RANSAC | A method that finds the best consistent match between two sets of points while ignoring wrong matches |
| ORB / SIFT | Methods that find distinctive points ("keypoints") in an image so two images can be compared |
| Capacitor | A tool that wraps a web app as an Android app and gives it access to the camera and files |
| model-viewer | Google's web component that displays a `.glb` model and lets users rotate, zoom and tap hotspots |
| Hotspot | A tappable point on a 3D model that is tied to one part |
| ChromaDB | A small database that stores embeddings and finds the closest ones. Was the plan for the tutor; the vector store is not decided |
| Supabase | The hosted backend the app uses: Postgres database, sign-in (Auth), access rules (Row Level Security), Edge Functions, and later file Storage |
| RLS (Row Level Security) | Database rules that decide, row by row, who may read or change data. The browser cannot bypass them |
| RPC | A database function the app calls by name (for example `join_class_with_roll`) |
| Edge Function | A small server function that runs inside Supabase (here `manage-student`) |
| Service-role key | Supabase's admin key. It bypasses the rules, so it exists only inside the Edge Function environment and is never in the app, Vercel or the repository |
| Class login | A student signs in with class code + roll number + 6-digit PIN instead of an email |
| Independent learner | A student with an email and password who is not (yet) in a class |
| Mock | Sample data that stands in for the real backend during development |

## Contributions log: Muhammad Ebad Hafeez

Changes made by Muhammad Ebad Hafeez (with Claude as coding assistant). Newest first. Keep adding a row for every change he makes.

| Date | Change | Files |
|---|---|---|
| 2026-12-26 | P7b: the scan can use the recognition server, with a login check (Supabase token) and 20 photos per minute per person. New setting `VITE_RECOGNITION_URL`; empty = colour matcher as before, so the live site is unchanged. New "3D model is not ready yet" screen. Phone testing through the Vite dev server. | `app/src/api.ts`, `types.ts`, `Fetching.tsx`, `vite.config.ts`, `backend/app/services/auth.py`, `rate_limit.py`, `backend/tests/test_login.py` |
| 2026-12-26 | P7a: recognition server (FastAPI) running only on the laptop, with an index of the 10 figures, tests and a check against the notebook. New answer `no_model` for figures without a 3D model. No login check yet, so not online; the app is unchanged and still uses the mock. | `backend/app/`, `backend/scripts/`, `backend/tests/`, `backend/requirements.txt`, `docs/API.md` |
| 2026-12-26 | P6: the scan box now really crops the photo (box plus about 4%, full camera resolution, no stretching). If the crop cannot be worked out, the "Try again" message shows. Look, text, routes and matcher unchanged. Checked in Chrome with a fake camera; not yet on a phone. | `lib/scanCrop.ts` (new), `screens/student/Scan.tsx` |
| 2026-11-03 | Step 4F: quiz attempts are saved (once, with Retry) and real dashboards. Student "My progress" (average, topics tagged Weak / OK / Strong, practise-first list, recent quizzes) with a Home card and a fourth tab. Teacher Overview and Student results use real class data (class average, students, weakest first, per-student breakdown, weak topics). One shared rule in `lib/insights.ts`. Real sign-in only; demo mode unchanged. | `lib/insights.ts`, `lib/attempts.ts`, `screens/student/Progress.tsx`, `screens/teacher/TeacherRealDashboard.tsx`, `styles-insights.css` (new); `Result.tsx`, `Home.tsx`, `TabBar.tsx`, `Icons.tsx`, `TeacherDashboard.tsx`, `App.tsx`, `main.tsx` |
| 2026-11-02 | Step 4G: seed file for the database. `backend/db/seed_models.sql` inserts the 4 models and 20 quiz questions (re-runnable) into Supabase; `backend/db/README.md` explains how to run it. No app, mock-data or schema change. | `backend/db/seed_models.sql`, `backend/db/README.md` (new) |
| 2026-11-01 | Step 4E: classes and join codes (real sign-in only). Teacher creates a class and gets a 6-character code with a Copy button, lists their classes and opens a read-only student list. Student joins with a code from Home, sees their classes or "Independent learner". Demo mode unchanged. | `lib/classes.ts`, `components/JoinClassCard.tsx`, `components/CodeCopy.tsx`, `screens/teacher/TeacherClasses.tsx`, `screens/teacher/TeacherClassDetail.tsx`, `styles-classes.css` (new); `App.tsx`, `main.tsx`, `Home.tsx`, `TeacherLayout.tsx`, `TeacherDashboard.tsx` |
| 2026-10-31 | Step 4D: real sign-in with Supabase Auth (email and password), create account with student or teacher role, protected routes, sign out, display name on Home / Result / teacher sidebar. Only active with the env vars; demo login unchanged otherwise. Small `api.ts` change so `VITE_USE_MOCK=false` keeps sample data when no backend address is set. | `lib/supabase.ts`, `auth/AuthProvider.tsx`, `auth/ProtectedRoute.tsx`, `screens/student/AuthLogin.tsx`, `styles-auth.css` (new); `Login.tsx`, `App.tsx`, `main.tsx`, `Home.tsx`, `Result.tsx`, `TeacherLayout.tsx`, `api.ts`, `vite-env.d.ts`, `.env.example` |
| 2026-10-24 | AI assistant renamed to Chirag (single constant `ASSISTANT_NAME`). Text-only change on the Ask screen and the Viewer button. | `config.ts` (new), `screens/student/Ask.tsx`, `screens/student/Viewer.tsx` |
| 2026-10-23 | Step 3A: voice-over for the Electricity generator. The audio button now speaks the selected part in English or Urdu (10 mp3 files made with edge-tts), stops on part, language or screen change, and falls back to browser speech. Other models unchanged. | `tools/make_voice.py` (new), `public/audio/generator/*.mp3` (new), `mock/subjects.ts` (audio URLs only), `screens/student/Viewer.tsx` |
| 2026-10-14 | Step 2D: all 9 heart parts selectable (5 new parts with English and Urdu text, mapping checked by eye), floating labels with a Labels button, labels kept inside the stage and apart. Laptop only. | `mock/data.ts`, `components/HeartViewer.tsx`, `styles-2c.css` |
| 2026-10-14 | Step 2C: the heart is now the real `heart.glb` in `<model-viewer>` (4.4.0). Part highlight, tap to select, camera aim, spinner, flat-heart fallback. Laptop only. | `components/HeartViewer.tsx`, `glbSplit.ts`, `model-viewer.d.ts`, `styles-2c.css` (new); `components/ModelStage.tsx`, `main.tsx`, `package.json` |
| 2026-10-13 | Real 3D stand-ins (shaded, drag to rotate, pinch/wheel zoom, idle sway, animation) for the carbon atom, DC motor and computer board. Heart stays flat. | `components/scene3d.ts` (new), `components/Stage3D.tsx` (new), `components/ModelStage.tsx`, `components/subjectArt.tsx`, `styles-1b.css` |
| 2026-10-13 | Subject tabs fixed: Chemistry, Physics and Computer Science open their own sample model, parts, quiz and tutor answers in mock mode (Home card passes `?subject=` through Scan and Fetching). Chapter/page labels are placeholders to check against the real STBB books. | `mock/subjects.ts` (new), `mock/answerKey.ts`, `mock/server.ts`, `api.ts`, `screens/student/Home.tsx`, `Scan.tsx`, `Fetching.tsx`, `Ask.tsx`, `docs/PROGRESS.md` |

### Details: 3D models for Chemistry, Physics and Computer Science (2026-10-13)

**Done by:** Muhammad Ebad Hafeez (with Claude as coding assistant).

**What was done**
- The three non-biology sample models now open as real 3D scenes in the viewer instead of flat drawings:
  - **Atom** (Chemistry): carbon atom with a nucleus of 6 protons and 6 neutrons, 2 electrons in the K shell and 4 valence electrons in the L shell. Electrons orbit.
  - **Circuit** (Physics): a DC motor with its circuit: magnets (N and S), battery and wires, brushes, split-ring commutator and a spinning coil.
  - **Motherboard** (Computer Science): a circuit board with CPU, two RAM sticks, SSD, PCIe slot, chipset and capacitors.
- You can drag to rotate, pinch or scroll to zoom, or use the arrow keys and + / -. Models sway gently when idle. Tapping a part selects it, same as before. Animation is switched off when the phone has "reduce motion" on.
- No new libraries: the 3D is drawn as SVG by a small engine written for this project. It is a **stand-in**; step 2 replaces it with the real `<model-viewer>` and `.glb` files.
- The heart and the textbook-style figures on the Scan screen are still flat (unchanged on purpose).

**Files**
- New: `app/src/components/scene3d.ts` (3D engine and the three scenes), `app/src/components/Stage3D.tsx` (the viewer component with rotate, zoom and hotspots).
- Changed: `components/ModelStage.tsx` (hands these three models to `Stage3D`), `components/subjectArt.tsx` (now only the flat textbook figures for the Scan screen), `styles-1b.css` (touch and cursor styles for the 3D stage), `README.md`, `docs/PROGRESS.md`.

**How it was tested:** drawn in headless Chrome from several angles; drag, tap, drag-on-a-hotspot, wheel zoom and reduced-motion checked; type-checked. **Not yet run** in the real app or on a real phone: run `npm run dev` and `npm run build`, then test on the Redmi 12C.

**Known gaps:** hotspot dots are large and can overlap; labels can cover parts; no "drag to rotate" hint yet; models fill only about half the stage. Chapter and page labels on the sample models are placeholders to verify against the real STBB books.

Not done yet (ideas noted): smaller hotspot dots, leader-line labels, a "drag to rotate" hint, larger default model size, stage background, colour swatches in the parts list.

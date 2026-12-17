# AI-Powered IT Helpdesk & Automated Incident Management System

A prototype IT helpdesk and incident management application built in Python. Designed for automated IT support ticket processing, Machine Learning category classification, explainable priority rules, local sentiment analysis, Cosine Similarity duplicate detection, SLA deadline tracking, Google Gemini AI assistant capabilities, Plotly analytics, and ReportLab PDF report generation.

---

## 📌 Project Overview & Key Features

- **Automated Incident Pipeline**: Ingests employee IT support requests and instantly determines issue category, priority rating with plain-English justification, employee sentiment score, and recommended troubleshooting steps.
- **Machine Learning Classification**: Uses `TF-IDF Vectorization` + `Logistic Regression` trained on enterprise IT incident data, providing real evaluation metrics (Accuracy, Precision, Recall, F1-Score).
- **Explainable Priority Engine**: Transparent rule-based classifier assigning `Critical`, `High`, `Medium`, or `Low` priority with human-readable rationale explanations.
- **Incident Deduplication & Similarity Search**: Uses `TF-IDF` + `Cosine Similarity` to compare incoming tickets against historical resolved incidents to suggest past technical resolutions.
- **SLA Management & Automatic Escalation**: Priority-driven SLA deadlines (Critical: 2h, High: 4h, Medium: 8h, Low: 24h) with real-time countdown, breach detection, and escalation flagging.
- **Google Gemini AI Integration**: Generates executive incident summaries, employee response emails, and technical support checklists with seamless local fallback when unconfigured.
- **Executive PDF Reporting**: Uses `ReportLab` to compile publication-ready executive summary reports with real database analytics.
- **Enterprise Streamlit Dashboard**: 9 dedicated operational views with responsive Plotly charts, ticket CRUD operations, and CSV batch import.

---

## 🛠️ Technology Stack

| Domain | Technology |
| :--- | :--- |
| **Programming Language** | Python 3.11+ |
| **Web Interface** | Streamlit |
| **Database** | SQLite3 (Parameterized SQL) |
| **Data Science / Math** | Pandas, NumPy |
| **Machine Learning** | Scikit-Learn (TF-IDF Vectorizer, Logistic Regression) |
| **NLP & Similarity** | Lexicon Sentiment Analyzer, Cosine Similarity |
| **Generative AI** | Google Gemini API (`google-genai` SDK) |
| **Data Visualization** | Plotly Express & Plotly Graph Objects |
| **Document Generation** | ReportLab PDF Library |
| **Testing** | Pytest |

---

## 📁 Project Structure

```
AI-IT-Helpdesk-Incident-Management/
│
├── app/
│   ├── __init__.py
│   ├── main.py                  # Streamlit UI & 9-tab Navigation Hub
│   ├── database.py              # SQLite Schema, CRUD & Parameterized Queries
│   ├── models.py                # Data Classes for Ticket, Analysis, SLA, KB
│   ├── ticket_classifier.py     # TF-IDF + Logistic Regression ML Classifier
│   ├── priority_engine.py       # Transparent Explainable Priority Classifier
│   ├── sentiment_analyzer.py    # Local Lexicon NLP Sentiment Analyzer
│   ├── similarity_engine.py     # TF-IDF + Cosine Similarity Deduplication
│   ├── ai_service.py            # Google Gemini API & Local Fallback Handler
│   ├── sla_manager.py           # SLA Deadline & Escalation Engine
│   ├── report_generator.py      # ReportLab PDF Report Generator
│   └── utils.py                 # Ticket ID Generator, Timestamp & UI Helpers
│
├── data/
│   ├── sample_tickets.csv       # 50+ Realistic IT Incident Records
│   └── helpdesk.db              # SQLite Database File
│
├── reports/                     # Output Directory for Generated PDF Reports
│
├── tests/
│   ├── __init__.py
│   ├── test_classifier.py       # ML Classifier Unit Tests
│   ├── test_priority.py         # Priority Engine Unit Tests
│   ├── test_similarity.py       # Cosine Similarity Unit Tests
│   └── test_database.py         # SQLite CRUD & Schema Unit Tests
│
├── .env.example                 # Environment Configuration Template
├── pytest.ini                   # Test configuration
├── .gitignore                   # Version Control Exclusion File
├── requirements.txt             # Python Package Dependencies
├── README.md                    # Project Documentation
└── run.py                       # Root Launcher Script
```

---

## 🚀 Installation & Setup

### 1. Prerequisites
Ensure Python 3.11+ and VS Code are installed on your system.

### 2. Clone / Open Project Workspace
```bash
git clone https://github.com/nazeea-n/AI-IT-Helpdesk-Incident-Management.git
cd AI-IT-Helpdesk-Incident-Management
```

### 3. Create & Activate Virtual Environment
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Required Dependencies
```bash
pip install -r requirements.txt
```

### 5. Environment Setup (Optional for Gemini AI)
Copy `.env.example` to `.env` and enter your Google Gemini API key:
```bash
cp .env.example .env
```
*Note: If no API key is specified, all application features run 100% seamlessly using local NLP, ML, and rule engines.*

---

## ▶️ Running the Application

Launch the Streamlit interface using either runner command:

```bash
python run.py
```
*or*
```bash
python -m streamlit run app/main.py
```

The application will open automatically in your browser at `http://localhost:8501`.

---

## ⚠️ Limitations

- The classifier is trained on ~50 sample tickets, so its metrics are illustrative, not production-grade. Retrain on a larger dataset from the Settings tab.
- The SQLite database and trained model files are generated on first run and are not committed.

---

## 🧪 Running Unit Tests

To verify all components (classifier, priority rules, similarity search, database operations):

```bash
pytest -v
```

---

## 💼 Resume Bullet Points (TCS Portfolio Ready)

1. **Engineered an Automated IT Incident Management System** in Python using Streamlit, SQLite, and Scikit-learn, automating category classification, priority scoring, and SLA tracking for 50+ enterprise IT ticket scenarios.
2. **Implemented TF-IDF & Cosine Similarity NLP Engines** for incident deduplication and past resolution matching, reducing manual ticket triage time while achieving transparent ML metrics (Accuracy, Precision, Recall, F1).
3. **Integrated Google Gemini Generative AI & ReportLab** to automate employee response drafting, technical troubleshooting checklists, and executive PDF reporting with fail-safe local fallback architectures.

---

## 🎙️ B.Tech IT Interview Questions & Answers

### Q1: How does the category classification model work in your project?
> **Answer**: The classification pipeline uses `TfidfVectorizer` to convert ticket titles and descriptions into numerical n-gram term frequency-inverse document frequency feature vectors. A `LogisticRegression` classifier trained on enterprise ticket categories (`Network`, `Hardware`, `Software`, etc.) evaluates vector probabilities to predict the most likely category along with a confidence score.

### Q2: Why did you choose a rule-based engine for priority detection instead of pure ML?
> **Answer**: In IT Service Management (ITSM), priority assignment must be transparent, predictable, and explainable for SLA enforcement. Rule engines allow explicit keyword and impact matching (e.g., security breaches or production database outages trigger Critical priority instantly) with plain-English reasoning notes that support teams and auditors can easily trace.

### Q3: How does your incident similarity engine detect duplicate tickets?
> **Answer**: It calculates the Cosine Similarity between TF-IDF feature vectors of an incoming ticket against all historical resolved ticket descriptions in SQLite. Matches exceeding a configurable threshold (e.g., 70%) are retrieved, allowing support engineers to reuse existing troubleshooting steps.

### Q4: How does the SLA tracking and escalation mechanism function?
> **Answer**: Based on ticket priority, SLA target windows are assigned (Critical: 2h, High: 4h, Medium: 8h, Low: 24h). The `sla_manager` computes target deadlines relative to `created_at` timestamps and continuously evaluates remaining time. If an active ticket passes its deadline, its status updates to `Breached` and an escalation flag is automatically toggled in the SLA monitor.

### Q5: How does the application handle Gemini API failures or missing API keys?
> **Answer**: The application implements a graceful fallback architecture in `ai_service.py`. When `GEMINI_API_KEY` is not detected in `.env` or network limits occur, local NLP, template algorithms, and knowledge base lookups instantly handle ticket summaries, explanations, and response drafting without raising unhandled exceptions or crashing the UI.

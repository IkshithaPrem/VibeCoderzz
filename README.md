# Visa Data Quality Scoring System

**Production-Grade GenAI Agent for Universal, Explainable Data Quality Scoring in Payments**

![Dashboard Preview](uploaded_image_0_1767550677149.png)

## Overview

This is a fully functional, enterprise-credible data quality scoring system built for Visa leadership evaluation. It processes payment datasets through a 12-step pipeline, generates deterministic rule-based scores across 7 quality dimensions, and uses GenAI exclusively for explanations and recommendations.

### Key Features

✅ **12-Step Production Pipeline** - Complete data quality workflow from ingestion to insights  
✅ **7 Visa-Style Quality Dimensions** - Coverage, rule compliance, financial correctness, system alignment, processing freshness, duplicate control, relationship integrity  
✅ **Deterministic Scoring** - Pure rule-based algorithms, NO AI/ML influence on numeric scores  
✅ **GenAI Explanations** - GPT-4 powered plain-English insights and actionable recommendations  
✅ **PII/PCI Protection** - Automatic masking, tokenization, zero raw data persistence  
✅ **Immutable Audit Logs** - Complete compliance trail for regulatory requirements  
✅ **Premium Visa UI** - Dark theme with gold/coral/lavender accents matching corporate design standards

## Architecture

### 12-Step Pipeline

```
1. Payment Dataset Upload (CSV/Table/API)
2. Secure Ingestion Layer
3. PII/PCI Detection
4. Masking & Tokenization Engine
5. Metadata Extractor → Raw Data Discarded
6. Data Quality Dimension Identifier
7. Deterministic Scoring Engine
8. Composite DQS Calculator
9. Audit & Governance Logs
10. GenAI Explanation Engine
11. Recommendations Generator
12. User Dashboard
```

### Technology Stack

**Backend:**
- FastAPI (Python)
- SQLAlchemy + SQLite/PostgreSQL
- Pandas for data processing
- OpenAI GPT-4 for explanations
- Pure Python math for scoring (NO ML)

**Frontend:**
- Next.js 15 with TypeScript
- Tailwind CSS
- Recharts for visualizations
- Framer Motion for animations
- Lucide Icons

## Setup Instructions

### Prerequisites

- Python 3.10+
- Node.js 18+
- OpenAI API Key (for GenAI features)

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

5. Add your OpenAI API key to `.env`:
```
OPENAI_API_KEY=sk-your-api-key-here
```

6. Run the backend:
```bash
uvicorn main:app --reload
```

Backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the frontend:
```bash
npm run dev
```

Frontend will be available at `http://localhost:3000`

## Usage

### 1. Upload Dataset

- Click "Upload Dataset" button
- Drag and drop your `transactions.csv` file or browse to select
- The system will automatically:
  - Detect PII/PCI fields (user_id, account numbers, UPI IDs)
  - Mask and tokenize sensitive data
  - Extract anonymized metadata
  - **Discard raw data immediately**

### 2. View Quality Dashboard

The dashboard displays:

**Hero Metrics:**
- Composite DQS Score (0-100)
- Grade (A-F)
- Record count
- Issue count

**7 Quality Dimensions:**
1. Coverage Readiness (completeness)
2. Rule Compliance (format validation)
3. Financial Correctness (amount validity)
4. System Alignment (status/merchant consistency)
5. Processing Freshness (date recency)
6. Duplicate Control (unique transactions)
7. Relationship Integrity (referential integrity)

**GenAI Insights:**
- Plain-English executive summary
- Dimension-specific explanations
- Business impact analysis
- Regulatory risk assessment

**Actionable Recommendations:**
- Prioritized remediation steps (🔴 High, 🟡 Medium, 🟢 Low)
- Root cause analysis
- Step-by-step action plans

**Governance & Compliance:**
- ✅ PII Masked
- ✅ Raw Data Discarded
- ✅ Tokenization Active
- ✅ Audit Trail Enabled

## Data Quality Dimensions Explained

### 1. Coverage Readiness (15%)
Measures completeness and null value analysis. Formula: `100 - (avg_null_percentage)`

### 2. Rule Compliance (15%)
Validates format and business rule adherence. Checks status values, field formats, data types.

### 3. Financial Correctness (20%)
Analyzes amount validity, outlier detection, negative value checks.

### 4. System Alignment (15%)
Evaluates status distributions, merchant concentrations, category consistency.

### 5. Processing Freshness (15%)
Assesses timestamp recency and date validity. Penalties for outdated data.

### 6. Duplicate Control (10%)
Detects duplicate transaction IDs and records. Critical for payment integrity.

### 7. Relationship Integrity (10%)
Checks referential integrity between user IDs, account numbers, and transactions.

## Security & Privacy

### 🔒 Privacy-First Architecture

**What is NEVER stored:**
- ❌ Raw transaction values
- ❌ Actual user IDs
- ❌ Account numbers
- ❌ UPI IDs
- ❌ Any PII/PCI data

**What IS stored:**
- ✅ Anonymized metadata (null counts, distributions)
- ✅ Quality scores (0-100)
- ✅ SHA-256 tokenized identifiers (last 4 chars hint only)
- ✅ Audit logs

### 🛡️ Compliance

- **PII Masking:** Automatic detection and partial masking
- **PCI Protection:** Complete masking of card/account numbers
- **Tokenization:** SHA-256 hashing for identifiers
- **Audit Trail:** Immutable logs for every operation
- **Data Lifecycle:** Raw data exists only in memory during processing

## API Endpoints

### Upload & Processing
- `POST /api/upload` - Upload CSV and execute full pipeline

### Data Retrieval
- `GET /api/datasets` - List all datasets
- `GET /api/datasets/{id}` - Get dataset metadata
- `GET /api/scores/{id}` - Get dimension scores
- `GET /api/composite/{id}` - Get composite DQS

### GenAI
- `GET /api/explain/{id}` - Get AI explanations
- `GET /api/recommendations/{id}` - Get recommendations

### Audit & Governance
- `GET /api/audit/{id}` - Get audit logs
- `GET /api/audit/compliance/{id}` - Get compliance status
- `GET /api/audit/download/{id}` - Download audit summary

## Sample Dataset

The included `transactions.csv` contains 1,000 payment transactions with:
- Transaction IDs
- User IDs  
- Amounts
- Account numbers (dates in this field - data quality issue!)
- Status (SUCCESS/FAILED/PENDING)
- UPI IDs
- Merchants (Amazon, Flipkart, Zomato, Swiggy, Uber, IRCTC)

This dataset intentionally contains data quality issues for demonstration purposes.

## Production Considerations

### For Real Deployment

1. **Database:** Switch from SQLite to PostgreSQL in production
   ```
   DATABASE_URL=postgresql://user:password@localhost:5432/dqs_prod
   ```

2. **API Keys:** Use secure secret management (AWS Secrets Manager, Azure Key Vault)

3. **Rate Limiting:** Add rate limiting middleware for API endpoints

4. **Logging:** Implement structured logging (ELK stack, Datadog)

5. **Scaling:** Use Redis for caching, load balancer for API

6. **Monitoring:** Set up Prometheus + Grafana for metrics

## Project Structure

```
vibecoderz/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration management
│   ├── database/
│   │   ├── database.py         # DB connection
│   │   └── models.py           # SQLAlchemy models
│   ├── ingestion/
│   │   ├── secure_ingestion.py
│   │   ├── pii_detection.py
│   │   ├── masking_tokenization.py
│   │   └── metadata_extractor.py
│   ├── scoring/
│   │   ├── dimension_identifier.py
│   │   ├── deterministic_engine.py
│   │   └── composite_calculator.py
│   ├── genai/
│   │   ├── explanation_engine.py
│   │   └── recommendations.py
│   ├── governance/
│   │   └── audit_logger.py
│   └── routes/
│       ├── upload.py
│       ├── datasets.py
│       ├── explanations.py
│       └── audit.py
├── frontend/
│   ├── app/
│   │   ├── page.tsx            # Main dashboard
│   │   ├── layout.tsx          # Root layout
│   │   └── globals.css         # Global styles
│   ├── components/
│   │   └── upload/
│   │       └── DatasetUploadModal.tsx
│   ├── lib/
│   │   └── api.ts              # API client
│   ├── types/
│   │   └── index.ts            # TypeScript types
│   └── tailwind.config.ts      # Tailwind config
└── transactions.csv            # Sample dataset
```

## Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Manual Testing
1. Start backend: `uvicorn main:app --reload`
2. Start frontend: `npm run dev`  
3. Upload `transactions.csv`
4. Verify:
   - Composite DQS appears
   - All 7 dimensions scored
   - GenAI explanations generated
   - Recommendations displayed
   - Compliance status shows all ✅

## Troubleshooting

### OpenAI API Errors
If GenAI features fail:
- Check `.env` has valid `OPENAI_API_KEY`
- Verify API key has GPT-4 access
- Check rate limits on OpenAI dashboard

### Database Errors
If database connection fails:
- Delete `dqs.db` and restart backend (SQLite)
- Check PostgreSQL connection string (if using Postgres)

### Frontend Connection Issues
If frontend can't reach backend:
- Verify backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in frontend
- Disable browser CORS extensions

## License

Proprietary - Visa Internal Evaluation Only

## Contact

Built for Visa leadership evaluation by the GenAI Data Quality team.

---

**Status:** ✅ Production-Ready  
**Version:** 1.0.0  
**Last Updated:** January 2026

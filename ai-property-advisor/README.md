# 🏠 PropWise AI – Intelligent Property Advisor

> A full-stack GenAI real estate platform powered by **Google Gemini 1.5**, **FastAPI**, and **Streamlit**. Built for three core users: Home Buyers, Real Estate Agents, and Property Investors.

---

## 🌟 Features at a Glance

| Use Case | Feature | Description |
|---|---|---|
| 🏡 Home Buyer | PropBot Chat | Conversational AI helps find properties by natural language |
| 🏡 Home Buyer | Smart Filtering | Filter by city, type, budget |
| 👔 Agent | Listing Generator | AI writes SEO-optimized property listings |
| 👔 Agent | Email Drafter | Personalized client follow-up emails |
| 👔 Agent | Brochure Creator | Audience-targeted marketing brochures |
| 📊 Investor | ROI Analyzer | Multi-year investment projections |
| 📊 Investor | Locality Compare | Side-by-side analysis with AI report |
| 🗺️ Explorer | Market Dashboard | Charts, trends, all listings overview |

---

## 🏗️ Architecture

```
ai-property-advisor/
├── backend/
│   └── main.py            # FastAPI server (8 API endpoints)
├── frontend/
│   └── app.py             # Streamlit UI (4 tabs, 3 use cases)
├── data/
│   └── properties.py      # Mock property + locality data
├── requirements.txt
├── start.sh               # One-command startup
├── .env.example
└── README.md
```

### Tech Stack
- **AI Model**: Google Gemini 1.5 Flash (via `google-generativeai`)
- **Backend**: FastAPI + Uvicorn
- **Frontend**: Streamlit + Plotly
- **Data**: In-memory NCR property dataset (8 properties, 5 localities)

---

## 🚀 Quick Start

### Step 1: Clone & Install
```bash
cd ai-property-advisor
pip install -r requirements.txt
```

### Step 2: Set Your API Key
```bash
# Option A: Create .env file
cp .env.example .env
# Edit .env and add: GEMINI_API_KEY=your_key_here

# Option B: Pass as argument to start script
./start.sh your_api_key_here
```

Get your free Gemini API key at: https://aistudio.google.com/

### Step 3: Start Everything
```bash
chmod +x start.sh
./start.sh
```

Or start manually:
```bash
# Terminal 1 - Backend
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 - Frontend  
cd frontend
streamlit run app.py
```

### Step 4: Open Browser
- **App**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/properties` | List all properties (filter by city, type, price) |
| GET | `/properties/{id}` | Get single property |
| GET | `/locality-trends` | Get all locality investment data |
| POST | `/buyer/chat` | AI chat for home buyers |
| POST | `/agent/generate-listing` | Generate property listing copy |
| POST | `/agent/generate-email` | Draft client follow-up email |
| POST | `/agent/generate-brochure` | Create marketing brochure |
| POST | `/investor/analyze` | Full investment ROI analysis |
| GET | `/investor/compare-localities` | Compare multiple localities |

---

## 💬 Example Chat Queries

Try these with the PropBot:
- *"Find me a 2BHK in Noida under ₹60L near a metro station"*
- *"What's the best locality for investment in NCR with 10 year horizon?"*
- *"Calculate EMI for a ₹75 lakh property with 20% down payment"*
- *"Compare Sector 62 and Greater Noida West for rental income"*
- *"I have ₹50L budget, should I buy or rent in Noida?"*

---

## 📊 Data Coverage

**Properties**: 8 listings across NCR  
**Cities**: Noida, Greater Noida, Gurugram, Ghaziabad  
**Types**: 1BHK, 2BHK, 3BHK, 4BHK  
**Price Range**: ₹28L – ₹2.2Cr  

**Localities with Trend Data**:
- Sector 62, Noida
- Sector 137, Noida  
- Greater Noida West
- Sector 150, Noida
- Dwarka Expressway, Gurugram

---

## 🔧 Extending the Project

### Add More Properties
Edit `data/properties.py` and add to the `PROPERTIES` list.

### Connect Real APIs
Replace the mock data with:
- **MagicBricks API** or **99acres API** for live listings
- **PropEquity** for market trend data

### Add Authentication
```bash
pip install python-jose passlib
# Add JWT auth middleware to FastAPI
```

### Deploy to Cloud
```bash
# Backend: Railway, Render, or AWS Lambda
# Frontend: Streamlit Cloud (free tier available)
```

---

## 🙏 Credits

Built with:
- [Google Gemini](https://aistudio.google.com/) – AI backbone
- [FastAPI](https://fastapi.tiangolo.com/) – Modern Python API framework  
- [Streamlit](https://streamlit.io/) – Rapid data app framework
- [Plotly](https://plotly.com/) – Interactive charts

---

*PropWise AI – Making real estate decisions smarter, faster, and data-driven.*

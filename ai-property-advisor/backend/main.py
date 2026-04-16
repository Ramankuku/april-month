from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import google.generativeai as genai
import os
import json
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.properties import PROPERTIES, LOCALITY_TRENDS
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="AI Property Advisor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def get_model():
    return genai.GenerativeModel("gemini-1.5-flash")

# ─── Pydantic Models ────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str
    content: str

class BuyerChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = []

class ListingRequest(BaseModel):
    property_type: str
    bedrooms: int
    locality: str
    city: str
    price: int
    area_sqft: int
    amenities: List[str]
    unique_features: str
    furnished: str

class EmailRequest(BaseModel):
    client_name: str
    agent_name: str
    property_title: str
    property_locality: str
    client_interest: str
    follow_up_type: str  # "initial", "followup", "offer"

class InvestorRequest(BaseModel):
    locality: str
    budget: int
    investment_horizon_years: int
    goal: str  # "rental_income", "capital_appreciation", "both"

class BrochureRequest(BaseModel):
    property_id: str
    target_audience: str  # "family", "investor", "professional"

# ─── Helpers ────────────────────────────────────────────────────────────────

def filter_properties(query: str) -> List[dict]:
    """Simple keyword-based filtering from query."""
    query_lower = query.lower()
    results = []
    for p in PROPERTIES:
        score = 0
        if p["type"].lower() in query_lower: score += 3
        if p["city"].lower() in query_lower: score += 2
        if p["locality"].lower() in query_lower: score += 2
        if "school" in query_lower and p["nearby_schools"]: score += 2
        if "metro" in query_lower and p["metro_distance_km"] < 1.0: score += 2
        if "under" in query_lower:
            budget_words = query_lower.split()
            for i, w in enumerate(budget_words):
                if w in ["under", "below", "within"]:
                    try:
                        val = budget_words[i+1].replace("l","").replace("cr","").replace("₹","").replace(",","")
                        if "cr" in budget_words[i+1]:
                            budget = float(val) * 10000000
                        else:
                            budget = float(val) * 100000
                        if p["price"] <= budget:
                            score += 3
                    except:
                        pass
        if score > 0:
            results.append((score, p))
    results.sort(key=lambda x: x[0], reverse=True)
    return [p for _, p in results[:4]] if results else PROPERTIES[:3]

def format_property_context(properties: List[dict]) -> str:
    lines = []
    for p in properties:
        lines.append(f"""
Property ID: {p['id']}
Title: {p['title']}
Type: {p['type']} | City: {p['city']} | Locality: {p['locality']}
Price: {p['price_display']} ({p['area_sqft']} sqft @ ₹{p['price_per_sqft']}/sqft)
Bedrooms: {p['bedrooms']} | Bathrooms: {p['bathrooms']} | Floor: {p['floor']}/{p['total_floors']}
Furnished: {p['furnished']} | Parking: {'Yes' if p['parking'] else 'No'}
Age: {p['age_years']} years | Status: {p['status']}
Amenities: {', '.join(p['amenities'])}
Nearby Schools: {', '.join(p['nearby_schools'])}
Metro Distance: {p['metro_distance_km']} km
Rental Yield: {p['rental_yield_pct']}% | Appreciation: {p['appreciation_pct_yr']}%/yr
Agent: {p['agent']} ({p['agent_phone']})
""")
    return "\n".join(lines)

# ─── Routes ─────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "AI Property Advisor API is running", "version": "1.0.0"}

@app.get("/properties")
def get_properties(city: Optional[str] = None, type: Optional[str] = None, max_price: Optional[int] = None):
    filtered = PROPERTIES
    if city:
        filtered = [p for p in filtered if p["city"].lower() == city.lower()]
    if type:
        filtered = [p for p in filtered if p["type"].lower() == type.lower()]
    if max_price:
        filtered = [p for p in filtered if p["price"] <= max_price]
    return {"properties": filtered, "count": len(filtered)}

@app.get("/properties/{property_id}")
def get_property(property_id: str):
    for p in PROPERTIES:
        if p["id"] == property_id:
            return p
    raise HTTPException(status_code=404, detail="Property not found")

@app.get("/locality-trends")
def get_locality_trends():
    return {"trends": LOCALITY_TRENDS}

@app.post("/buyer/chat")
async def buyer_chat(request: BuyerChatRequest):
    """Home buyer chat assistant."""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=400, detail="GEMINI_API_KEY not configured")
    try:
        relevant_properties = filter_properties(request.message)
        property_context = format_property_context(relevant_properties)

        system_prompt = f"""You are PropBot, an expert AI real estate advisor specializing in Indian property markets (NCR region - Noida, Greater Noida, Gurugram, Ghaziabad).

You help home buyers find their perfect property. You are friendly, knowledgeable, and provide personalized recommendations.

AVAILABLE PROPERTIES IN DATABASE:
{property_context}

GUIDELINES:
- Recommend specific properties from the database by mentioning their ID and title
- Provide honest pros/cons for each recommendation
- Explain EMI estimates (assume 20% down payment, 8.5% interest, 20-year tenure)
- Mention nearby schools, hospitals, metro connectivity when relevant
- Use Indian context (₹, BHK, localities, etc.)
- Keep responses concise but informative (max 300 words)
- If asked about investment, mention rental yield and appreciation data
- EMI Formula: Monthly EMI ≈ (Loan × Monthly Rate × (1+Monthly Rate)^240) / ((1+Monthly Rate)^240 - 1)
"""

        model = get_model()
        chat_history = []
        for msg in request.history[-6:]:  # Keep last 6 messages for context
            chat_history.append({
                "role": msg.role,
                "parts": [msg.content]
            })

        chat = model.start_chat(history=chat_history)
        full_message = f"{system_prompt}\n\nUser query: {request.message}"
        if not chat_history:
            response = chat.send_message(full_message)
        else:
            response = chat.send_message(request.message)

        return {
            "reply": response.text,
            "suggested_properties": [p["id"] for p in relevant_properties]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agent/generate-listing")
async def generate_listing(request: ListingRequest):
    """Generate professional property listing content."""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=400, detail="GEMINI_API_KEY not configured")
    try:
        model = get_model()
        prompt = f"""You are a professional real estate copywriter specializing in Indian property market.

Generate a compelling property listing with the following details:
- Property Type: {request.property_type} ({request.bedrooms} BHK)
- Location: {request.locality}, {request.city}
- Price: ₹{request.price:,}
- Area: {request.area_sqft} sqft
- Furnished: {request.furnished}
- Amenities: {', '.join(request.amenities)}
- Unique Features: {request.unique_features}

Please generate:
1. **Catchy Headline** (max 10 words)
2. **Property Description** (150-200 words, highlight USPs)
3. **Key Highlights** (5 bullet points)
4. **Ideal For** (who should buy this)
5. **Investment Angle** (2-3 lines for investors)

Use professional real estate language with Indian market context. Make it persuasive but factual.
"""
        response = model.generate_content(prompt)
        return {"listing": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agent/generate-email")
async def generate_email(request: EmailRequest):
    """Generate personalized client follow-up email."""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=400, detail="GEMINI_API_KEY not configured")
    try:
        model = get_model()
        email_types = {
            "initial": "initial outreach introducing the property",
            "followup": "follow-up after a property visit",
            "offer": "follow-up when client is considering making an offer"
        }
        prompt = f"""You are a professional real estate agent writing a client email.

Write a {email_types.get(request.follow_up_type, 'follow-up')} email with these details:
- Client Name: {request.client_name}
- Agent Name: {request.agent_name}
- Property: {request.property_title}
- Location: {request.property_locality}
- Client's Interest/Notes: {request.client_interest}
- Email Type: {request.follow_up_type}

Requirements:
- Professional yet warm tone
- India-specific real estate context
- Include next steps / call to action
- Subject line included
- 150-200 words
- Sign off as {request.agent_name}

Format:
Subject: [subject line]

[email body]
"""
        response = model.generate_content(prompt)
        return {"email": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agent/generate-brochure")
async def generate_brochure(request: BrochureRequest):
    """Generate brochure content for a property."""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=400, detail="GEMINI_API_KEY not configured")

    property_data = None
    for p in PROPERTIES:
        if p["id"] == request.property_id:
            property_data = p
            break

    if not property_data:
        raise HTTPException(status_code=404, detail="Property not found")

    try:
        model = get_model()
        prompt = f"""You are a luxury real estate brochure writer.

Create marketing brochure content for this property targeting {request.target_audience}:

PROPERTY DETAILS:
{json.dumps(property_data, indent=2)}

Generate a complete brochure with:
1. **Hero Tagline** (5-8 words, memorable)
2. **Introduction** (50 words, emotional hook)
3. **The Property** (property specs in elegant format)
4. **Location Advantage** (highlight connectivity, schools, amenities)
5. **Lifestyle Promise** (what life feels like here - 80 words)
6. **Investment Snapshot** (price, yield, appreciation)
7. **Call to Action** (compelling CTA)

Tone: {
    "family: warm, safe, community-focused" if request.target_audience == "family"
    else "investor: ROI-focused, data-driven, growth-oriented" if request.target_audience == "investor"
    else "professional: modern, efficient, lifestyle-focused"
}
"""
        response = model.generate_content(prompt)
        return {"brochure": response.text, "property": property_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/investor/analyze")
async def investor_analysis(request: InvestorRequest):
    """Deep investment analysis for a locality."""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=400, detail="GEMINI_API_KEY not configured")

    trend_data = LOCALITY_TRENDS.get(request.locality)
    relevant_props = [p for p in PROPERTIES if request.locality.lower() in p["locality"].lower() or request.locality.lower() in p["city"].lower()]

    try:
        model = get_model()
        prompt = f"""You are an expert real estate investment analyst specializing in Indian NCR property market.

Provide a comprehensive investment analysis:

INVESTOR PROFILE:
- Target Locality: {request.locality}
- Budget: ₹{request.budget:,}
- Investment Horizon: {request.investment_horizon_years} years
- Goal: {request.goal}

LOCALITY DATA:
{json.dumps(trend_data, indent=2) if trend_data else "General NCR market data"}

AVAILABLE PROPERTIES IN BUDGET:
{json.dumps([p for p in relevant_props if p['price'] <= request.budget][:3], indent=2)}

Provide:
1. **Executive Summary** (3-4 lines verdict)
2. **Market Analysis** (current state, demand-supply)
3. **Growth Drivers** (infrastructure, employment, etc.)
4. **Financial Projections** for {request.investment_horizon_years} years:
   - Estimated property value at end of horizon
   - Total rental income (if applicable)
   - ROI calculation
   - Break-even analysis
5. **Risk Assessment** (3 key risks + mitigation)
6. **Top Recommendation** (specific property or property type to buy)
7. **Action Plan** (step-by-step investment roadmap)

Use data-driven insights. Include specific numbers and percentages.
"""
        response = model.generate_content(prompt)
        return {
            "analysis": response.text,
            "locality_data": trend_data,
            "available_properties": relevant_props[:3]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/investor/compare-localities")
async def compare_localities(localities: str):
    """Compare multiple localities for investment."""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=400, detail="GEMINI_API_KEY not configured")

    locality_list = [l.strip() for l in localities.split(",")]
    comparison_data = {loc: LOCALITY_TRENDS.get(loc, {}) for loc in locality_list}

    try:
        model = get_model()
        prompt = f"""Compare these localities for real estate investment in NCR India:

{json.dumps(comparison_data, indent=2)}

Provide:
1. **Head-to-Head Comparison Table** (Price/sqft, Yield, Appreciation, Connectivity, Livability)
2. **Best for Rental Income**: [Winner + reason]
3. **Best for Capital Appreciation**: [Winner + reason]
4. **Best for End-User**: [Winner + reason]
5. **Overall Winner**: [with strong justification]
6. **Hidden Gem** (underrated pick with rationale)

Be specific with numbers. Use comparative language.
"""
        response = model.generate_content(prompt)
        return {"comparison": response.text, "data": comparison_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

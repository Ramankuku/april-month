import streamlit as st
import requests
import json
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict

# ─── Config ──────────────────────────────────────────────────────────────────
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="PropWise AI – Property Advisor",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

/* Global */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Hero Header */
.hero-header {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    padding: 2.5rem 2rem;
    border-radius: 16px;
    margin-bottom: 2rem;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.hero-header::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(255,180,0,0.08) 0%, transparent 60%);
    animation: pulse 4s ease-in-out infinite;
}
@keyframes pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.1); }
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.8rem;
    font-weight: 700;
    color: #ffffff;
    margin: 0;
    letter-spacing: -0.5px;
}
.hero-subtitle {
    color: #FFB400;
    font-size: 1rem;
    font-weight: 500;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-top: 0.5rem;
}
.hero-desc {
    color: rgba(255,255,255,0.7);
    font-size: 0.95rem;
    margin-top: 0.8rem;
}

/* Property Card */
.property-card {
    background: linear-gradient(145deg, #1a1a2e, #16213e);
    border: 1px solid rgba(255,180,0,0.2);
    border-radius: 12px;
    padding: 1.2rem;
    margin-bottom: 1rem;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}
.property-card:hover {
    border-color: rgba(255,180,0,0.6);
    box-shadow: 0 8px 32px rgba(255,180,0,0.1);
    transform: translateY(-2px);
}
.property-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: linear-gradient(180deg, #FFB400, #FF6B35);
    border-radius: 12px 0 0 12px;
}
.prop-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 0.4rem;
}
.prop-price {
    font-size: 1.4rem;
    font-weight: 600;
    color: #FFB400;
}
.prop-meta {
    color: rgba(255,255,255,0.6);
    font-size: 0.82rem;
    margin-top: 0.3rem;
}
.prop-badge {
    background: rgba(255,180,0,0.15);
    color: #FFB400;
    border: 1px solid rgba(255,180,0,0.3);
    padding: 2px 8px;
    border-radius: 20px;
    font-size: 0.75rem;
    display: inline-block;
    margin: 2px;
}
.prop-badge-green {
    background: rgba(16,185,129,0.15);
    color: #10b981;
    border: 1px solid rgba(16,185,129,0.3);
    padding: 2px 8px;
    border-radius: 20px;
    font-size: 0.75rem;
    display: inline-block;
    margin: 2px;
}

/* Chat Styles */
.chat-user {
    background: linear-gradient(135deg, #FFB400, #FF6B35);
    color: #000;
    padding: 0.8rem 1.2rem;
    border-radius: 18px 18px 4px 18px;
    margin: 0.5rem 0 0.5rem 20%;
    font-size: 0.9rem;
    box-shadow: 0 4px 12px rgba(255,180,0,0.3);
}
.chat-bot {
    background: linear-gradient(145deg, #1a1a2e, #16213e);
    color: rgba(255,255,255,0.9);
    padding: 0.8rem 1.2rem;
    border-radius: 18px 18px 18px 4px;
    margin: 0.5rem 20% 0.5rem 0;
    font-size: 0.9rem;
    border: 1px solid rgba(255,180,0,0.2);
    line-height: 1.6;
}
.chat-label-user {
    text-align: right;
    font-size: 0.72rem;
    color: #FFB400;
    margin-bottom: 2px;
    padding-right: 4px;
}
.chat-label-bot {
    font-size: 0.72rem;
    color: rgba(255,255,255,0.4);
    margin-bottom: 2px;
    padding-left: 4px;
}

/* Section Headers */
.section-header {
    font-family: 'Playfair Display', serif;
    font-size: 1.6rem;
    font-weight: 700;
    color: #ffffff;
    border-bottom: 2px solid #FFB400;
    padding-bottom: 0.5rem;
    margin-bottom: 1.5rem;
}

/* Metric Card */
.metric-card {
    background: linear-gradient(145deg, #1a1a2e, #16213e);
    border: 1px solid rgba(255,180,0,0.2);
    border-radius: 12px;
    padding: 1rem;
    text-align: center;
}
.metric-value {
    font-family: 'Playfair Display', serif;
    font-size: 1.8rem;
    font-weight: 700;
    color: #FFB400;
}
.metric-label {
    color: rgba(255,255,255,0.6);
    font-size: 0.8rem;
    margin-top: 0.2rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f2027, #203a43) !important;
}
section[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03);
    border-radius: 10px;
    padding: 4px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: rgba(255,255,255,0.5);
    border-radius: 8px;
    font-family: 'DM Sans', sans-serif;
    font-weight: 500;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #FFB400, #FF6B35) !important;
    color: #000 !important;
}

/* Input styling */
.stTextInput input, .stTextArea textarea, .stSelectbox select {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,180,0,0.3) !important;
    color: white !important;
    border-radius: 8px !important;
}
.stButton button {
    background: linear-gradient(135deg, #FFB400, #FF6B35);
    color: #000;
    font-weight: 600;
    border: none;
    border-radius: 8px;
    padding: 0.5rem 1.5rem;
    transition: all 0.3s;
}
.stButton button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 16px rgba(255,180,0,0.4);
}

/* AI Output Box */
.ai-output {
    background: linear-gradient(145deg, #0d1117, #161b22);
    border: 1px solid rgba(255,180,0,0.25);
    border-radius: 12px;
    padding: 1.5rem;
    color: rgba(255,255,255,0.87);
    font-size: 0.9rem;
    line-height: 1.7;
    white-space: pre-wrap;
}

/* Success / info banners */
.info-banner {
    background: rgba(16,185,129,0.1);
    border: 1px solid rgba(16,185,129,0.3);
    border-radius: 8px;
    padding: 0.8rem 1rem;
    color: #10b981;
    font-size: 0.875rem;
    margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ─── Helper Functions ─────────────────────────────────────────────────────────

def api_get(endpoint: str, params: dict = None):
    try:
        r = requests.get(f"{API_URL}{endpoint}", params=params, timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return None

def api_post(endpoint: str, data: dict):
    try:
        r = requests.post(f"{API_URL}{endpoint}", json=data, timeout=60)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return None

def format_price(price: int) -> str:
    if price >= 10000000:
        return f"₹{price/10000000:.1f} Cr"
    elif price >= 100000:
        return f"₹{price/100000:.0f}L"
    return f"₹{price:,}"

def render_property_card(prop: dict):
    amenities_html = "".join([f'<span class="prop-badge">{a}</span>' for a in prop["amenities"][:4]])
    status_class = "prop-badge-green" if prop["status"] == "Ready to Move" else "prop-badge"

    st.markdown(f"""
    <div class="property-card">
        <div class="prop-title">{prop['title']}</div>
        <div class="prop-price">{prop['price_display']}</div>
        <div class="prop-meta">
            📍 {prop['locality']}, {prop['city']} &nbsp;|&nbsp;
            📐 {prop['area_sqft']} sqft &nbsp;|&nbsp;
            🛏 {prop['bedrooms']}BHK &nbsp;|&nbsp;
            🚇 {prop['metro_distance_km']} km to metro
        </div>
        <div style="margin-top: 0.6rem;">
            <span class="{status_class}">{prop['status']}</span>
            <span class="prop-badge">{prop['furnished']}</span>
            {amenities_html}
        </div>
        <div class="prop-meta" style="margin-top:0.5rem;">
            📈 Yield: {prop['rental_yield_pct']}% &nbsp;|&nbsp;
            🏗 Appreciation: ~{prop['appreciation_pct_yr']}%/yr &nbsp;|&nbsp;
            👤 {prop['agent']}
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_locality_chart(locality_name: str, data: dict):
    if not data:
        return
    years = [f"Y-{5-i}" for i in range(6)]
    prices = data.get("price_history", [])
    if prices:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=years, y=prices,
            mode='lines+markers',
            line=dict(color='#FFB400', width=3),
            marker=dict(size=8, color='#FF6B35'),
            fill='tozeroy',
            fillcolor='rgba(255,180,0,0.1)',
            name='Price/sqft'
        ))
        fig.update_layout(
            title=f"Price Trend – {locality_name}",
            xaxis_title="Years",
            yaxis_title="Price (₹/sqft)",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(255,255,255,0.02)',
            font=dict(color='white', family='DM Sans'),
            title_font=dict(family='Playfair Display', size=16, color='#FFB400'),
            xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
            margin=dict(l=10, r=10, t=40, b=10)
        )
        st.plotly_chart(fig, use_container_width=True)

# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0 1.5rem;'>
        <div style='font-family: Playfair Display, serif; font-size: 1.5rem; color: #FFB400; font-weight: 700;'>🏠 PropWise</div>
        <div style='color: rgba(255,255,255,0.5); font-size: 0.75rem; letter-spacing: 2px;'>AI PROPERTY ADVISOR</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**🔑 API Configuration**")
    api_key = st.text_input("Gemini API Key", type="password", placeholder="Enter your API key...",
                             help="Get from https://aistudio.google.com/")

    if api_key:
        import os
        os.environ["GEMINI_API_KEY"] = api_key
        st.markdown('<div class="info-banner">✅ API Key configured</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**📊 Quick Stats**")

    data = api_get("/properties")
    if data:
        total = data["count"]
        st.metric("Total Properties", total)
        prices = [p["price"] for p in data["properties"]]
        if prices:
            st.metric("Avg Price", format_price(int(sum(prices)/len(prices))))

    st.markdown("---")
    st.markdown("""
    <div style='color: rgba(255,255,255,0.4); font-size: 0.75rem; text-align: center; padding: 1rem 0;'>
    Powered by Google Gemini 1.5<br>NCR Real Estate Data 2024
    </div>
    """, unsafe_allow_html=True)

# ─── Hero Header ─────────────────────────────────────────────────────────────

st.markdown("""
<div class="hero-header">
    <div class="hero-subtitle">✨ AI-Powered Platform</div>
    <div class="hero-title">PropWise AI Advisor</div>
    <div class="hero-desc">Smart real estate decisions for Buyers · Agents · Investors</div>
</div>
""", unsafe_allow_html=True)

# ─── Main Tabs ────────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4 = st.tabs([
    "🏡 Home Buyer", "👔 Agent Tools", "📊 Investor Dashboard", "🗺️ Market Explorer"
])

# ═══════════════════════════════════════════════════════════════
# TAB 1: HOME BUYER CHAT
# ═══════════════════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-header">🏡 Find Your Dream Home</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("**Chat with PropBot AI**")
        st.markdown("*Ask anything: 'Find me a 2BHK in Noida under ₹60L with good schools nearby'*")

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
            st.session_state.chat_display = []

        # Chat display
        chat_container = st.container()
        with chat_container:
            if not st.session_state.chat_display:
                st.markdown("""
                <div class="chat-bot">
                <strong>Hello! I'm PropBot 🏠</strong><br><br>
                I'm your AI real estate advisor for NCR region. I can help you:<br>
                • 🔍 Find properties matching your requirements<br>
                • 💰 Calculate EMI and affordability<br>
                • 📍 Compare localities and amenities<br>
                • 📈 Understand investment potential<br><br>
                <em>Just describe what you're looking for!</em>
                </div>
                """, unsafe_allow_html=True)
            else:
                for msg in st.session_state.chat_display:
                    if msg["role"] == "user":
                        st.markdown(f'<div class="chat-label-user">You</div><div class="chat-user">{msg["content"]}</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="chat-label-bot">🤖 PropBot</div><div class="chat-bot">{msg["content"]}</div>', unsafe_allow_html=True)

        # Quick suggestions
        st.markdown("**Quick searches:**")
        qs_cols = st.columns(3)
        quick = [
            "2BHK in Noida under ₹60L near metro",
            "Best areas for investment in NCR",
            "3BHK with good schools under ₹1 Cr"
        ]
        for i, q in enumerate(quick):
            with qs_cols[i]:
                if st.button(q, key=f"qs_{i}", use_container_width=True):
                    st.session_state.pending_query = q

        user_input = st.text_input("Your message", placeholder="Type your property query...", key="buyer_input")

        # Handle pending query from quick buttons
        if "pending_query" in st.session_state:
            user_input = st.session_state.pending_query
            del st.session_state.pending_query

        send_col, clear_col = st.columns([3, 1])
        with send_col:
            send = st.button("🔍 Ask PropBot", use_container_width=True)
        with clear_col:
            if st.button("🗑️ Clear", use_container_width=True):
                st.session_state.chat_history = []
                st.session_state.chat_display = []
                st.rerun()

        if send and user_input:
            st.session_state.chat_display.append({"role": "user", "content": user_input})
            with st.spinner("PropBot is thinking..."):
                result = api_post("/buyer/chat", {
                    "message": user_input,
                    "history": st.session_state.chat_history
                })
            if result:
                reply = result.get("reply", "Sorry, I couldn't process that.")
                st.session_state.chat_display.append({"role": "assistant", "content": reply})
                st.session_state.chat_history.append({"role": "user", "content": user_input})
                st.session_state.chat_history.append({"role": "model", "content": reply})
                st.rerun()

    with col2:
        st.markdown("**🏘️ Featured Properties**")
        props_data = api_get("/properties")
        if props_data:
            for prop in props_data["properties"][:4]:
                render_property_card(prop)

        st.markdown("---")
        st.markdown("**🔎 Filter Properties**")
        f_city = st.selectbox("City", ["All", "Noida", "Greater Noida", "Gurugram", "Ghaziabad"])
        f_type = st.selectbox("Type", ["All", "1BHK", "2BHK", "3BHK", "4BHK"])
        f_price = st.slider("Max Budget (₹ Lakhs)", 20, 250, 100)

        if st.button("🔍 Search Properties", use_container_width=True):
            params = {}
            if f_city != "All": params["city"] = f_city
            if f_type != "All": params["type"] = f_type
            params["max_price"] = f_price * 100000
            result = api_get("/properties", params)
            if result:
                st.markdown(f"**Found {result['count']} properties:**")
                for prop in result["properties"]:
                    render_property_card(prop)

# ═══════════════════════════════════════════════════════════════
# TAB 2: AGENT TOOLS
# ═══════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-header">👔 Agent AI Toolkit</div>', unsafe_allow_html=True)

    agent_tab1, agent_tab2, agent_tab3 = st.tabs(["📝 Generate Listing", "📧 Draft Email", "📄 Create Brochure"])

    # Listing Generator
    with agent_tab1:
        st.markdown("**Auto-Generate Professional Property Listing**")
        st.caption("Fill in basic details — AI crafts compelling listing copy")

        c1, c2 = st.columns(2)
        with c1:
            l_type = st.selectbox("Property Type", ["Apartment", "Villa", "Penthouse", "Studio", "Plot"])
            l_bedrooms = st.number_input("Bedrooms", 1, 6, 2)
            l_locality = st.text_input("Locality", "Sector 62")
            l_city = st.selectbox("City", ["Noida", "Greater Noida", "Gurugram", "Ghaziabad", "Delhi"])
        with c2:
            l_price = st.number_input("Price (₹)", min_value=1000000, max_value=100000000, value=5500000, step=100000)
            l_area = st.number_input("Area (sqft)", 400, 10000, 1050)
            l_furnished = st.selectbox("Furnished Status", ["Unfurnished", "Semi-Furnished", "Furnished"])

        l_amenities = st.multiselect("Amenities", ["Gym", "Swimming Pool", "Clubhouse", "Parking", "24/7 Security",
                                                     "Power Backup", "Lift", "Garden", "Kids Play Area", "Jogging Track"],
                                     default=["Gym", "Parking", "24/7 Security"])
        l_features = st.text_area("Unique Features", "Panoramic city view, modular kitchen, near metro station")

        if st.button("✨ Generate Listing", use_container_width=True):
            if not api_key:
                st.warning("⚠️ Please enter your Gemini API Key in the sidebar first.")
            else:
                with st.spinner("AI is crafting your listing..."):
                    result = api_post("/agent/generate-listing", {
                        "property_type": l_type,
                        "bedrooms": l_bedrooms,
                        "locality": l_locality,
                        "city": l_city,
                        "price": l_price,
                        "area_sqft": l_area,
                        "amenities": l_amenities,
                        "unique_features": l_features,
                        "furnished": l_furnished
                    })
                if result:
                    st.markdown('<div class="ai-output">' + result["listing"].replace("\n", "<br>") + '</div>', unsafe_allow_html=True)

    # Email Generator
    with agent_tab2:
        st.markdown("**Generate Personalized Client Emails**")
        st.caption("Professional follow-up emails in seconds")

        ec1, ec2 = st.columns(2)
        with ec1:
            e_client = st.text_input("Client Name", "Rajesh Kumar")
            e_agent = st.text_input("Your Name (Agent)", "Priya Mehta")
            e_type = st.selectbox("Email Type", ["initial", "followup", "offer"],
                                  format_func=lambda x: {"initial": "Initial Outreach",
                                                          "followup": "Post-Visit Follow-up",
                                                          "offer": "Pre-Offer Follow-up"}[x])
        with ec2:
            e_property = st.text_input("Property Name", "Luxury 3BHK in Sector 137")
            e_locality = st.text_input("Property Location", "Sector 137, Noida")

        e_notes = st.text_area("Client Interest / Notes",
                                "Interested in 3BHK for family use, needs 2 parking spots, budget is ₹1 Cr, visiting next weekend")

        if st.button("📧 Generate Email", use_container_width=True):
            if not api_key:
                st.warning("⚠️ Please enter your Gemini API Key in the sidebar first.")
            else:
                with st.spinner("Drafting your email..."):
                    result = api_post("/agent/generate-email", {
                        "client_name": e_client,
                        "agent_name": e_agent,
                        "property_title": e_property,
                        "property_locality": e_locality,
                        "client_interest": e_notes,
                        "follow_up_type": e_type
                    })
                if result:
                    st.markdown('<div class="ai-output">' + result["email"].replace("\n", "<br>") + '</div>', unsafe_allow_html=True)

    # Brochure Generator
    with agent_tab3:
        st.markdown("**Generate Property Brochure Content**")
        st.caption("AI creates targeted marketing content for each property")

        props_data = api_get("/properties")
        prop_options = {}
        if props_data:
            prop_options = {p["title"]: p["id"] for p in props_data["properties"]}

        b_prop = st.selectbox("Select Property", list(prop_options.keys()))
        b_audience = st.selectbox("Target Audience", ["family", "investor", "professional"],
                                  format_func=lambda x: {"family": "👨‍👩‍👧 Family Buyers",
                                                          "investor": "💼 Investors",
                                                          "professional": "🧑‍💻 Working Professionals"}[x])

        if st.button("📄 Generate Brochure", use_container_width=True):
            if not api_key:
                st.warning("⚠️ Please enter your Gemini API Key in the sidebar first.")
            else:
                with st.spinner("Creating brochure content..."):
                    result = api_post("/agent/generate-brochure", {
                        "property_id": prop_options[b_prop],
                        "target_audience": b_audience
                    })
                if result:
                    prop = result.get("property", {})
                    m1, m2, m3, m4 = st.columns(4)
                    m1.markdown(f'<div class="metric-card"><div class="metric-value">{prop.get("price_display","")}</div><div class="metric-label">Asking Price</div></div>', unsafe_allow_html=True)
                    m2.markdown(f'<div class="metric-card"><div class="metric-value">{prop.get("area_sqft","")} sqft</div><div class="metric-label">Carpet Area</div></div>', unsafe_allow_html=True)
                    m3.markdown(f'<div class="metric-card"><div class="metric-value">{prop.get("rental_yield_pct","")}%</div><div class="metric-label">Rental Yield</div></div>', unsafe_allow_html=True)
                    m4.markdown(f'<div class="metric-card"><div class="metric-value">{prop.get("appreciation_pct_yr","")}%/yr</div><div class="metric-label">Appreciation</div></div>', unsafe_allow_html=True)
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="ai-output">' + result["brochure"].replace("\n", "<br>") + '</div>', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# TAB 3: INVESTOR DASHBOARD
# ═══════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">📊 Investment Intelligence</div>', unsafe_allow_html=True)

    inv_tab1, inv_tab2 = st.tabs(["🧮 ROI Analyzer", "⚖️ Locality Comparison"])

    with inv_tab1:
        ic1, ic2 = st.columns([2, 1])
        with ic1:
            trends_data = api_get("/locality-trends")
            localities = list(trends_data["trends"].keys()) if trends_data else []
            i_locality = st.selectbox("Target Locality", localities if localities else ["Sector 62, Noida"])
            i_budget = st.number_input("Investment Budget (₹)", 2000000, 50000000, 7000000, step=500000,
                                       format="%d")
            i_horizon = st.slider("Investment Horizon (Years)", 2, 15, 5)
            i_goal = st.radio("Investment Goal", ["rental_income", "capital_appreciation", "both"],
                              format_func=lambda x: {"rental_income": "🏦 Rental Income",
                                                      "capital_appreciation": "📈 Capital Growth",
                                                      "both": "⚖️ Balanced"}[x],
                              horizontal=True)

        with ic2:
            st.markdown("**Budget Summary**")
            if trends_data and i_locality in trends_data["trends"]:
                t = trends_data["trends"][i_locality]
                est_sqft = int(i_budget / t["avg_price_psf"])
                st.markdown(f"""
                <div class="metric-card" style="margin-bottom:0.5rem;">
                    <div class="metric-value">{format_price(i_budget)}</div>
                    <div class="metric-label">Your Budget</div>
                </div>
                <div class="metric-card" style="margin-bottom:0.5rem;">
                    <div class="metric-value">~{est_sqft} sqft</div>
                    <div class="metric-label">Est. Carpet Area</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{t['yoy_appreciation']}%</div>
                    <div class="metric-label">Avg Appreciation/yr</div>
                </div>
                """, unsafe_allow_html=True)

        if st.button("🧮 Run Investment Analysis", use_container_width=True):
            if not api_key:
                st.warning("⚠️ Please enter your Gemini API Key in the sidebar first.")
            else:
                with st.spinner("Analyzing investment opportunities..."):
                    result = api_post("/investor/analyze", {
                        "locality": i_locality,
                        "budget": i_budget,
                        "investment_horizon_years": i_horizon,
                        "goal": i_goal
                    })
                if result:
                    # Charts row
                    if trends_data and i_locality in trends_data["trends"]:
                        t = trends_data["trends"][i_locality]
                        c1, c2, c3 = st.columns(3)
                        with c1:
                            render_locality_chart(i_locality, t)
                        with c2:
                            # Scores radar
                            categories = ['Infrastructure', 'Connectivity', 'Livability']
                            values = [t["infrastructure_score"], t["connectivity_score"], t["livability_score"]]
                            fig = go.Figure(go.Bar(
                                x=categories, y=values,
                                marker_color=['#FFB400', '#FF6B35', '#10b981'],
                                text=[f"{v}/10" for v in values],
                                textposition='outside'
                            ))
                            fig.update_layout(
                                title="Locality Scores",
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(255,255,255,0.02)',
                                font=dict(color='white'),
                                title_font=dict(family='Playfair Display', size=14, color='#FFB400'),
                                yaxis=dict(range=[0, 11], gridcolor='rgba(255,255,255,0.1)'),
                                margin=dict(l=10, r=10, t=40, b=10)
                            )
                            st.plotly_chart(fig, use_container_width=True)
                        with c3:
                            # Projected value chart
                            years_proj = list(range(i_horizon + 1))
                            appr = t.get("yoy_appreciation", 8) / 100
                            proj_values = [i_budget * (1 + appr) ** y for y in years_proj]
                            fig2 = go.Figure(go.Scatter(
                                x=[f"Y{y}" for y in years_proj],
                                y=[v/100000 for v in proj_values],
                                mode='lines+markers',
                                line=dict(color='#10b981', width=3),
                                fill='tozeroy',
                                fillcolor='rgba(16,185,129,0.1)'
                            ))
                            fig2.update_layout(
                                title=f"Projected Value (₹L)",
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(255,255,255,0.02)',
                                font=dict(color='white'),
                                title_font=dict(family='Playfair Display', size=14, color='#10b981'),
                                yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                                margin=dict(l=10, r=10, t=40, b=10)
                            )
                            st.plotly_chart(fig2, use_container_width=True)

                    st.markdown("**📋 AI Investment Report**")
                    st.markdown('<div class="ai-output">' + result["analysis"].replace("\n", "<br>") + '</div>', unsafe_allow_html=True)

                    if result.get("available_properties"):
                        st.markdown("**🏘️ Matching Properties in Budget**")
                        for p in result["available_properties"]:
                            render_property_card(p)

    with inv_tab2:
        st.markdown("**Compare localities side-by-side for smart investment decisions**")
        if trends_data:
            all_locs = list(trends_data["trends"].keys())
            selected = st.multiselect("Select Localities to Compare", all_locs, default=all_locs[:3])

            if selected and len(selected) >= 2:
                # Build comparison table
                rows = []
                for loc in selected:
                    d = trends_data["trends"][loc]
                    rows.append({
                        "Locality": loc,
                        "Price/sqft (₹)": d["avg_price_psf"],
                        "Appreciation %/yr": d["yoy_appreciation"],
                        "Rental Yield %": d["avg_rental_yield"],
                        "Infrastructure": f"{d['infrastructure_score']}/10",
                        "Connectivity": f"{d['connectivity_score']}/10",
                        "Livability": f"{d['livability_score']}/10",
                        "Demand": d["demand_trend"]
                    })
                df = pd.DataFrame(rows)
                st.dataframe(df.set_index("Locality"), use_container_width=True)

                # Radar comparison chart
                metrics = ["infrastructure_score", "connectivity_score", "livability_score"]
                metric_labels = ["Infrastructure", "Connectivity", "Livability"]
                colors = ["#FFB400", "#FF6B35", "#10b981", "#6366f1"]

                fig = go.Figure()
                for i, loc in enumerate(selected):
                    d = trends_data["trends"][loc]
                    vals = [d[m] for m in metrics]
                    fig.add_trace(go.Bar(
                        name=loc.split(",")[0],
                        x=metric_labels,
                        y=vals,
                        marker_color=colors[i % len(colors)]
                    ))
                fig.update_layout(
                    barmode='group',
                    title="Locality Comparison – Key Scores",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(255,255,255,0.02)',
                    font=dict(color='white'),
                    title_font=dict(family='Playfair Display', size=16, color='#FFB400'),
                    legend=dict(bgcolor='rgba(0,0,0,0)'),
                    yaxis=dict(range=[0, 11], gridcolor='rgba(255,255,255,0.1)')
                )
                st.plotly_chart(fig, use_container_width=True)

                if st.button("🤖 Get AI Comparison Report", use_container_width=True):
                    if not api_key:
                        st.warning("⚠️ Please enter your Gemini API Key in the sidebar first.")
                    else:
                        with st.spinner("AI analyzing localities..."):
                            result = api_get("/investor/compare-localities",
                                            {"localities": ", ".join(selected)})
                        if result:
                            st.markdown('<div class="ai-output">' + result["comparison"].replace("\n", "<br>") + '</div>', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# TAB 4: MARKET EXPLORER
# ═══════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-header">🗺️ NCR Market Explorer</div>', unsafe_allow_html=True)

    if trends_data and props_data:
        # Top metrics row
        all_props = props_data["properties"]
        avg_price = sum(p["price"] for p in all_props) / len(all_props)
        avg_yield = sum(p["rental_yield_pct"] for p in all_props) / len(all_props)
        avg_appr = sum(p["appreciation_pct_yr"] for p in all_props) / len(all_props)

        m1, m2, m3, m4 = st.columns(4)
        m1.markdown(f'<div class="metric-card"><div class="metric-value">{len(all_props)}</div><div class="metric-label">Active Listings</div></div>', unsafe_allow_html=True)
        m2.markdown(f'<div class="metric-card"><div class="metric-value">{format_price(int(avg_price))}</div><div class="metric-label">Avg Property Price</div></div>', unsafe_allow_html=True)
        m3.markdown(f'<div class="metric-card"><div class="metric-value">{avg_yield:.1f}%</div><div class="metric-label">Avg Rental Yield</div></div>', unsafe_allow_html=True)
        m4.markdown(f'<div class="metric-card"><div class="metric-value">{avg_appr:.1f}%/yr</div><div class="metric-label">Avg Appreciation</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        ch1, ch2 = st.columns(2)

        with ch1:
            # Price by city bubble chart
            city_data = {}
            for p in all_props:
                c = p["city"]
                if c not in city_data:
                    city_data[c] = {"prices": [], "yields": []}
                city_data[c]["prices"].append(p["price"])
                city_data[c]["yields"].append(p["rental_yield_pct"])

            cities = list(city_data.keys())
            avg_prices = [sum(city_data[c]["prices"]) / len(city_data[c]["prices"]) for c in cities]
            avg_yields = [sum(city_data[c]["yields"]) / len(city_data[c]["yields"]) for c in cities]
            counts = [len(city_data[c]["prices"]) for c in cities]

            fig = go.Figure(go.Scatter(
                x=avg_prices,
                y=avg_yields,
                mode='markers+text',
                text=cities,
                textposition="top center",
                marker=dict(
                    size=[c * 20 for c in counts],
                    color=['#FFB400', '#FF6B35', '#10b981', '#6366f1'][:len(cities)],
                    opacity=0.8
                )
            ))
            fig.update_layout(
                title="Price vs. Yield by City",
                xaxis_title="Avg Price (₹)",
                yaxis_title="Avg Rental Yield (%)",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(255,255,255,0.02)',
                font=dict(color='white'),
                title_font=dict(family='Playfair Display', size=16, color='#FFB400'),
                xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
            )
            st.plotly_chart(fig, use_container_width=True)

        with ch2:
            # Property type distribution
            type_counts = {}
            for p in all_props:
                t = p["type"]
                type_counts[t] = type_counts.get(t, 0) + 1

            fig2 = go.Figure(go.Pie(
                labels=list(type_counts.keys()),
                values=list(type_counts.values()),
                hole=0.5,
                marker=dict(colors=['#FFB400', '#FF6B35', '#10b981', '#6366f1']),
            ))
            fig2.update_layout(
                title="Listings by Property Type",
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                title_font=dict(family='Playfair Display', size=16, color='#FFB400'),
                legend=dict(bgcolor='rgba(0,0,0,0)')
            )
            st.plotly_chart(fig2, use_container_width=True)

        # All properties table
        st.markdown("**📋 All Property Listings**")
        df_props = pd.DataFrame([{
            "Title": p["title"],
            "City": p["city"],
            "Type": p["type"],
            "Price": p["price_display"],
            "Area": f"{p['area_sqft']} sqft",
            "₹/sqft": p["price_per_sqft"],
            "Status": p["status"],
            "Yield": f"{p['rental_yield_pct']}%",
            "Appreciation": f"{p['appreciation_pct_yr']}%/yr",
            "Agent": p["agent"]
        } for p in all_props])

        st.dataframe(df_props, use_container_width=True, hide_index=True)

        # Locality trends overview
        st.markdown("**🏙️ Locality Investment Metrics**")
        trend_rows = []
        for loc, d in trends_data["trends"].items():
            trend_rows.append({
                "Locality": loc,
                "Avg Price/sqft": f"₹{d['avg_price_psf']:,}",
                "Appreciation": f"{d['yoy_appreciation']}%/yr",
                "Rental Yield": f"{d['avg_rental_yield']}%",
                "Demand": d["demand_trend"],
                "Upcoming Projects": ", ".join(d["upcoming_projects"][:2])
            })
        df_trends = pd.DataFrame(trend_rows)
        st.dataframe(df_trends.set_index("Locality"), use_container_width=True)

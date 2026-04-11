import streamlit as st
import google.generativeai as genai
from PIL import Image
import time

# --- CONFIG & SECURITY ---
# Pro-tip: In a real job, you'd use st.secrets for this!
# Remove the "AIza..." string entirely!
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash')
except Exception as e:
    st.error("🔑 API Key not found in Secrets!") 

def setup_model():
    try:
        genai.configure(api_key=API_KEY)
        # --- CHANGED MODEL NAMES FOR 2026 ---
        # gemini-2.5-flash: Best for most free-tier apps
        # gemini-3-flash-preview: If you want the absolute latest tech
        return genai.GenerativeModel('gemini-2.5-flash') 
    except Exception as e:
        st.error("🔑 API Configuration Error.")
        return None

model = setup_model()

# --- PAGE SETUP ---
st.set_page_config(page_title="Eco-Chef AI | Zero Waste", page_icon="🌱", layout="wide")

# --- CUSTOM CSS (The 'Full-Stack' Polish) ---
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .recipe-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        border-left: 8px solid #2e7d32;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        font-family: 'Segoe UI', sans-serif;
    }
    .stAlert { border-radius: 10px; }
    .stButton>button {
        border-radius: 8px;
        height: 3em;
        background: linear-gradient(to right, #2e7d32, #43a047);
        border: none;
    }
    </style>
    """, unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Kitchen Settings")
    diet = st.selectbox("Dietary Preference", ["Standard", "Vegan", "Vegetarian", "Gluten-Free"])
    skill = st.select_slider("Cooking Level", ["Beginner", "Intermediate", "Chef"])
    st.divider()
    st.success("Saving the planet, one meal at a time! 🌍")

# --- MAIN UI ---
st.title("🌱 Eco-Chef AI")
st.markdown("### Stop wasting, start tasting.")

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("🧺 Your Ingredients")
    tab1, tab2 = st.tabs(["📸 Snap Photo", "⌨️ Text List"])
    
    with tab1:
        img = st.file_uploader("Upload fridge/pantry photo", type=['jpg', 'png', 'jpeg'])
        if img: st.image(img, caption="Analyzed Image", use_container_width=True)
    
    with tab2:
        txt = st.text_area("What do you have?", placeholder="e.g. half an onion, dry pasta, 1 egg")

    generate_btn = st.button("Generate My Eco-Recipe ✨", use_container_width=True)

with col2:
    st.subheader("👩‍🍳 Chef's Recommendation")
    
    if generate_btn:
        if not img and not txt:
            st.warning("Please provide ingredients first!")
        else:
            with st.spinner("Processing (API limits may apply)..."):
                try:
                    # Professional Prompting
                    prompt = (
                        f"You are a Zero-Waste Chef. Create a {diet} recipe for a {skill} level cook. "
                        "Format: # [Recipe Name], ## Ingredients, ## Steps, ## Eco-Impact (CO2 saved)."
                    )
                    
                    # Logic to handle Image vs Text
                    if img:
                        content = [prompt, Image.open(img)]
                    else:
                        content = f"{prompt} \nIngredients: {txt}"
                    
                    response = model.generate_content(content)
                    
                    # Clean display
                    st.markdown(f'<div class="recipe-card">{response.text}</div>', unsafe_allow_html=True)
                    st.balloons()

                except Exception as e:
                       if "429" in str(e):
                          st.error("🚦 **Traffic Jam!** Google's free tier is a bit busy. Please wait 30 seconds—Chef Gemini is taking a quick breather!")
                       else:
                          st.error(f"An unexpected error occurred: {e}")

st.divider()
st.caption("Developed with ❤️ for the Planet")
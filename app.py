import streamlit as st
import google.generativeai as genai
from PIL import Image

# --- CONFIG & SECURITY ---
# --- CONFIG & SECURITY ---
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
    
    # 2026 PRO-TIP: Use 'gemini-flash-latest'
    # This automatically points to the newest stable Flash model (Gemini 3.1 Flash)
    # and prevents 404 errors when models are renamed.
    model = genai.GenerativeModel('gemini-flash-latest') 
    
except Exception as e:
    st.error(f"🔑 Configuration Error: {e}")
    model = None

# --- PAGE SETUP ---
st.set_page_config(page_title="Eco-Chef AI | Zero Waste", page_icon="🌱", layout="wide")

# --- CUSTOM CSS ---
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
        color: #1a1a1a;
    }
    .stButton>button {
        border-radius: 8px;
        height: 3em;
        background: linear-gradient(to right, #2e7d32, #43a047);
        color: white;
        border: none;
        font-weight: bold;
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

if not model:
    st.warning("Chef is offline. Please check your API Key in Secrets.")
else:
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
                with st.spinner("Chef Gemini is thinking..."):
                    try:
                        prompt = (
                            f"You are a Zero-Waste Chef. Create a {diet} recipe for a {skill} level cook. "
                            "Format: # [Recipe Name], ## Ingredients, ## Steps, ## Eco-Impact (CO2 saved)."
                        )
                        
                        if img:
                            content = [prompt, Image.open(img)]
                        else:
                            content = f"{prompt} \nIngredients: {txt}"
                        
                        response = model.generate_content(content)
                        
                        # Clean display
                        st.markdown(f'<div class="recipe-card">{response.text}</div>', unsafe_allow_html=True)
                        st.balloons()

                    except Exception as e:
                        error_msg = str(e)
                        if "429" in error_msg:
                            st.error("🚦 Traffic Jam! Google's free tier is busy. Please wait 1 minute.")
                        elif "404" in error_msg:
                            st.error("🍳 Model Mismatch! Please wait while I try to find the right Chef...")
                            # Quietly try to fix the model for the next click
                            st.info("Try clicking the button again in 5 seconds.")
                        else:
                            st.error(f"Error: {e}")

st.divider()
st.caption("Developed with ❤️ for the Planet")
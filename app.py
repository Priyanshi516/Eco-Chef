import streamlit as st
import google.generativeai as genai
from PIL import Image

# --- CONFIG ---
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
    # Using the most stable model name for 2026
    model = genai.GenerativeModel('gemini-2.5-flash')
except Exception:
    st.error("🔑 API Key not found. Please check your .streamlit/secrets.toml file!")

# --- PAGE SETUP ---
st.set_page_config(page_title="Eco-Chef AI", page_icon="🌱", layout="wide")

# Custom CSS for a professional look
st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 10px; background: #2e7d32; color: white; height: 3em; font-weight: bold; }
    .recipe-card { background: #f9f9f9; padding: 25px; border-radius: 15px; border-left: 10px solid #2e7d32; color: #1e1e1e; line-height: 1.6; box-shadow: 2px 2px 10px rgba(0,0,0,0.1); }
    h1 { color: #2e7d32; }
    </style>
    """, unsafe_allow_html=True)

st.title("🌱 Eco-Chef AI")
st.caption("Turn your leftovers into planet-saving meals instantly.")
st.divider()

# --- LAYOUT COLUMNS ---
col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    st.subheader("🛒 Your Kitchen")
    mode = st.radio("Input Type:", ["📸 Upload Photo", "⌨️ Type Ingredients"])
    
    if mode == "📸 Upload Photo":
        img = st.file_uploader("Snap a photo of your fridge or items", type=['jpg','jpeg','png'])
        txt = "" # Reset text
    else:
        txt = st.text_area("What needs using up?", placeholder="e.g. 2 soggy tomatoes, stale bread, open yogurt...")
        img = None # Reset image

    diet = st.selectbox("Dietary Preference:", ["None", "Vegan", "Vegetarian", "Gluten-Free"])
    
    # Large Action Button
    generate_btn = st.button("Generate Eco-Recipe ✨")

with col2:
    st.subheader("👨‍🍳 Chef's Recommendation")
    
    if generate_btn:
        with st.spinner("Chef Gemini is analyzing your waste..."):
            prompt = f"You are a master zero-waste chef. Create a creative {diet} recipe using these ingredients. Format with bold headers. Calculate and mention the estimated CO2 saved by not wasting these items."
            
            try:
                if mode == "📸 Upload Photo" and img is not None:
                    # Vision analysis
                    res = model.generate_content([prompt, Image.open(img)])
                elif mode == "⌨️ Type Ingredients" and txt:
                    # Text analysis
                    res = model.generate_content(f"{prompt} Ingredients: {txt}")
                else:
                    st.warning("⚠️ Please provide ingredients first!")
                    st.stop()
                
                # --- FIX START ---
                # Move the text replacement outside the f-string to avoid the backslash error
                recipe_html = res.text.replace("\n", "<br>")
                
                # Displaying the result beautifully using the pre-fixed variable
                st.markdown(f'<div class="recipe-card">{recipe_html}</div>', unsafe_allow_html=True)
                # --- FIX END ---

                st.balloons()
                
            except Exception as e:
                st.error(f"❌ Error: {e}")
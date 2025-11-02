import streamlit as st
import pandas as pd

# --- Page Configuration ---
st.set_page_config(page_title="WanderWise - Tourist Spot Finder", layout="wide")

# --- Load Data ---
@st.cache_data
def load_data():
    return pd.read_csv("tourist_spots.csv", on_bad_lines="skip")

df = load_data()

# --- Title Section ---
st.markdown("""
    <div style="text-align:center; padding:20px;">
        <h1 style="color:#00B4D8; font-size:50px;">🌏 WanderWise</h1>
        <p style="font-size:22px;">Discover India's most beautiful tourist destinations 🕌🏞️</p>
    </div>
""", unsafe_allow_html=True)

# --- Sidebar Filters ---
st.sidebar.header("🔍 Filter Your Search")

states = sorted(df["State"].dropna().unique())
categories = sorted(df["Category"].dropna().unique())
ratings = [4.0, 4.5, 4.6, 4.7, 4.8, 4.9]

selected_state = st.sidebar.selectbox("Select State", ["All"] + list(states))
selected_category = st.sidebar.selectbox("Select Category", ["All"] + list(categories))
selected_rating = st.sidebar.selectbox("Minimum Rating", ["All"] + [str(r) for r in ratings])

# --- Filter Logic ---
filtered_df = df.copy()

if selected_state != "All":
    filtered_df = filtered_df[filtered_df["State"] == selected_state]
if selected_category != "All":
    filtered_df = filtered_df[filtered_df["Category"] == selected_category]
if selected_rating != "All":
    filtered_df = filtered_df[filtered_df["Rating"] >= float(selected_rating)]

# --- Dark Overlay Function ---
def create_card_html(row):
    return f"""
    <div style="
        background-image: url('{row['Image URL']}');
        background-size: cover;
        background-position: center;
        height: 400px;
        width: 100%;
        border-radius: 20px;
        position: relative;
        overflow: hidden;
        margin-bottom: 20px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    ">
        <div style="
            position: absolute;
            inset: 0;
            background: rgba(0,0,0,0.55); /* Dark Overlay */
            color: white;
            display: flex;
            flex-direction: column;
            justify-content: flex-end;
            padding: 20px;
        ">
            <h3 style="margin:0; font-size:28px;">{row['Name']}</h3>
            <p style="margin:2px 0;"><b>📍 {row['State']}</b></p>
            <p style="margin:4px 0; font-size:15px;">{row['Description']}</p>
            <p style="margin:2px 0;">🕒 <b>Best Time:</b> {row['Best Time to Visit']}</p>
            <p style="margin:2px 0;">⭐ <b>Rating:</b> {row['Rating']} &nbsp;&nbsp; 💰 <b>Cost:</b> {row['Cost']}</p>
            <p style="margin:2px 0;">🎯 <b>Category:</b> {row['Category']}</p>
        </div>
    </div>
    """

# --- Results Display ---
st.markdown(f"<h3 style='margin-top:20px;'>Showing {len(filtered_df)} Tourist Spots ✨</h3>", unsafe_allow_html=True)
cols = st.columns(3)

for i, (_, row) in enumerate(filtered_df.iterrows()):
    with cols[i % 3]:
        st.markdown(create_card_html(row), unsafe_allow_html=True)

# --- Footer ---
st.markdown("""
    <hr style="margin-top:40px;"/>
    <div style="text-align:center; color:gray; font-size:16px;">
        Made with ❤️ in India | © 2025 WanderWise
    </div>
""", unsafe_allow_html=True)

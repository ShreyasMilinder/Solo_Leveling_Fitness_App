"""
Solo Leveling Fitness App - Streamlit Frontend
Dark theme inspired by Solo Leveling manhwa
"""
import streamlit as st
import requests
import json
import plotly.graph_objects as go
from datetime import datetime

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Solo Leveling Fitness", page_icon="⚔️", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for Solo Leveling dark theme
st.markdown("""
<style>
    .stApp { background: linear-gradient(180deg, #0a0a0f 0%, #1a1a2e 50%, #16213e 100%); }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%); border-right: 2px solid #7b2cbf; }
    h1, h2, h3 { color: #e0aaff !important; text-shadow: 0 0 10px #7b2cbf; }
    .stat-card { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); border: 1px solid #7b2cbf; border-radius: 10px; padding: 20px; margin: 10px 0; box-shadow: 0 0 20px rgba(123, 44, 191, 0.3); }
    [data-testid="stMetricValue"] { color: #e0aaff !important; font-size: 2rem !important; }
    [data-testid="stMetricLabel"] { color: #9d4edd !important; }
    .stProgress > div > div { background: linear-gradient(90deg, #7b2cbf, #e0aaff); }
    .stButton > button { background: linear-gradient(90deg, #7b2cbf, #9d4edd); color: white; border: none; border-radius: 5px; }
    .stButton > button:hover { background: linear-gradient(90deg, #9d4edd, #c77dff); box-shadow: 0 0 20px #7b2cbf; }
    .quest-card { background: linear-gradient(135deg, #240046 0%, #3c096c 100%); border: 2px solid #9d4edd; border-radius: 15px; padding: 25px; margin: 15px 0; }
    .level-display { font-size: 3rem; font-weight: bold; color: #e0aaff; text-shadow: 0 0 20px #7b2cbf; text-align: center; }
    .rank-title { font-size: 1.5rem; color: #c77dff; text-align: center; margin-bottom: 20px; }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'user_data' not in st.session_state:
        st.session_state.user_data = None


def get_user_by_email(email):
    try:
        response = requests.get(f"{API_URL}/users/email/{email}")
        return response.json() if response.status_code == 200 else None
    except:
        return None


def create_user(user_data):
    try:
        response = requests.post(f"{API_URL}/users/", json=user_data)
        return response.json() if response.status_code == 201 else None
    except:
        return None


def get_dashboard(user_id):
    try:
        response = requests.get(f"{API_URL}/users/{user_id}/dashboard")
        return response.json() if response.status_code == 200 else None
    except:
        return None


def generate_weekly_workouts(user_id):
    try:
        response = requests.post(f"{API_URL}/workouts/{user_id}/generate-week")
        return response.json()
    except Exception as e:
        return {"error": str(e)}


def get_today_workout(user_id):
    try:
        response = requests.get(f"{API_URL}/workouts/{user_id}/today")
        return response.json() if response.status_code == 200 else None
    except:
        return None


def complete_workout(workout_id, feedback):
    try:
        response = requests.post(f"{API_URL}/workouts/{workout_id}/complete", json={"feedback": feedback})
        return response.json()
    except:
        return None


def render_sidebar():
    with st.sidebar:
        st.markdown("# ⚔️ Solo Leveling")
        st.markdown("### Fitness System")
        st.markdown("---")
        
        if st.session_state.user_data:
            user = st.session_state.user_data
            st.markdown(f"### 🎮 {user['name']}")
            st.markdown(f"**Level:** {user['level']}")
            st.markdown(f"**Total XP:** {user['total_xp']}")
            st.markdown(f"**Streak:** {user['current_streak']} days 🔥")
            st.markdown("---")
        
        return st.radio("Navigation:", ["🏠 Dashboard", "⚔️ Today's Quest", "📊 Progress", "🍽️ Diet Plan", "⚙️ Profile"], label_visibility="collapsed")


def render_login_page():
    st.markdown("<h1 style='text-align: center;'>⚔️ SOLO LEVELING FITNESS ⚔️</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #9d4edd;'>Arise and become the strongest hunter!</p>", unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])
    
    with tab1:
        st.markdown("### Enter the Gate")
        email = st.text_input("Email", key="login_email")
        if st.button("Login", key="login_btn"):
            user = get_user_by_email(email)
            if user:
                st.session_state.user_id = user['id']
                st.session_state.user_data = user
                st.success("Welcome back, Hunter!")
                st.rerun()
            else:
                st.error("Hunter not found. Please register first.")
    
    with tab2:
        st.markdown("### Create Your Hunter Profile")
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Name")
            email = st.text_input("Email", key="reg_email")
            age = st.number_input("Age", min_value=13, max_value=100, value=25)
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            height = st.number_input("Height (cm)", min_value=100, max_value=250, value=170)
            weight = st.number_input("Weight (kg)", min_value=30, max_value=300, value=70)
        
        with col2:
            fitness_level = st.selectbox("Fitness Level", ["Beginner", "Intermediate", "Advanced"])
            goal = st.selectbox("Goal", ["Fat loss", "Muscle gain", "Strength", "Endurance"])
            equipment = st.selectbox("Equipment", ["None", "Dumbbells", "Barbell", "Full gym"])
            location = st.selectbox("Location", ["Home", "Gym"])
            diet_pref = st.selectbox("Diet", ["Veg", "Non-veg", "Vegan"])
            workout_time = st.number_input("Daily Workout (mins)", min_value=15, max_value=180, value=45)
        
        allergies = st.text_input("Allergies (optional)")
        
        if st.button("⚔️ Begin Your Journey"):
            user_data = {
                "name": name, "email": email, "age": age, "gender": gender,
                "height_cm": height, "weight_kg": weight, "fitness_level": fitness_level,
                "goal": goal, "equipment": equipment, "workout_location": location,
                "dietary_preference": diet_pref, "daily_workout_minutes": workout_time,
                "allergies": allergies if allergies else None
            }
            result = create_user(user_data)
            if result:
                st.session_state.user_id = result['id']
                st.session_state.user_data = result
                st.success("Hunter profile created!")
                st.balloons()
                st.rerun()
            else:
                st.error("Failed to create profile.")


def render_dashboard():
    st.markdown("<h1>🏠 Hunter Dashboard</h1>", unsafe_allow_html=True)
    
    dashboard = get_dashboard(st.session_state.user_id)
    if not dashboard:
        st.error("Failed to load dashboard")
        return
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="stat-card"><div class="level-display">Lv. {dashboard["level"]["current_level"]}</div><div class="rank-title">{dashboard["level"]["rank_title"]}</div></div>', unsafe_allow_html=True)
    with col2:
        st.metric("⚡ Power Level", f"{dashboard['player']['power_level']:,}")
    with col3:
        st.metric("🔥 Streak", f"{dashboard['streak']['current']} days")
    with col4:
        st.metric("✨ Total XP", f"{dashboard['level']['total_xp']:,}")
    
    st.markdown("### Level Progress")
    st.progress(dashboard['level']['progress_percent'] / 100)
    st.markdown(f"**{dashboard['level']['current_xp']} / {dashboard['level']['xp_for_next_level']} XP**")
    
    st.markdown("---")
    st.markdown("### 📊 Hunter Stats")
    stats = dashboard['stats']
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(f"{stats['strength']['icon']} Strength", stats['strength']['value'])
    with col2:
        st.metric(f"{stats['agility']['icon']} Agility", stats['agility']['value'])
    with col3:
        st.metric(f"{stats['endurance']['icon']} Endurance", stats['endurance']['value'])
    with col4:
        st.metric(f"{stats['stamina']['icon']} Stamina", stats['stamina']['value'])
    
    # Radar chart
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=[stats['strength']['value'], stats['agility']['value'], stats['endurance']['value'], stats['stamina']['value'], stats['strength']['value']],
        theta=['Strength', 'Agility', 'Endurance', 'Stamina', 'Strength'],
        fill='toself', fillcolor='rgba(157, 78, 221, 0.5)', line=dict(color='#e0aaff', width=2)
    ))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100]), bgcolor='rgba(26, 26, 46, 0.8)'),
                     paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#e0aaff'), showlegend=False, height=350)
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### ⚔️ Today's Quest")
        quest = dashboard.get('todays_quest', {})
        if quest and quest.get('id'):
            st.markdown(f'<div class="quest-card"><h3 style="color: #e0aaff;">{quest["name"]}</h3><p style="color: #9d4edd;">Type: {quest["type"]} | Difficulty: {quest["difficulty"]}</p><p style="color: #c77dff;">⏱️ {quest["duration"]} mins | ✨ {quest["xp_reward"]} XP</p></div>', unsafe_allow_html=True)
        else:
            st.info("No quest today. Generate a weekly plan!")
            if st.button("⚔️ Generate Weekly Plan"):
                result = generate_weekly_workouts(st.session_state.user_id)
                if 'error' not in result:
                    st.success("Weekly quests generated!")
                    st.rerun()
    
    with col2:
        st.markdown("### 🍽️ Nutrition Target")
        diet = dashboard.get('todays_diet', {})
        st.metric("Target Calories", f"{diet.get('target_calories', 0)} kcal")
        macros = diet.get('macros', {})
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Protein", f"{macros.get('protein_grams', 0)}g")
        with c2:
            st.metric("Carbs", f"{macros.get('carbs_grams', 0)}g")
        with c3:
            st.metric("Fats", f"{macros.get('fats_grams', 0)}g")


def render_todays_quest():
    st.markdown("<h1>⚔️ Today's Quest</h1>", unsafe_allow_html=True)
    
    workout_data = get_today_workout(st.session_state.user_id)
    if not workout_data or not workout_data.get('has_workout'):
        st.warning("No quest for today!")
        if st.button("⚔️ Generate Weekly Quest Plan"):
            result = generate_weekly_workouts(st.session_state.user_id)
            if 'error' not in result:
                st.success(f"Generated {result.get('total_quests', 0)} quests!")
                st.rerun()
        return
    
    quest = workout_data['quest']
    st.markdown(f'<div class="quest-card"><h2 style="color: #e0aaff;">🗡️ {quest["quest_name"]}</h2><p style="color: #9d4edd;">Type: {quest["workout_type"].upper()} | Difficulty: {quest["difficulty"]}</p><p style="color: #c77dff;">Target: {quest.get("target_muscles", "Full Body")}</p><p>⏱️ {quest["duration_minutes"]} mins | ✨ {quest["xp_reward"]} XP</p></div>', unsafe_allow_html=True)
    
    st.markdown("### 📋 Exercises")
    for i, ex in enumerate(quest.get('exercises', []), 1):
        with st.expander(f"**{i}. {ex['name']}** - {ex['muscles']}", expanded=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f"**Sets:** {ex['sets']}")
            with c2:
                st.markdown(f"**Reps:** {ex['reps']}")
            with c3:
                st.markdown(f"**Rest:** {ex['rest']}s")
    
    st.markdown("---")
    st.markdown("### ✅ Complete Quest")
    col1, col2 = st.columns(2)
    with col1:
        feedback = st.select_slider("How was it?", options=["easy", "perfect", "hard"], value="perfect")
    with col2:
        if st.button("🎯 Complete Quest!", type="primary"):
            result = complete_workout(quest['id'], feedback)
            if result and 'rewards' in result:
                rewards = result['rewards']
                st.balloons()
                st.success(f"🎉 Quest Complete! +{rewards['xp_earned']} XP | Streak: {rewards['current_streak']} days")
                if rewards['level_up']:
                    st.success(f"🎊 LEVEL UP! Now Level {rewards['new_level']}!")
                user = get_user_by_email(st.session_state.user_data['email'])
                if user:
                    st.session_state.user_data = user


def render_progress():
    st.markdown("<h1>📊 Progress Tracker</h1>", unsafe_allow_html=True)
    
    with st.expander("📝 Log Progress", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            weight = st.number_input("Weight (kg)", value=float(st.session_state.user_data.get('weight_kg', 70)))
        with col2:
            body_fat = st.number_input("Body Fat %", value=20.0)
        with col3:
            energy = st.slider("Energy Level", 1, 10, 7)
        notes = st.text_area("Notes")
        if st.button("📊 Log Progress"):
            try:
                requests.post(f"{API_URL}/progress/{st.session_state.user_id}/log",
                            json={"weight_kg": weight, "body_fat_percent": body_fat, "energy_level": energy, "notes": notes})
                st.success("Progress logged!")
            except:
                st.error("Failed to log")
    
    st.markdown("### 📈 Stats Over Time")
    try:
        response = requests.get(f"{API_URL}/progress/{st.session_state.user_id}/stats-chart-data?days=30")
        if response.status_code == 200:
            data = response.json()
            if data['labels']:
                fig = go.Figure()
                for stat in ['strength', 'agility', 'endurance', 'stamina']:
                    fig.add_trace(go.Scatter(x=data['labels'], y=data['datasets'][stat], mode='lines+markers', name=stat.capitalize()))
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(26, 26, 46, 0.5)', font=dict(color='#e0aaff'))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No progress data yet.")
    except:
        st.error("Failed to load data")


def render_diet_plan():
    st.markdown("<h1>🍽️ Diet Plan</h1>", unsafe_allow_html=True)
    
    try:
        response = requests.get(f"{API_URL}/diet/{st.session_state.user_id}/today")
        if response.status_code == 200:
            diet = response.json()
            
            st.markdown("### 📊 Daily Targets")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("🔥 Calories", f"{diet['nutrition']['target_calories']} kcal")
            with col2:
                st.metric("🥩 Protein", f"{diet['nutrition']['macros']['protein_grams']}g")
            with col3:
                st.metric("🍚 Carbs", f"{diet['nutrition']['macros']['carbs_grams']}g")
            with col4:
                st.metric("🥑 Fats", f"{diet['nutrition']['macros']['fats_grams']}g")
            
            st.markdown(f"**BMR:** {diet['nutrition']['bmr']} | **TDEE:** {diet['nutrition']['tdee']} kcal")
            st.markdown("---")
            st.markdown("### 🍽️ Meals")
            
            for meal_name, meal_data in diet['meals'].items():
                meal = meal_data['meal']
                with st.expander(f"**{meal_name.replace('_', ' ').title()}** - {meal_data['time']}", expanded=True):
                    st.markdown(f"### {meal['name']}")
                    if 'name_hindi' in meal:
                        st.markdown(f"*{meal.get('name_hindi', '')}*")
                    st.markdown(f"**Serving:** {meal['serving']} | **Cal:** {meal['calories']} | P: {meal['protein']}g C: {meal['carbs']}g F: {meal['fats']}g")
            
            st.markdown("---")
            response = requests.get(f"{API_URL}/diet/{st.session_state.user_id}/hydration")
            if response.status_code == 200:
                h = response.json()
                st.markdown(f"### 💧 Hydration: {h['daily_water_liters']}L ({h['glasses']} glasses)")
                st.info(f"💡 {h['tip']}")
    except:
        st.error("Failed to load diet plan")


def render_profile():
    st.markdown("<h1>⚙️ Hunter Profile</h1>", unsafe_allow_html=True)
    user = st.session_state.user_data
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Basic Info")
        st.markdown(f"**Name:** {user['name']}")
        st.markdown(f"**Email:** {user['email']}")
        st.markdown(f"**Age:** {user['age']} | **Gender:** {user['gender']}")
        st.markdown(f"**Height:** {user['height_cm']} cm | **Weight:** {user['weight_kg']} kg")
    
    with col2:
        st.markdown("### Fitness Profile")
        st.markdown(f"**Level:** {user['fitness_level']} | **Goal:** {user['goal']}")
        st.markdown(f"**Equipment:** {user['equipment']} | **Location:** {user['workout_location']}")
        st.markdown(f"**Diet:** {user['dietary_preference']} | **Time:** {user['daily_workout_minutes']} mins")
    
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Level", user['level'])
    with col2:
        st.metric("Total XP", user['total_xp'])
    with col3:
        st.metric("Workouts", user['total_workouts'])
    with col4:
        st.metric("Best Streak", f"{user['longest_streak']} days")
    
    if st.button("🚪 Logout"):
        st.session_state.user_id = None
        st.session_state.user_data = None
        st.rerun()


def main():
    init_session_state()
    if not st.session_state.user_id:
        render_login_page()
    else:
        page = render_sidebar()
        if page == "🏠 Dashboard":
            render_dashboard()
        elif page == "⚔️ Today's Quest":
            render_todays_quest()
        elif page == "📊 Progress":
            render_progress()
        elif page == "🍽️ Diet Plan":
            render_diet_plan()
        elif page == "⚙️ Profile":
            render_profile()


if __name__ == "__main__":
    main()

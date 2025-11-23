import streamlit as st
import warnings
import logging

# Suppress warnings and errors about secrets
warnings.filterwarnings('ignore')
logging.getLogger('streamlit').setLevel(logging.ERROR)

# Streamlit configuration - MUST be the first Streamlit command
st.set_page_config(
    page_title="Skill Bartering System",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items=None
)

from datetime import datetime
from database.db_manager import DatabaseManager
from auth.authentication import AuthenticationManager
from utils.validators import validate_email, validate_password, validate_skill_input
from utils.helpers import get_user_skills, search_skills, get_user_exchanges, get_user_profile, send_message, get_messages_for_exchange, mark_messages_as_read, get_unread_message_count, get_unread_count_for_exchange, accept_exchange, reject_exchange, complete_exchange, submit_rating, get_user_rating_for_exchange, get_user_stats, get_skills_by_category, get_recommended_skills, get_recommended_users, update_user_profile_picture, update_user_bio, get_user_profile_extended, get_exchange_analytics, update_social_links, get_user_social_links, save_message_attachment, _update_user_total_exchanges
import plotly.graph_objects as go
import plotly.express as px
import base64
from io import BytesIO
from PIL import Image

from utils.ui_components import animated_hero_section, glassmorphism_container_start, glassmorphism_container_end

# Initialize
db_manager = DatabaseManager()
auth_manager = AuthenticationManager()

# Uncomment the line below for initial database setup in production
# db_manager.initialize_database()

# Custom CSS
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

local_css("assets/style.css")

# Session state initialization
if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = 'login'
if 'show_welcome' not in st.session_state:
    st.session_state.show_welcome = False

def logout():
    st.session_state.user = None
    st.session_state.page = 'login'
    st.rerun()

def login_page():
    # Animated Gradient Hero Section
    st.markdown("""
    <style>
        .hero-animated {
            background: linear-gradient(-45deg, #667EEA, #764BA2, #F093FB, #F5576C);
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class='hero-animated'>
        <div class='floating-shape' style='top: -100px; left: -100px; width: 300px; height: 300px;'></div>
        <div class='floating-shape' style='bottom: -80px; right: -80px; width: 250px; height: 250px; animation-delay: 2s;'></div>
        <div style='font-size: 5rem; margin-bottom: 1rem; position: relative; z-index: 1;'>🎯</div>
        <h1 style='font-size: 3.5rem; font-weight: 900; margin: 0 0 1rem 0; letter-spacing: -2px; position: relative; z-index: 1; text-shadow: 0 4px 12px rgba(0,0,0,0.2);'>
            Skill Bartering Platform
        </h1>
        <p style='font-size: 1.5rem; margin: 0; opacity: 0.95; font-weight: 500; position: relative; z-index: 1;'>
            Learn. Teach. Grow Together.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Glassmorphism Login Form
    st.markdown("""
    <div class='login-form-container' style='background: rgba(255, 255, 255, 0.2); padding: 2rem; border-radius: 16px; box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.18);'>
    """, unsafe_allow_html=True)

    # Create tabs for login and register
    tab1, tab2 = st.tabs(["🔓 Login", "📝 Register"])

    with tab1:
        
        login_email = st.text_input("📧 Email",
            key="login_email",
            placeholder="Enter your email",
            help="Enter your institution email (@geu.ac.in or @gehu.ac.in)")

        login_password = st.text_input("🔑 Password",
            type="password",
            key="login_password",
            placeholder="Enter your password")

        if st.button("Sign In", key="login_btn", use_container_width=True):
            if login_email and login_password:
                success, user, msg = auth_manager.login(login_email, login_password)
                if success:
                    st.session_state.user = user
                    st.session_state.page = 'dashboard'
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
            else:
                st.error("Please fill all fields")

    with tab2:

        reg_email = st.text_input("📧 Email",
            key="reg_email",
            placeholder="Enter your institution email",
            help="Only @geu.ac.in and @gehu.ac.in emails are allowed")

        reg_password = st.text_input("🔑 Password",
            type="password",
            key="reg_password",
            placeholder="Create a strong password",
            help="Password must be at least 8 characters long")

        # Progressive disclosure: Show full name field only when register tab is active
        reg_full_name = st.text_input("👤 Full Name",
            key="reg_full_name",
            placeholder="Enter your full name",
            help="This will be visible to other users")

        if st.button("Create Account", key="register_btn", use_container_width=True):
            if reg_email and reg_password and reg_full_name:
                valid, msg = validate_password(reg_password)
                if not valid:
                    st.error(msg)
                else:
                    success, msg = auth_manager.register_user(reg_email, reg_password, reg_full_name)
                    if success:
                        st.success(msg)
                        st.info("Login with your credentials now!")
                    else:
                        st.error(msg)
            else:
                st.error("Please fill all fields")

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
        <div style='
            margin-top: 2rem;
            padding: 1rem;
            background: #EBF8FF;
            border-radius: 12px;
            color: #2B6CB0;
            text-align: center;
            font-size: 0.9rem;
        '>
            📧 Only @geu.ac.in and @gehu.ac.in emails are allowed
        </div>
    </div>
    """, unsafe_allow_html=True)

def dashboard_page():
    # Get unread message count
    unread_count = get_unread_message_count(st.session_state.user['id'])
    
    # Get user profile with image
    user_profile = get_user_profile_extended(st.session_state.user['id'])
    profile_image = user_profile.get('profile_image') if user_profile else None
    
    # Modern dashboard header with glassmorphism effect and notification badge
    col_header, col_notification = st.columns([6, 1])
    
    with col_header:
        # Prepare profile picture HTML
        if profile_image:
            profile_pic_html = f"<div style='width: 90px; height: 90px; border-radius: 50%; overflow: hidden; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3); border: 4px solid white; position: relative; z-index: 1; flex-shrink: 0;'><img src='data:image/png;base64,{profile_image}' style='width: 100%; height: 100%; object-fit: cover;' /></div>"
        else:
            profile_pic_html = "<div style='width: 90px; height: 90px; border-radius: 50%; background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%); display: flex; align-items: center; justify-content: center; font-size: 3rem; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3); border: 4px solid white; position: relative; z-index: 1; flex-shrink: 0;'>👤</div>"
        
        st.markdown(f"""
            <div style='background: linear-gradient(135deg, #6B46C1 0%, #9F7AEA 100%); padding: 3rem 2.5rem; border-radius: 24px; color: white; box-shadow: 0 15px 40px rgba(107, 70, 193, 0.3); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.2); position: relative; overflow: hidden; display: flex; align-items: center; gap: 2rem;'>
                <div style='position: absolute; top: -50px; right: -50px; width: 200px; height: 200px; background: rgba(255, 255, 255, 0.1); border-radius: 50%;'></div>
                {profile_pic_html}
                <div style='position: relative; z-index: 1;'>
                    <h1 style='margin: 0; font-size: 3rem; font-weight: 900; letter-spacing: -1.5px;'>🎓 Dashboard</h1>
                    <p style='margin: 0.5rem 0 0 0; font-size: 1.5rem; opacity: 0.95; font-weight: 500;'>Welcome back, {st.session_state.user['full_name']}!</p>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col_notification:
        if unread_count > 0:
            st.markdown(f"""
                    <div style='font-size: 2.5rem;'>🔔</div>
                    <div style='
                        position: absolute;
                        top: 12px;
                        right: 12px;
                        background: linear-gradient(135deg, #FF4444 0%, #FF6B6B 100%);
                        color: white;
                        border-radius: 50%;
                        width: 32px;
                        height: 32px;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 0.9rem;
                        font-weight: 800;
                        box-shadow: 0 4px 12px rgba(255, 68, 68, 0.6);
                        border: 3px solid white;
                    '>
                        {unread_count}
                    </div>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
                <div style='
                    background: linear-gradient(135deg, #6B46C1 0%, #9F7AEA 100%);
                    padding: 2.5rem;
                    border-radius: 24px;
                    color: white;
                    box-shadow: 0 15px 40px rgba(107, 70, 193, 0.3);
                    text-align: center;
                '>
                    <div style='font-size: 2.5rem; opacity: 0.9;'>🔔</div>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Modern logout and refresh buttons
    col1, col2, col3 = st.columns([5, 1, 1])
    with col2:
        if st.button(
            "🔄 Refresh",
            key="refresh_btn",
            help="Refresh the page to see latest updates"
        ):
            st.rerun()
    with col3:
        if st.button(
            "🚪 Logout",
            key="logout_btn",
            help="Click to sign out from your account"
        ):
            logout()
    
    # Enhanced tabs with modern styling
    tabs = st.tabs([
        "🎯 My Skills",
        "🔍 Browse Skills",
        "🔄 My Exchanges",
        "📊 Analytics",
        "👤 Profile"
    ])
    
    with tabs[0]:
        my_skills_tab()

    with tabs[1]:
        browse_skills_tab()

    with tabs[2]:
        exchanges_tab()

    with tabs[3]:
        analytics_tab()

    with tabs[4]:
        profile_tab()

def my_skills_tab():
    st.markdown("""
        <div style='
            background: linear-gradient(135deg, #6B46C1 0%, #9F7AEA 100%);
            padding: 3.5rem 2rem;
            border-radius: 28px;
            margin-bottom: 2rem;
            color: white;
            box-shadow: 0 20px 50px rgba(107, 70, 193, 0.4);
            text-align: center;
            position: relative;
            overflow: hidden;
        '>
            <div style='
                position: absolute;
                top: -80px;
                left: -80px;
                width: 50px;
                height: 50px;
                background: rgba(255, 255, 255, 0.08);
                border-radius: 50%;
            '>
            </div>
            <div style='font-size: 4rem; margin-bottom: 1rem; position: relative; z-index: 1;'>🎯</div>
            <h2 style='
                margin: 0 0 0.8rem 0;
                font-size: 3rem;
                font-weight: 900;
                letter-spacing: -1.5px;
                position: relative;
                z-index: 1;
                text-shadow: 0 4px 12px rgba(0,0,0,0.2);
            '>
                My Skills
            </h2>
            <p style='
                font-size: 1.3rem;
                margin: 0;
                opacity: 0.95;
                font-weight: 500;
                position: relative;
                z-index: 1;
            '>
                Showcase your talents and share what you can teach others
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Initialize the session state for showing form if not exists
    if 'show_skill_form' not in st.session_state:
        st.session_state.show_skill_form = False
    
    # Add Skill / Cancel button
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if not st.session_state.show_skill_form:
            if st.button("➕ Add New Skill", key="show_form_btn", use_container_width=True):
                st.session_state.show_skill_form = True
        else:
            if st.button("❌ Cancel", key="hide_form_btn", use_container_width=True):
                st.session_state.show_skill_form = False
    
    # Show form if state is true
    if st.session_state.show_skill_form:
        st.markdown("""
            <div style='
                background: rgba(255, 255, 255, 0.95);
                padding: 2rem;
                border-radius: 16px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.3);
                margin: 1.5rem 0;
            '>
                <h3 style='
                    color: #2D3748;
                    font-size: 1.5rem;
                    margin-bottom: 1.5rem;
                    font-weight: 700;
                '>
                    ✨ Add New Skill
                </h3>
            </div>
        """, unsafe_allow_html=True)
        
        with st.container():
            skill_name = st.text_input("🏷️ Skill Name",
                placeholder="Enter the name of your skill",
                help="Be specific and clear about the skill you're offering")
            
            col1, col2 = st.columns(2)
            with col1:
                category = st.selectbox("📚 Category", 
                    ["Programming", "Design", "Photography", "Music", "Languages", 
                     "Writing", "Marketing", "Teaching", "Business", "Other"],
                    help="Choose the category that best fits your skill")
            with col2:
                proficiency = st.selectbox("📊 Proficiency Level", 
                    ["Beginner", "Intermediate", "Advanced", "Expert"],
                    help="Be honest about your skill level")
            
            description = st.text_area("📝 Description",
                placeholder="Describe your skill, experience, and what you can offer...",
                help="Provide details about your experience and what others can expect")
            
            if st.button("✅ Add Skill", key="submit_skill_btn", use_container_width=True):
                valid, msg = validate_skill_input(skill_name, category, description)
                if valid:
                    query = '''
                        INSERT INTO skills 
                        (user_id, skill_name, category, proficiency_level, description)
                        VALUES (%s, %s, %s, %s, %s)
                    '''
                    db_manager.execute_query(query, 
                        (st.session_state.user['id'], skill_name, category, proficiency, description))
                    st.success("✨ Skill added successfully!")
                    st.session_state.show_skill_form = False
                    st.rerun()
                else:
                    st.error(msg)
    
    # Display skills
    skills = get_user_skills(st.session_state.user['id'])
    if skills:
        for skill in skills:
            st.markdown(f"""
                <div style='
                    background: rgba(255, 255, 255, 0.95);
                    padding: 1.5rem;
                    border-radius: 16px;
                    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                    backdrop-filter: blur(10px);
                    border: 1px solid rgba(255, 255, 255, 0.3);
                    margin: 1rem 0;
                    position: relative;
                '>
                    <div style='
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        margin-bottom: 1rem;
                    '>
                        <div>
                            <span style='
                                font-size: 1.2rem;
                                font-weight: 700;
                                color: #2D3748;
                            '>
                                {skill['skill_name']}
                            </span>
                            <span style='
                                background: linear-gradient(135deg, #E3F2FD 0%, #90CDF4 100%);
                                color: #2B6CB0;
                                padding: 0.3rem 0.8rem;
                                border-radius: 20px;
                                font-size: 0.9rem;
                                font-weight: 600;
                                margin-left: 0.8rem;
                            '>
                                {skill['category']}
                            </span>
                            <span style='
                                background: linear-gradient(135deg, #F3E5F5 0%, #D6BCFA 100%);
                                color: #553C9A;
                                padding: 0.3rem 0.8rem;
                                border-radius: 20px;
                                font-size: 0.9rem;
                                font-weight: 600;
                                margin-left: 0.5rem;
                            '>
                                {skill['proficiency_level']}
                            </span>
                        </div>
                    </div>
                    <div style='
                        color: #4A5568;
                        background: #F7FAFC;
                        padding: 1rem;
                        border-radius: 12px;
                        border: 1px solid #E2E8F0;
                        font-size: 1rem;
                        line-height: 1.6;
                    '>
                        {skill['description']}
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            # Show endorsements for this skill
            from utils.advanced_features import get_skill_endorsements, get_endorsement_count
            
            try:
                endorsement_count = get_endorsement_count(skill['id'])
                endorsements = get_skill_endorsements(skill['id'])
                
                if endorsement_count > 0:
                    st.markdown(f"""
                        <div style='
                            background: linear-gradient(135deg, #FFF5F5 0%, #FED7D7 100%);
                            border: 2px solid #FC8181;
                            border-radius: 12px;
                            padding: 1rem;
                            margin-top: 1rem;
                        '>
                            <div style='font-weight: 700; color: #C53030; margin-bottom: 0.5rem;'>
                                👍 {endorsement_count} Endorsement{"s" if endorsement_count != 1 else ""}
                            </div>
                    """, unsafe_allow_html=True)
                    
                    for endorsement in endorsements[:3]:  # Show first 3
                        comment = endorsement.get('comment', '')
                        comment_text = f': "{comment}"' if comment else ''
                        st.markdown(f"""
                            <div style='
                                background: white;
                                padding: 0.5rem;
                                border-radius: 8px;
                                margin: 0.3rem 0;
                                font-size: 0.9rem;
                                color: #2D3748;
                            '>
                                • <strong>{endorsement['endorser_name']}</strong>{comment_text}
                            </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("</div>", unsafe_allow_html=True)
            except:
                pass
            
            # Delete button below each skill card
            if st.button("🗑️ Delete Skill", key=f"delete_{skill['id']}", use_container_width=True,
                      help="Remove this skill from your profile"):
                db_manager.execute_query('DELETE FROM skills WHERE id = %s', (skill['id'],))
                st.rerun()
    else:
        st.markdown("""
            <div style='
                background: linear-gradient(135deg, #EBF8FF 0%, #BEE3F8 100%);
                color: #2C5282;
                padding: 2rem;
                border-radius: 12px;
                text-align: center;
                margin: 2rem 0;
                font-weight: 600;
            '>
                ✨ No skills added yet. Start by adding your first skill!
            </div>
        """, unsafe_allow_html=True)

def browse_skills_tab():
    # Initialize selected category in session state if not exists
    if 'selected_browse_category' not in st.session_state:
        st.session_state.selected_browse_category = "All Skills"
    
    # SHOW PROFILE MODAL IF REQUESTED
    if st.session_state.get('view_profile_open') and st.session_state.get('view_profile_user_id'):
        view_uid = st.session_state.view_profile_user_id
        
        # Fetch profile data
        try:
            profile_data = get_user_profile_extended(view_uid) or get_user_profile(view_uid)
        except Exception:
            profile_data = get_user_profile(view_uid)
        
        # Fetch user skills
        try:
            skills_shared = get_user_skills(view_uid) or []
        except Exception:
            skills_shared = []
        
        title_name = profile_data.get('full_name', 'User Profile') if profile_data else 'User Profile'
        
        st.markdown(f"""
            <div style='background: rgba(0,0,0,0.5); padding: 2rem; border-radius: 16px; margin-bottom: 2rem; border: 2px solid #E2E8F0;'>
                <div style='background: white; border-radius: 16px; padding: 2rem; box-shadow: 0 20px 60px rgba(0,0,0,0.3);'>
                    <h2 style='text-align: center; color: #2D3748; margin-bottom: 1.5rem; margin-top: 0;'>👤 {title_name}</h2>
        """, unsafe_allow_html=True)
        
        # Profile content
        col1, col2 = st.columns([1, 2])
        
        with col1:
            if profile_data and profile_data.get('profile_image'):
                try:
                    st.image(f"data:image/png;base64,{profile_data['profile_image']}", use_column_width=True)
                except Exception:
                    st.markdown("<div style='text-align:center; font-size:5rem'>👤</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div style='text-align:center; font-size:5rem'>👤</div>", unsafe_allow_html=True)
        
        with col2:
            if profile_data:
                st.markdown(f"""
                    <div>
                        <p><strong>👤 Name:</strong> {profile_data.get('full_name', 'N/A')}</p>
                        <p><strong>📧 Email:</strong> {profile_data.get('email', 'N/A')}</p>
                        <p><strong>⭐ Rating:</strong> {profile_data.get('rating', 0):.1f} ({profile_data.get('rating_count', 0)} reviews)</p>
                        <p><strong>📅 Joined:</strong> {profile_data.get('created_at', 'N/A')}</p>
                    </div>
                """, unsafe_allow_html=True)
                
                st.markdown("---")
                bio = profile_data.get('bio') or 'No bio provided.'
                st.markdown(f"""
                    <div>
                        <p><strong>📝 Bio:</strong></p>
                        <div style='background: #F7FAFC; padding: 1rem; border-radius: 8px; border-left: 4px solid #667EEA;'>
                            {bio}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("<h4 style='color: #2D3748;'>📚 Skills shared by this user:</h4>", unsafe_allow_html=True)
        
        if skills_shared:
            skill_cols = st.columns(2)
            for idx, s in enumerate(skills_shared):
                with skill_cols[idx % 2]:
                    st.markdown(f"""
                        <div style='background: #F7FAFC; padding: 1rem; border-radius: 12px; border-left: 4px solid #667EEA; margin: 0.5rem 0;'>
                            <strong>{s.get('skill_name')}</strong><br>
                            📚 {s.get('category')} | {s.get('proficiency_level')}
                        </div>
                    """, unsafe_allow_html=True)
        else:
            st.markdown("_No skills listed._")
        
        st.markdown("</div></div>", unsafe_allow_html=True)
        
        # Close button
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("❌ CLOSE PROFILE", key=f"close_profile_{view_uid}", use_container_width=True):
                st.session_state.view_profile_open = False
                st.session_state.view_profile_user_id = None
                st.rerun()
        
        st.markdown("<hr style='margin: 2rem 0;'>", unsafe_allow_html=True)
    
    # Hero section with gradient background
    st.markdown("""
        <div style='
            background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%);
            padding: 3.5rem 2rem;
            border-radius: 28px;
            margin-bottom: 2rem;
            color: white;
            text-align: center;
            box-shadow: 0 20px 50px rgba(102, 126, 234, 0.4);
            position: relative;
            overflow: hidden;
        '>
            <div style='
                position: absolute;
                top: -80px;
                left: -80px;
                width: 250px;
                height: 250px;
                background: rgba(255, 255, 255, 0.08);
                border-radius: 50%;
            '>
            </div>
            <div style='font-size: 4rem; margin-bottom: 1rem; position: relative; z-index: 1;'>🔍</div>
            <h1 style='
                margin: 0 0 0.8rem 0;
                font-size: 3rem;
                font-weight: 900;
                letter-spacing: -1.5px;
                position: relative;
                z-index: 1;
                text-shadow: 0 4px 12px rgba(0,0,0,0.2);
            '>
                Learn Something New Today
            </h1>
            <p style='
                font-size: 1.3rem;
                margin: 0;
                opacity: 0.95;
                font-weight: 500;
                position: relative;
                z-index: 1;
            '>
                Connect with talented students who can teach you their skills
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Enhanced search section with modern styling
    st.markdown("""
        <div style='
            background: white;
            padding: 1.5rem;
            border-radius: 16px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
            margin-bottom: 2rem;
        '>
    """, unsafe_allow_html=True)
    
    search_col1, search_col2, search_col3 = st.columns([4, 2, 1])
    with search_col1:
        search_keyword = st.text_input(
            "🔍 Search skills...",
            key="search_keyword",
            placeholder="e.g., 'guitar', 'python', 'cooking'",
            label_visibility="collapsed"
        )
    with search_col2:
        # Use the index parameter to sync with session state
        category_options = ["All Skills", "Programming", "Design", "Music", "Languages", 
                           "Sports", "Cooking", "Photography", "Writing", "Business", "Academic", "Other"]
        try:
            default_index = category_options.index(st.session_state.selected_browse_category)
        except ValueError:
            default_index = 0
            
        search_category = st.selectbox(
            "📚 Category",
            category_options,
            index=default_index,
            key="search_category_select",
            label_visibility="collapsed"
        )
        # Update session state when selectbox changes
        st.session_state.selected_browse_category = search_category
    
    with search_col3:
        st.write("")  # Spacing
        if st.button("🔄 Refresh", key="refresh_browse_skills", use_container_width=True):
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Determine the category filter - use the session state variable
    category = None if st.session_state.selected_browse_category == "All Skills" else st.session_state.selected_browse_category
    
    # Search for skills with filters
    if search_keyword:
        results = search_skills(search_keyword, category)
    else:
        # Show all skills on initial load
        results = search_skills("", category)
    
    if results:
        # Filter out user's own skills
        results = [r for r in results if r['user_id'] != st.session_state.user['id']]
        
        if results:
            st.markdown(f"""
                <div style='
                    background: linear-gradient(135deg, #D4F1F4 0%, #75E6DA 100%);
                    color: #0C7489;
                    padding: 1rem 1.5rem;
                    border-radius: 12px;
                    text-align: center;
                    margin: 2rem 0;
                    font-weight: 700;
                    font-size: 1.1rem;
                    box-shadow: 0 4px 12px rgba(12, 116, 137, 0.15);
                '>
                    ✨ Found {len(results)} skill{'' if len(results) == 1 else 's'} available for exchange
                </div>
            """, unsafe_allow_html=True)
            
            # Display skills in a horizontal card grid (3 columns)
            cols_per_row = 3
            for idx in range(0, len(results), cols_per_row):
                cols = st.columns(cols_per_row)
                
                for col_idx, result in enumerate(results[idx:idx + cols_per_row]):
                    with cols[col_idx]:
                        # Determine skill icon based on category
                        category_icons = {
                            "Programming": "💻",
                            "Design": "🎨", 
                            "Music": "🎵",
                            "Languages": "🌍",
                            "Sports": "⚽",
                            "Cooking": "🍳",
                            "Photography": "📸",
                            "Writing": "✍️",
                            "Business": "💼",
                            "Academic": "📚",
                            "Other": "🎯"
                        }
                        skill_icon = category_icons.get(result['category'], "🎯")
                        
                        # Proficiency level badge color
                        proficiency_colors = {
                            "Beginner": {"bg": "#C6F6D5", "color": "#22543D", "icon": "🌱"},
                            "Intermediate": {"bg": "#BEE3F8", "color": "#2C5282", "icon": "🌿"},
                            "Advanced": {"bg": "#E9D8FD", "color": "#44337A", "icon": "🌳"},
                            "Expert": {"bg": "#FED7D7", "color": "#742A2A", "icon": "🏆"}
                        }
                        prof_style = proficiency_colors.get(result['proficiency_level'], {"bg": "#E2E8F0", "color": "#2D3748", "icon": "⭐"})
                        
                        # Prepare profile picture
                        profile_image = result.get('profile_image')
                        if profile_image:
                            profile_pic_html = f'<img src="data:image/png;base64,{profile_image}" style="width: 100%; height: 100%; object-fit: cover;" />'
                        else:
                            profile_pic_html = '<div style="font-size: 2.5rem;">👤</div>'
                        
                        # Skill card (HTML card WITHOUT the rating inside - moved below)
                        st.markdown(f"""
                            <div style='background: white; border-radius: 20px; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12); margin: 1rem 0; overflow: hidden; border: 2px solid #E2E8F0; display: flex; flex-direction: column;'>
                                <div style='background: {prof_style["bg"]}; padding: 1rem 1.2rem; display: flex; justify-content: space-between; align-items: center;'>
                                    <span style='background: rgba(255, 255, 255, 0.95); color: {prof_style["color"]}; padding: 0.4rem 1rem; border-radius: 20px; font-size: 0.85rem; font-weight: 700;'>
                                        {skill_icon} {result['category']}
                                    </span>
                                    <span style='color: {prof_style["color"]}; font-weight: 700; font-size: 0.85rem;'>
                                        {prof_style["icon"]} {result['proficiency_level']}
                                    </span>
                                </div>
                                <div style='padding: 1.5rem; flex-grow: 1; display: flex; flex-direction: column;'>
                                    <div style='text-align: center; margin-bottom: 1.2rem;'>
                                        <div style='width: 80px; height: 80px; border-radius: 50%; background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%); display: inline-flex; align-items: center; justify-content: center; box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4); border: 4px solid white; margin: 0 auto; overflow: hidden;'>
                                            {profile_pic_html}
                                        </div>
                                    </div>
                                    <h3 style='margin: 0 0 1rem 0; font-size: 1.4rem; font-weight: 800; color: #2D3748; text-align: center; line-height: 1.3; min-height: 3.6rem; display: flex; align-items: center; justify-content: center;'>
                                        {result['skill_name']}
                                    </h3>
                                    <p style='color: #4A5568; font-size: 0.95rem; line-height: 1.6; background: #F7FAFC; padding: 1rem; border-radius: 12px; margin-bottom: 1rem; min-height: 6rem; max-height: 6rem; overflow: hidden; text-overflow: ellipsis;'>
                                        {result['description']}
                                    </p>
                                    <div style='background: linear-gradient(135deg, #F7FAFC 0%, #EDF2F7 100%); padding: 1rem; border-radius: 12px; margin-bottom: 1rem; border: 1px solid #E2E8F0;'>
                                        <div style='font-weight: 700; color: #2D3748; font-size: 1rem; margin-bottom: 0.4rem; text-align: center;'>
                                            {result['full_name']}
                                        </div>
                                        <div style='color: #718096; font-size: 0.85rem; text-align: center; word-break: break-all;'>
                                            📧 {result['email']}
                                        </div>
                                    </div>
                                </div>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        # Initialize session state for view_profile
                        if 'view_profile_open' not in st.session_state:
                            st.session_state.view_profile_open = False
                            st.session_state.view_profile_user_id = None
                        
                        # VIEW PROFILE BUTTON - POSITIONED ABOVE RATING
                        if st.button("👤 VIEW PROFILE", key=f"view_profile_{result['user_id']}_{result['id']}", use_container_width=True):
                            st.session_state.view_profile_open = True
                            st.session_state.view_profile_user_id = result['user_id']
                            st.rerun()
                        
                        # Rating display (after button)
                        st.markdown(f"""
                            <div style='background: linear-gradient(135deg, #FFF3CD 0%, #FFE082 100%); padding: 0.8rem; border-radius: 15px; text-align: center; font-weight: 700; font-size: 1.1rem; color: #F57F17; box-shadow: 0 4px 12px rgba(245, 127, 23, 0.2);'>
                                ⭐ {result['rating']:.1f} Rating
                            </div>
                        """, unsafe_allow_html=True)
                        
                        # Show endorsement count
                        from utils.advanced_features import get_endorsement_count, endorse_skill
                        
                        try:
                            endorsement_count = get_endorsement_count(result['id'])
                            st.markdown(f"""
                                <div style='
                                    background: linear-gradient(135deg, #E6FFFA 0%, #B2F5EA 100%);
                                    padding: 0.8rem 1rem;
                                    border-radius: 15px;
                                    text-align: center;
                                    color: #234E52;
                                    font-weight: 700;
                                    font-size: 0.95rem;
                                    margin: 0.8rem 0;
                                    box-shadow: 0 4px 12px rgba(35, 78, 82, 0.15);
                                '>
                                    👍 {endorsement_count} Endorsement{"s" if endorsement_count != 1 else ""}
                                </div>
                            """, unsafe_allow_html=True)
                            
                            if result['user_id'] != st.session_state.user['id']:
                                if st.button("👍 Endorse This Skill", key=f"endorse_{result['id']}", use_container_width=True):
                                    if endorse_skill(result['id'], st.session_state.user['id'], "Great skill!"):
                                        st.success("✅ Skill endorsed!")
                                        st.rerun()
                                    else:
                                        st.info("You've already endorsed this skill!")
                        except:
                            pass

                        # Exchange proposal section
                        user_skills = get_user_skills(st.session_state.user['id'])
                        user_skills = sorted(user_skills, key=lambda x: x['skill_name'])

                        if not user_skills:
                            st.info("💡 Add skills first!")
                        elif result['user_id'] == st.session_state.user['id']:
                            st.info("ℹ️ Your skill")
                        else:
                            # Check if an exchange already exists
                            check_query = """
                                SELECT id FROM exchanges
                                WHERE ((initiator_id = %s AND recipient_id = %s) OR
                                      (initiator_id = %s AND recipient_id = %s)) AND
                                      status = 'pending'
                            """
                            existing_exchange = db_manager.fetch_one(check_query, (
                                st.session_state.user['id'], result['user_id'],
                                result['user_id'], st.session_state.user['id']
                            ))

                            if existing_exchange:
                                st.warning("⏳ Pending exchange!")
                            else:
                                # Create expandable form for exchange proposal
                                with st.expander("💬 Propose Exchange", expanded=False):
                                    with st.form(key=f"exchange_form_{result['id']}"):
                                        st.markdown("**🎯 Choose your skill to offer in exchange:**")

                                        # Create options for skill selection
                                        skill_options = {
                                            skill['id']: f"{skill['skill_name']} ({skill['category']} - {skill['proficiency_level']})" 
                                            for skill in user_skills
                                        }

                                        selected_skill_id = st.selectbox(
                                            "Your skill:",
                                            options=list(skill_options.keys()),
                                            format_func=lambda x: skill_options[x],
                                            key=f"skill_select_{result['id']}",
                                            label_visibility="collapsed"
                                        )

                                        col1, col2 = st.columns([1, 1])
                                        with col2:
                                            submitted = st.form_submit_button(
                                                "🚀 Send Proposal",
                                                use_container_width=True,
                                                type="primary"
                                            )

                                        if submitted:
                                            try:
                                                # Create exchange in database
                                                exchange_query = """
                                                    INSERT INTO exchanges
                                                    (initiator_id, recipient_id, initiator_skill_id, recipient_skill_id, status)
                                                    VALUES (%s, %s, %s, %s, %s)
                                                """

                                                db_manager.execute_query(exchange_query, (
                                                    st.session_state.user['id'],
                                                    result['user_id'],
                                                    selected_skill_id,
                                                    result['id'],
                                                    'pending'
                                                ))
                                                # Update total_exchanges count for both users
                                                _update_user_total_exchanges(st.session_state.user['id'])
                                                _update_user_total_exchanges(result['user_id'])
                                                st.success("✅ Exchange proposal sent successfully!")
                                                st.rerun()

                                            except Exception as db_error:
                                                st.error(f"❌ Database error: {str(db_error)}")
                        
                        st.markdown("<br>", unsafe_allow_html=True)
        else:
            # All results were user's own skills
            st.markdown("""
                <div style='
                    background: linear-gradient(135deg, #FFF5F5 0%, #FED7D7 100%);
                    color: #C53030;
                    padding: 3rem;
                    border-radius: 20px;
                    text-align: center;
                    margin: 2rem 0;
                    font-weight: 700;
                    font-size: 1.2rem;
                    box-shadow: 0 8px 24px rgba(197, 48, 48, 0.15);
                '>
                    <div style='font-size: 3rem; margin-bottom: 1rem;'>👥</div>
                    <div style='margin-bottom: 0.5rem;'>No skills from other users available yet</div>
                    <div style='font-size: 1rem; font-weight: 500; opacity: 0.9;'>
                        Invite others to join and share their skills!
                    </div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style='
                background: linear-gradient(135deg, #FFF5F5 0%, #FED7D7 100%);
                color: #C53030;
                padding: 3rem;
                border-radius: 20px;
                text-align: center;
                margin: 2rem 0;
                font-weight: 700;
                font-size: 1.2rem;
                box-shadow: 0 8px 24px rgba(197, 48, 48, 0.15);
            '>
                <div style='font-size: 3rem; margin-bottom: 1rem;'>🔍</div>
                <div style='margin-bottom: 0.5rem;'>No skills found matching your criteria</div>
                <div style='font-size: 1rem; font-weight: 500; opacity: 0.9;'>
                    Try different search terms or browse all categories!
                </div>
            </div>
        """, unsafe_allow_html=True)



def exchanges_tab():
    st.markdown("""
        <div style='
            background: linear-gradient(135deg, #6B46C1 0%, #9F7AEA 100%);
            padding: 3.5rem 2rem;
            border-radius: 28px;
            margin-bottom: 2rem;
            color: white;
            box-shadow: 0 20px 50px rgba(107, 70, 193, 0.4);
            text-align: center;
            position: relative;
            overflow: hidden;
        '>
            <div style='
                position: absolute;
                bottom: -70px;
                right: -70px;
                width: 220px;
                height: 220px;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 50%;
            '>
            </div>
            <div style='font-size: 4rem; margin-bottom: 1rem; position: relative; z-index: 1;'>🔄</div>
            <h2 style='
                margin: 0 0 0.8rem 0;
                font-size: 3rem;
                font-weight: 900;
                letter-spacing: -1.5px;
                position: relative;
                z-index: 1;
                text-shadow: 0 4px 12px rgba(0,0,0,0.2);
            '>
                My Exchanges
            </h2>
            <p style='
                font-size: 1.3rem;
                margin: 0;
                opacity: 0.95;
                font-weight: 500;
                position: relative;
                z-index: 1;
            '>
                Track your skill exchange progress and conversations
            </p>
        </div>
    """, unsafe_allow_html=True)

    try:
        exchanges = get_user_exchanges(st.session_state.user['id'])
    except Exception as e:
        st.error(f"Error loading exchanges: {str(e)}")
        exchanges = []
    
    if exchanges:
        # Display exchanges in horizontal card grid (3 columns)
        cols_per_row = 3
        for idx in range(0, len(exchanges), cols_per_row):
            cols = st.columns(cols_per_row)
            
            for col_idx, exchange in enumerate(exchanges[idx:idx + cols_per_row]):
                with cols[col_idx]:
                    # Safe status style lookup with default
                    status_styles_map = {
                        "completed": {
                            "bg": "linear-gradient(135deg, #C6F6D5 0%, #9AE6B4 100%)",
                            "color": "#276749",
                            "icon": "✅"
                        },
                        "accepted": {
                            "bg": "linear-gradient(135deg, #FEFCBF 0%, #F6E05E 100%)",
                            "color": "#975A16",
                            "icon": "🤝"
                        },
                        "pending": {
                            "bg": "linear-gradient(135deg, #E9D8FD 0%, #D6BCFA 100%)",
                            "color": "#553C9A",
                            "icon": "⏳"
                        },
                        "rejected": {
                            "bg": "linear-gradient(135deg, #FED7D7 0%, #FC8181 100%)",
                            "color": "#C53030",
                            "icon": "❌"
                        }
                    }
                    
                    # Get status style with default fallback
                    status_style = status_styles_map.get(
                        exchange.get('status', 'pending'),
                        {
                            "bg": "linear-gradient(135deg, #E2E8F0 0%, #CBD5E0 100%)",
                            "color": "#4A5568",
                            "icon": "❓"
                        }
                    )

                    # Determine user-centric display
                    if exchange['initiator_id'] == st.session_state.user['id']:
                        offering_skill = exchange.get('initiator_skill') or '[Skill deleted]'
                        requesting_skill = exchange.get('recipient_skill') or '[Skill deleted]'
                        other_person = exchange.get('recipient_name') or '[User not found]'
                        other_person_image = exchange.get('recipient_image')
                    else:
                        offering_skill = exchange.get('recipient_skill') or '[Skill deleted]'
                        requesting_skill = exchange.get('initiator_skill') or '[Skill deleted]'
                        other_person = exchange.get('initiator_name') or '[User not found]'
                        other_person_image = exchange.get('initiator_image')

                    # Extract style values
                    status_icon = status_style['icon']
                    exchange_status = exchange.get('status', 'unknown').upper()
                    exchange_id = exchange.get('id', '')
                    exchange_created = str(exchange.get('created_at', '')).split()[0] if exchange.get('created_at') else 'N/A'

                    # Prepare profile picture
                    if other_person_image:
                        profile_pic_html = f'<img src="data:image/png;base64,{other_person_image}" style="width: 100%; height: 100%; object-fit: cover;" />'
                    else:
                        profile_pic_html = '<div style="font-size: 2rem;">👤</div>'

                    # Display exchange card
                    st.markdown(f"""
                        <div style='background: white; border-radius: 20px; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12); margin: 1rem 0; overflow: hidden; border: 2px solid #E2E8F0;'>
                            <div style='background: {status_style["bg"]}; padding: 1rem; text-align: center;'>
                                <div style='font-size: 2rem; margin-bottom: 0.5rem;'>{status_icon}</div>
                                <div style='color: {status_style["color"]}; font-weight: 800; font-size: 1.1rem;'>{exchange_status}</div>
                                <div style='color: {status_style["color"]}; font-size: 0.85rem; margin-top: 0.3rem;'>ID: {exchange_id}</div>
                            </div>
                            <div style='padding: 1.5rem;'>
                                <div style='text-align: center; margin-bottom: 1.2rem;'>
                                    <div style='width: 70px; height: 70px; border-radius: 50%; background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%); display: inline-flex; align-items: center; justify-content: center; box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4); border: 3px solid white; margin: 0 auto; overflow: hidden;'>
                                        {profile_pic_html}
                                    </div>
                                    <div style='font-weight: 700; color: #2D3748; font-size: 1.1rem; margin-top: 0.8rem;'>{other_person}</div>
                                    <div style='color: #718096; font-size: 0.85rem; margin-top: 0.3rem;'>📅 {exchange_created}</div>
                                </div>
                                <div style='background: #F7FAFC; padding: 1rem; border-radius: 12px; margin-bottom: 1rem; border-left: 4px solid #4299E1;'>
                                    <div style='font-weight: 700; color: #2D3748; font-size: 0.85rem; margin-bottom: 0.5rem;'>� You're Offering:</div>
                                    <div style='color: #4A5568; font-size: 0.95rem;'>{offering_skill}</div>
                                </div>
                                <div style='background: #F7FAFC; padding: 1rem; border-radius: 12px; margin-bottom: 1rem; border-left: 4px solid #48BB78;'>
                                    <div style='font-weight: 700; color: #2D3748; font-size: 0.85rem; margin-bottom: 0.5rem;'>� You're Requesting:</div>
                                    <div style='color: #4A5568; font-size: 0.95rem;'>{requesting_skill}</div>
                                </div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Action buttons for pending exchanges
                    if exchange['status'] == 'pending':
                        is_recipient = exchange['recipient_id'] == st.session_state.user['id']
                        
                        if is_recipient:
                            col1, col2 = st.columns(2)
                            with col1:
                                if st.button("✅ Accept", key=f"accept_{exchange['id']}", use_container_width=True):
                                    if accept_exchange(exchange['id'], st.session_state.user['id']):
                                        st.success("✅ Accepted!")
                                        st.rerun()
                                    else:
                                        st.error("Failed to accept.")
                            with col2:
                                if st.button("❌ Reject", key=f"reject_{exchange['id']}", use_container_width=True):
                                    if reject_exchange(exchange['id'], st.session_state.user['id']):
                                        st.success("Exchange rejected.")
                                        st.rerun()
                                    else:
                                        st.error("Failed to reject.")
                    
                    # Chat section
                    if exchange['initiator_id'] == st.session_state.user['id']:
                        chat_partner_name = exchange.get('recipient_name') or 'Unknown User'
                    else:
                        chat_partner_name = exchange.get('initiator_name') or 'Unknown User'
                    
                    unread_count = get_unread_count_for_exchange(exchange['id'], st.session_state.user['id'])
                    unread_badge = f" 🔴 {unread_count}" if unread_count > 0 else ""
                    
                    with st.expander(f"💬 Chat with {chat_partner_name}{unread_badge}", expanded=False):
                        # Mark messages as read
                        mark_messages_as_read(exchange['id'], st.session_state.user['id'])
                        
                        # Display messages in a styled container
                        st.markdown("""
                            <div style='background: #F7FAFC; padding: 1rem; border-radius: 12px; max-height: 400px; overflow-y: auto; margin-bottom: 1rem;'>
                        """, unsafe_allow_html=True)
                        
                        messages = get_messages_for_exchange(exchange['id'])
                        if messages:
                            for msg in messages:
                                is_sent = msg['sender_id'] == st.session_state.user['id']
                                
                                # Check if message has attachment
                                has_attachment = msg.get('attachment_name') and msg.get('attachment_data')
                                
                                if is_sent:
                                    st.markdown(f"""
                                        <div style='background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%); color: white; padding: 0.8rem 1rem; border-radius: 15px 15px 5px 15px; margin: 0.5rem 0; margin-left: 20%; box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);'>
                                            <div style='font-weight: 600; margin-bottom: 0.3rem;'>You</div>
                                            <div>{msg['message']}</div>
                                            <div style='font-size: 0.75rem; opacity: 0.8; margin-top: 0.3rem;'>🕐 {str(msg['created_at']).split('.')[0]}</div>
                                        </div>
                                    """, unsafe_allow_html=True)
                                else:
                                    st.markdown(f"""
                                        <div style='background: white; color: #2D3748; padding: 0.8rem 1rem; border-radius: 15px 15px 15px 5px; margin: 0.5rem 0; margin-right: 20%; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1); border: 1px solid #E2E8F0;'>
                                            <div style='font-weight: 600; color: #6B46C1; margin-bottom: 0.3rem;'>{msg['sender_name']}</div>
                                            <div>{msg['message']}</div>
                                            <div style='font-size: 0.75rem; color: #718096; margin-top: 0.3rem;'>🕐 {str(msg['created_at']).split('.')[0]}</div>
                                        </div>
                                    """, unsafe_allow_html=True)
                                
                                # Display attachment if present
                                if has_attachment:
                                    import base64
                                    attachment_name = msg['attachment_name']
                                    attachment_data = msg['attachment_data']
                                    attachment_type = msg.get('attachment_type', '')
                                    
                                    # Check file type
                                    is_image = any(ext in attachment_name.lower() for ext in ['.png', '.jpg', '.jpeg', '.gif'])
                                    is_video = any(ext in attachment_name.lower() for ext in ['.mp4', '.avi', '.mov', '.mkv'])
                                    
                                    if is_image:
                                        # Display image
                                        st.markdown(f"""
                                            <div style='margin: 0.5rem 0; {"margin-left: 20%;" if is_sent else "margin-right: 20%;"}'>
                                                <img src="data:image/png;base64,{attachment_data}" style="max-width: 300px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);" />
                                            </div>
                                        """, unsafe_allow_html=True)
                                    elif is_video:
                                        # Display video icon with download
                                        st.markdown(f"""
                                            <div style='margin: 0.5rem 0; {"margin-left: 20%;" if is_sent else "margin-right: 20%;"}'>
                                                <div style='background: #F7FAFC; padding: 1rem; border-radius: 12px; text-align: center;'>
                                                    <div style='font-size: 2rem;'>🎥</div>
                                                    <div style='font-weight: 600; color: #2D3748; margin-top: 0.5rem;'>{attachment_name}</div>
                                                </div>
                                            </div>
                                        """, unsafe_allow_html=True)
                                    else:
                                        # Display file icon
                                        st.markdown(f"""
                                            <div style='margin: 0.5rem 0; {"margin-left: 20%;" if is_sent else "margin-right: 20%;"}'>
                                                <div style='background: #F7FAFC; padding: 1rem; border-radius: 12px; text-align: center;'>
                                                    <div style='font-size: 2rem;'>📄</div>
                                                    <div style='font-weight: 600; color: #2D3748; margin-top: 0.5rem;'>{attachment_name}</div>
                                                </div>
                                            </div>
                                        """, unsafe_allow_html=True)
                                    
                                    # Download button
                                    try:
                                        file_bytes = base64.b64decode(attachment_data)
                                        st.download_button(
                                            label=f"⬇️ Download {attachment_name}",
                                            data=file_bytes,
                                            file_name=attachment_name,
                                            mime=attachment_type,
                                            key=f"download_{msg['id']}",
                                            use_container_width=False
                                        )
                                    except:
                                        pass
                        else:
                            st.info("💬 No messages yet. Start the conversation!")
                        
                        st.markdown("</div>", unsafe_allow_html=True)
                        
                        # Send message form with file upload
                        with st.form(key=f"msg_form_{exchange['id']}"):
                            message_text = st.text_area("✍️ Type your message:", key=f"msg_{exchange['id']}", height=80, placeholder="Write something...")
                            
                            # File upload
                            uploaded_file = st.file_uploader(
                                "📎 Attach file (Image, Video, PDF, Doc)",
                                type=['png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx', 'txt', 'mp4', 'avi', 'mov', 'mkv'],
                                key=f"file_{exchange['id']}",
                                help="Upload images, videos, or documents (Max 200MB)"
                            )
                            
                            send_btn = st.form_submit_button("📤 Send Message", use_container_width=True, type="primary")
                            
                            if send_btn:
                                other_user_id = exchange['recipient_id'] if exchange['initiator_id'] == st.session_state.user['id'] else exchange['initiator_id']
                                
                                # Check if there's content to send
                                has_text = message_text and message_text.strip()
                                has_file = uploaded_file is not None
                                
                                if has_file:
                                    # Handle file upload
                                    try:
                                        # Read and encode file
                                        file_bytes = uploaded_file.read()
                                        import base64
                                        file_data = base64.b64encode(file_bytes).decode('utf-8')
                                        
                                        # Save message with attachment
                                        save_message_attachment(
                                            exchange['id'],
                                            st.session_state.user['id'],
                                            other_user_id,
                                            uploaded_file.name,
                                            file_data,
                                            uploaded_file.type
                                        )
                                        
                                        # Also send text message if provided
                                        if has_text:
                                            send_message(exchange['id'], st.session_state.user['id'], other_user_id, message_text.strip())
                                        
                                        st.success("✅ File sent successfully!")
                                        st.rerun()
                                    except Exception as e:
                                        st.error(f"❌ Failed to send file: {str(e)}")
                                
                                elif has_text:
                                    # Handle text-only message
                                    try:
                                        send_message(exchange['id'], st.session_state.user['id'], other_user_id, message_text.strip())
                                        st.success("✅ Message sent!")
                                        st.rerun()
                                    except Exception as e:
                                        st.error(f"❌ Error sending message: {str(e)}")
                                else:
                                    st.warning("⚠️ Please enter a message or attach a file.")
                    
                    # Complete exchange button
                    if exchange['status'] == 'accepted':
                        if st.button("✅ Mark as Completed", key=f"complete_{exchange['id']}", use_container_width=True):
                            if complete_exchange(exchange['id'], st.session_state.user['id']):
                                st.success("🎉 Exchange completed!")
                                st.rerun()
                            else:
                                st.error("Failed to complete exchange.")
    else:
        st.markdown("""
            <div style='
                background: linear-gradient(135deg, #EBF8FF 0%, #BEE3F8 100%);
                color: #2C5282;
                padding: 2rem;
                border-radius: 12px;
                text-align: center;
                margin: 2rem 0;
                font-weight: 600;
            '>
                🔄 No exchanges yet. Start by proposing a skill exchange!
            </div>
        """, unsafe_allow_html=True)


def analytics_tab():
    st.markdown("""
        <div style='
            background: linear-gradient(135deg, #6B46C1 0%, #9F7AEA 100%);
            padding: 3.5rem 2rem;
            border-radius: 28px;
            margin-bottom: 2rem;
            color: white;
            box-shadow: 0 20px 50px rgba(107, 70, 193, 0.4);
            text-align: center;
            position: relative;
            overflow: hidden;
        '>
            <div style='
                position: absolute;
                top: -80px;
                right: -80px;
                width: 250px;
                height: 250px;
                background: rgba(255, 255, 255, 0.08);
                border-radius: 50%;
            '>
            </div>
            <div style='font-size: 4rem; margin-bottom: 1rem; position: relative; z-index: 1;'>📊</div>
            <h2 style='
                margin: 0 0 0.8rem 0;
                font-size: 3rem;
                font-weight: 900;
                letter-spacing: -1.5px;
                position: relative;
                z-index: 1;
                text-shadow: 0 4px 12px rgba(0,0,0,0.2);
            '>
                Analytics Dashboard
            </h2>
            <p style='
                font-size: 1.3rem;
                margin: 0;
                opacity: 0.95;
                font-weight: 500;
                position: relative;
                z-index: 1;
            '>
                Visualize your skill-sharing journey with detailed insights
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Get analytics data
    analytics = get_exchange_analytics(st.session_state.user['id'])
    user_stats = get_user_stats(st.session_state.user['id'])

    # Display key metrics
    st.markdown("""
        <div style='
            background: linear-gradient(145deg, rgba(255, 255, 255, 0.98) 0%, rgba(248, 250, 252, 0.95) 100%);
            padding: 2.5rem;
            border-radius: 24px;
            box-shadow: 0 15px 45px rgba(0, 0, 0, 0.12);
            backdrop-filter: blur(12px);
            border: 2px solid rgba(255, 255, 255, 0.5);
            margin: 1.5rem 0;
        '>
            <h3 style='
                color: #1A202C;
                font-size: 1.8rem;
                margin-bottom: 2rem;
                font-weight: 800;
                letter-spacing: -0.5px;
            '>
                📈 Key Metrics
            </h3>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%);
                padding: 2rem;
                border-radius: 16px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
            '>
                <div style='font-size: 2.5rem; font-weight: 800;'>{user_stats['skill_count']}</div>
                <div style='font-size: 1rem; opacity: 0.9; margin-top: 0.5rem;'>Total Skills</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #F093FB 0%, #F5576C 100%);
                padding: 2rem;
                border-radius: 16px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 16px rgba(240, 147, 251, 0.3);
            '>
                <div style='font-size: 2.5rem; font-weight: 800;'>{user_stats['total_exchanges']}</div>
                <div style='font-size: 1rem; opacity: 0.9; margin-top: 0.5rem;'>Total Exchanges</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #4FACFE 0%, #00F2FE 100%);
                padding: 2rem;
                border-radius: 16px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 16px rgba(79, 172, 254, 0.3);
            '>
                <div style='font-size: 2.5rem; font-weight: 800;'>{user_stats['completed_exchanges']}</div>
                <div style='font-size: 1rem; opacity: 0.9; margin-top: 0.5rem;'>Completed</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #43E97B 0%, #38F9D7 100%);
                padding: 2rem;
                border-radius: 16px;
                color: white;
                text-align: center;
                box-shadow: 0 8px 16px rgba(67, 233, 123, 0.3);
            '>
                <div style='font-size: 2.5rem; font-weight: 800;'>{user_stats['community_points']}</div>
                <div style='font-size: 1rem; opacity: 0.9; margin-top: 0.5rem;'>Points</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Skills Distribution Chart
    if analytics['skills_distribution']:
        st.markdown("""
            <div style='
                background: rgba(255, 255, 255, 0.95);
                padding: 2rem;
                border-radius: 16px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                margin: 1rem 0;
            '>
                <h3 style='
                    color: #2D3748;
                    font-size: 1.3rem;
                    margin-bottom: 1rem;
                    font-weight: 700;
                '>
                    🎯 Skills by Category
                </h3>
            </div>
        """, unsafe_allow_html=True)

        # Create pie chart for skills distribution
        categories = [item['category'] for item in analytics['skills_distribution']]
        counts = [item['count'] for item in analytics['skills_distribution']]
        
        fig = go.Figure(data=[go.Pie(
            labels=categories,
            values=counts,
            hole=0.4,
            marker=dict(
                colors=['#667EEA', '#764BA2', '#F093FB', '#F5576C', '#4FACFE', '#00F2FE', '#43E97B', '#38F9D7', '#FA709A', '#FEE140'],
                line=dict(color='white', width=2)
            ),
            textinfo='label+percent',
            textfont=dict(size=14, color='white', family='Poppins'),
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
        )])
        
        fig.update_layout(
            showlegend=True,
            height=400,
            margin=dict(t=20, b=20, l=20, r=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Poppins', size=14, color='#2D3748'),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.2,
                xanchor="center",
                x=0.5
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Add skills to see your skills distribution!")

    # Exchange Status Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div style='
                background: rgba(255, 255, 255, 0.95);
                padding: 2rem;
                border-radius: 16px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                margin: 1rem 0;
            '>
                <h3 style='
                    color: #2D3748;
                    font-size: 1.3rem;
                    margin-bottom: 1rem;
                    font-weight: 700;
                '>
                    📊 Exchange Status
                </h3>
            </div>
        """, unsafe_allow_html=True)

        if user_stats['total_exchanges'] > 0:
            status_data = {
                'Completed': user_stats['completed_exchanges'],
                'Pending': user_stats['pending_exchanges'],
                'Other': user_stats['total_exchanges'] - user_stats['completed_exchanges'] - user_stats['pending_exchanges']
            }
            
            # Remove 'Other' if it's 0
            status_data = {k: v for k, v in status_data.items() if v > 0}
            
            fig2 = go.Figure(data=[go.Bar(
                x=list(status_data.keys()),
                y=list(status_data.values()),
                marker=dict(
                    color=['#43E97B', '#F5576C', '#667EEA'],
                    line=dict(color='white', width=2)
                ),
                text=list(status_data.values()),
                textposition='outside',
                textfont=dict(size=16, color='#2D3748', family='Poppins'),
                hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
            )])
            
            fig2.update_layout(
                height=350,
                margin=dict(t=20, b=60, l=40, r=20),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family='Poppins', size=14, color='#2D3748'),
                xaxis=dict(
                    showgrid=False,
                    showline=False,
                    title=None
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(0,0,0,0.05)',
                    showline=False,
                    title='Count'
                )
            )
            
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No exchanges yet. Start exchanging to see analytics!")

    with col2:
        st.markdown("""
            <div style='
                background: rgba(255, 255, 255, 0.95);
                padding: 2rem;
                border-radius: 16px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                margin: 1rem 0;
            '>
                <h3 style='
                    color: #2D3748;
                    font-size: 1.3rem;
                    margin-bottom: 1rem;
                    font-weight: 700;
                '>
                    🏆 Achievement Badge
                </h3>
            </div>
        """, unsafe_allow_html=True)

        # Badge display
        badge_colors = {
            'Gold': 'linear-gradient(135deg, #FFD700 0%, #FFA500 100%)',
            'Silver': 'linear-gradient(135deg, #C0C0C0 0%, #808080 100%)',
            'Bronze': 'linear-gradient(135deg, #CD7F32 0%, #8B4513 100%)',
            'Newcomer': 'linear-gradient(135deg, #667EEA 0%, #764BA2 100%)'
        }
        
        badge_icons = {
            'Gold': '🥇',
            'Silver': '🥈',
            'Bronze': '🥉',
            'Newcomer': '🌟'
        }
        
        badge = user_stats['badge']
        
        st.markdown(f"""
            <div style='
                background: {badge_colors[badge]};
                padding: 3rem 2rem;
                border-radius: 16px;
                color: white;
                text-align: center;
                box-shadow: 0 12px 24px rgba(0, 0, 0, 0.2);
                margin-top: 1rem;
            '>
                <div style='font-size: 4rem; margin-bottom: 1rem;'>{badge_icons[badge]}</div>
                <div style='font-size: 1.8rem; font-weight: 800; margin-bottom: 0.5rem;'>{badge}</div>
                <div style='font-size: 1.1rem; opacity: 0.9;'>{user_stats['community_points']} Points</div>
            </div>
        """, unsafe_allow_html=True)

        # Badge criteria
        st.markdown("""
            <div style='
                background: #F7FAFC;
                padding: 1rem;
                border-radius: 12px;
                margin-top: 1rem;
                font-size: 0.9rem;
                color: #4A5568;
            '>
                <b>Badge Levels:</b><br>
                🥇 Gold: 100+ points<br>
                🥈 Silver: 50-99 points<br>
                🥉 Bronze: 10-49 points<br>
                🌟 Newcomer: 0-9 points<br>
                <i style='font-size: 0.85rem; opacity: 0.8;'>Earn 10 points per completed exchange!</i>
            </div>
        """, unsafe_allow_html=True)

    # Rating Distribution
    if analytics['ratings_distribution']:
        st.markdown("""
            <div style='
                background: rgba(255, 255, 255, 0.95);
                padding: 2rem;
                border-radius: 16px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                margin: 1.5rem 0;
            '>
                <h3 style='
                    color: #2D3748;
                    font-size: 1.3rem;
                    margin-bottom: 1rem;
                    font-weight: 700;
                '>
                    ⭐ Ratings Received
                </h3>
            </div>
        """, unsafe_allow_html=True)

        ratings = [item['rating'] for item in analytics['ratings_distribution']]
        rating_counts = [item['count'] for item in analytics['ratings_distribution']]
        
        fig3 = go.Figure(data=[go.Bar(
            x=['⭐' * r for r in ratings],
            y=rating_counts,
            marker=dict(
                color='#FFD700',
                line=dict(color='#FFA500', width=2)
            ),
            text=rating_counts,
            textposition='outside',
            textfont=dict(size=16, color='#2D3748', family='Poppins'),
            hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>'
        )])
        
        fig3.update_layout(
            height=350,
            margin=dict(t=20, b=60, l=40, r=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Poppins', size=14, color='#2D3748'),
            xaxis=dict(
                showgrid=False,
                showline=False,
                title='Rating'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='rgba(0,0,0,0.05)',
                showline=False,
                title='Count'
            )
        )
        
        st.plotly_chart(fig3, use_container_width=True)

def profile_tab():
    st.markdown("""
        <div style='
            background: linear-gradient(135deg, #6B46C1 0%, #9F7AEA 100%);
            padding: 3.5rem 2rem;
            border-radius: 28px;
            margin-bottom: 2rem;
            color: white;
            box-shadow: 0 20px 50px rgba(107, 70, 193, 0.4);
            text-align: center;
            position: relative;
            overflow: hidden;
        '>
            <div style='
                position: absolute;
                top: -80px;
                left: -80px;
                width: 250px;
                height: 250px;
                background: rgba(255, 255, 255, 0.08);
                border-radius: 50%;
            '>
            </div>
            <div style='font-size: 4rem; margin-bottom: 1rem; position: relative; z-index: 1;'>👤</div>
            <h2 style='
                margin: 0 0 0.8rem 0;
                font-size: 3rem;
                font-weight: 900;
                letter-spacing: -1.5px;
                position: relative;
                z-index: 1;
                text-shadow: 0 4px 12px rgba(0,0,0,0.2);
            '>
                Profile
            </h2>
            <p style='
                font-size: 1.3rem;
                margin: 0;
                opacity: 0.95;
                font-weight: 500;
                position: relative;
                z-index: 1;
            '>
                Manage your account and view your achievements
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Get extended user profile data
    try:
        profile = get_user_profile_extended(st.session_state.user['id'])
        
        if not profile:
            st.warning("Unable to load profile data. Using session data instead.")
            # Use session data as fallback
            profile = st.session_state.user
    except Exception as e:
        st.error(f"Error loading profile: {str(e)}")
        profile = st.session_state.user

    # Create two columns for profile layout
    col_left, col_right = st.columns([1, 2])
    
    with col_left:
        # Profile Picture Section
        st.markdown("""
                <div style='
                    background: rgba(255, 255, 255, 0.95);
                    padding: 2rem;
                    border-radius: 16px;
                    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                    backdrop-filter: blur(10px);
                    border: 1px solid rgba(255, 255, 255, 0.3);
                    margin: 1rem 0;
                    text-align: center;
                '>
                    <h3 style='
                        color: #2D3748;
                        font-size: 1.3rem;
                        margin-bottom: 1rem;
                        font-weight: 700;
                    '>
                        📸 Profile Picture
                    </h3>
                </div>
            """, unsafe_allow_html=True)
        
        # Display current profile picture or placeholder
        if profile.get('profile_image'):
            try:
                st.image(f"data:image/png;base64,{profile['profile_image']}", 
                        use_column_width=True,
                        caption="Your Profile Picture")
            except:
                st.markdown("""
                    <div style='
                        width: 200px;
                        height: 200px;
                        background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%);
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        margin: 0 auto 1rem;
                        font-size: 4rem;
                    '>
                        👤
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("""
                <div style='
                    width: 200px;
                    height: 200px;
                    background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%);
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin: 0 auto 1rem;
                    font-size: 4rem;
                '>
                    👤
                </div>
            """, unsafe_allow_html=True)
        
        # Upload new profile picture
        uploaded_file = st.file_uploader(
            "Upload Profile Picture",
            type=['png', 'jpg', 'jpeg'],
            help="Upload a profile picture (PNG, JPG, JPEG)",
            key="profile_pic_upload"
        )
        
        if uploaded_file is not None:
            try:
                # Read and resize image
                image = Image.open(uploaded_file)
                # Resize to max 300x300 to save space
                image.thumbnail((300, 300), Image.Resampling.LANCZOS)
                
                # Convert to base64
                buffered = BytesIO()
                image.save(buffered, format="PNG")
                img_str = base64.b64encode(buffered.getvalue()).decode()
                
                # Preview
                st.image(image, caption="Preview", use_column_width=True)
                
                if st.button("💾 Save Profile Picture", use_container_width=True):
                    update_user_profile_picture(st.session_state.user['id'], img_str)
                    st.success("✅ Profile picture updated!")
                    st.rerun()
            except Exception as e:
                st.error(f"Error processing image: {str(e)}")
    
    with col_right:
        # Profile Information Section
        st.markdown(f"""
                <div style='
                    background: rgba(255, 255, 255, 0.95);
                    padding: 2rem;
                    border-radius: 16px;
                    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                    backdrop-filter: blur(10px);
                    border: 1px solid rgba(255, 255, 255, 0.3);
                    margin: 1rem 0;
                '>
                    <h3 style='
                        color: #2D3748;
                        font-size: 1.5rem;
                        margin-bottom: 1.5rem;
                        font-weight: 700;
                    '>
                        📊 Profile Information
                    </h3>
                    <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;'>
                        <div>
                            <strong>👤 Full Name:</strong> {profile['full_name']}
                        </div>
                        <div>
                            <strong>📧 Email:</strong> {profile['email']}
                        </div>
                        <div>
                            <strong>📅 Joined:</strong> {profile['created_at']}
                        </div>
                        <div>
                            <strong>⭐ Rating:</strong> {profile['rating']:.1f} ({profile['rating_count']} reviews)
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        
        # Bio Section with editing
        st.markdown("""
                <div style='
                    background: rgba(255, 255, 255, 0.95);
                    padding: 2rem;
                    border-radius: 16px;
                    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                    backdrop-filter: blur(10px);
                    border: 1px solid rgba(255, 255, 255, 0.3);
                    margin: 1rem 0;
                '>
                    <h3 style='
                        color: #2D3748;
                        font-size: 1.3rem;
                        margin-bottom: 1rem;
                        font-weight: 700;
                    '>
                        📝 Bio
                    </h3>
                </div>
            """, unsafe_allow_html=True)
        
        # Initialize session state for bio editing
        if 'editing_bio' not in st.session_state:
            st.session_state.editing_bio = False
        
        if not st.session_state.editing_bio:
            # Display current bio
            current_bio = profile.get('bio') or "No bio added yet. Click Edit to add one!"
            st.markdown(f"""
                <div style='
                    background: #F7FAFC;
                    padding: 1rem;
                    border-radius: 12px;
                    border: 1px solid #E2E8F0;
                    color: #2D3748;
                    margin-bottom: 1rem;
                '>
                    {current_bio}
                </div>
            """, unsafe_allow_html=True)
            
            if st.button("✏️ Edit Bio", use_container_width=True):
                st.session_state.editing_bio = True
                st.rerun()
        else:
            # Bio editing form
            new_bio = st.text_area(
                "Edit your bio",
                value=profile.get('bio') or "",
                height=150,
                placeholder="Tell others about yourself, your interests, and what you're looking to learn or teach...",
                help="Write a brief description about yourself"
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 Save Bio", use_container_width=True):
                    update_user_bio(st.session_state.user['id'], new_bio)
                    st.session_state.editing_bio = False
                    st.success("✅ Bio updated!")
                    st.rerun()
            with col2:
                if st.button("❌ Cancel", use_container_width=True):
                    st.session_state.editing_bio = False
                    st.rerun()

    # Social Media Links Section
    st.markdown("""
            <div style='
                background: rgba(255, 255, 255, 0.95);
                padding: 2rem;
                border-radius: 16px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.3);
                margin: 1rem 0;
            '>
                <h3 style='
                    color: #2D3748;
                    font-size: 1.5rem;
                    margin-bottom: 1.5rem;
                    font-weight: 700;
                '>
                    🔗 Social Media Links
                </h3>
            </div>
        """, unsafe_allow_html=True)
    
    # Get current social links
    social_links = get_user_social_links(st.session_state.user['id'])
    
    # Initialize session state for social links editing
    if 'editing_social' not in st.session_state:
        st.session_state.editing_social = False
    
    if not st.session_state.editing_social:
        # Display current links
        col1, col2 = st.columns(2)
        
        with col1:
            linkedin = social_links.get('linkedin_url') if social_links else None
            if linkedin:
                st.markdown(f"💼 **LinkedIn:** [{linkedin}]({linkedin})")
            else:
                st.markdown("💼 **LinkedIn:** *Not added*")
            
            github = social_links.get('github_url') if social_links else None
            if github:
                st.markdown(f"💻 **GitHub:** [{github}]({github})")
            else:
                st.markdown("💻 **GitHub:** *Not added*")
        
        with col2:
            twitter = social_links.get('twitter_url') if social_links else None
            if twitter:
                st.markdown(f"🐦 **Twitter:** [{twitter}]({twitter})")
            else:
                st.markdown("🐦 **Twitter:** *Not added*")
            
            portfolio = social_links.get('portfolio_url') if social_links else None
            if portfolio:
                st.markdown(f"🌐 **Portfolio:** [{portfolio}]({portfolio})")
            else:
                st.markdown("🌐 **Portfolio:** *Not added*")
        
        if st.button("✏️ Edit Social Links", use_container_width=True):
            st.session_state.editing_social = True
            st.rerun()
    else:
        # Social links editing form
        col1, col2 = st.columns(2)
        
        with col1:
            linkedin_input = st.text_input(
                "💼 LinkedIn URL",
                value=social_links.get('linkedin_url') if social_links else "",
                placeholder="https://linkedin.com/in/yourprofile"
            )
            
            github_input = st.text_input(
                "💻 GitHub URL",
                value=social_links.get('github_url') if social_links else "",
                placeholder="https://github.com/yourusername"
            )
        
        with col2:
            twitter_input = st.text_input(
                "🐦 Twitter URL",
                value=social_links.get('twitter_url') if social_links else "",
                placeholder="https://twitter.com/yourusername"
            )
            
            portfolio_input = st.text_input(
                "🌐 Portfolio URL",
                value=social_links.get('portfolio_url') if social_links else "",
                placeholder="https://yourportfolio.com"
            )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("💾 Save Social Links", use_container_width=True):
                update_social_links(
                    st.session_state.user['id'],
                    linkedin_input or None,
                    github_input or None,
                    twitter_input or None,
                    portfolio_input or None
                )
                st.session_state.editing_social = False
                st.success("✅ Social links updated!")
                st.rerun()
        with col2:
            if st.button("❌ Cancel", use_container_width=True):
                st.session_state.editing_social = False
                st.rerun()

    # Skills summary
    skills = get_user_skills(st.session_state.user['id'])
    st.markdown(f"""
            <div style='
                background: rgba(255, 255, 255, 0.95);
                padding: 2rem;
                border-radius: 16px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.3);
                margin: 1rem 0;
            '>
                <h3 style='
                    color: #2D3748;
                    font-size: 1.5rem;
                    margin-bottom: 1.5rem;
                    font-weight: 700;
                '>
                    🎯 Skills Summary
                </h3>
                <div style='display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem;'>
                    <div style='text-align: center; padding: 1rem; background: #F7FAFC; border-radius: 12px;'>
                        <div style='font-size: 2rem; font-weight: bold; color: #6B46C1;'>{len(skills)}</div>
                        <div style='color: #4A5568;'>Total Skills</div>
                    </div>
        """, unsafe_allow_html=True)

    # Count skills by category
    category_count = {}
    for skill in skills:
        category = skill['category']
        category_count[category] = category_count.get(category, 0) + 1

    for category, count in category_count.items():
        st.markdown(f"""
                <div style='text-align: center; padding: 1rem; background: #F7FAFC; border-radius: 12px;'>
                    <div style='font-size: 1.5rem; font-weight: bold; color: #9F7AEA;'>{count}</div>
                    <div style='color: #4A5568;'>{category}</div>
                </div>
        """, unsafe_allow_html=True)

    st.markdown("</div></div>", unsafe_allow_html=True)

    # Exchanges summary
    exchanges = get_user_exchanges(st.session_state.user['id'])
    completed_exchanges = [e for e in exchanges if e['status'] == 'completed']
    pending_exchanges = [e for e in exchanges if e['status'] == 'pending']

    st.markdown(f"""
            <div style='
                background: rgba(255, 255, 255, 0.95);
                padding: 2rem;
                border-radius: 16px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.3);
                margin: 1rem 0;
            '>
                <h3 style='
                    color: #2D3748;
                    font-size: 1.5rem;
                    margin-bottom: 1.5rem;
                    font-weight: 700;
                '>
                    🔄 Exchanges Summary
                </h3>
                <div style='display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem;'>
                    <div style='text-align: center; padding: 1rem; background: #C6F6D5; border-radius: 12px;'>
                        <div style='font-size: 2rem; font-weight: bold; color: #276749;'>{len(completed_exchanges)}</div>
                        <div style='color: #276749;'>Completed</div>
                    </div>
                    <div style='text-align: center; padding: 1rem; background: #E9D8FD; border-radius: 12px;'>
                        <div style='font-size: 2rem; font-weight: bold; color: #553C9A;'>{len(pending_exchanges)}</div>
                        <div style='color: #553C9A;'>Pending</div>
                    </div>
                    <div style='text-align: center; padding: 1rem; background: #FEEBC8; border-radius: 12px;'>
                        <div style='font-size: 2rem; font-weight: bold; color: #C05621;'>{len(exchanges)}</div>
                        <div style='color: #C05621;'>Total</div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

    # Delete Account Section
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if st.button("🗑️ Delete Account",
                   key="delete_account_btn",
                   use_container_width=True,
                   help="Permanently delete your account and all data"):
            success, message = auth_manager.delete_user(st.session_state.user['id'])
            if success:
                st.success("Account deleted successfully. You will be redirected to the login page.")
                st.session_state.user = None
                st.session_state.page = 'login'
                st.rerun()
            else:
                st.error(message)

# Main app logic
if __name__ == "__main__":
    if st.session_state.page == 'login':
        login_page()
    elif st.session_state.page == 'dashboard':
        dashboard_page()

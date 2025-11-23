import streamlit as st

def animated_hero_section():
    """
    Renders the animated hero section for the login page.
    """
    st.markdown("""
        <style>
            .hero-animated {
                background: linear-gradient(-45deg, #667EEA, #764BA2, #F093FB, #F5576C);
            }
        </style>
        <div class='hero-animated'>
            <div class='floating-shape' style='top: -100px; left: -100px; width: 300px; height: 300px;'></div>
            <div class='floating-shape' style='bottom: -80px; right: -80px; width: 250px; height: 250px; animation-delay: 2s;'></div>
            
            <div style='font-size: 5rem; margin-bottom: 1rem; position: relative; z-index: 1;'>🎯</div>
            <h1 style='
                font-size: 3.5rem;
                font-weight: 900;
                margin: 0 0 1rem 0;
                letter-spacing: -2px;
                position: relative;
                z-index: 1;
                text-shadow: 0 4px 12px rgba(0,0,0,0.2);
            '>
                Skill Bartering Platform
            </h1>
            <p style='
                font-size: 1.5rem;
                margin: 0;
                opacity: 0.95;
                font-weight: 500;
                position: relative;
                z-index: 1;
            '>
                Learn. Teach. Grow Together.
            </p>
        </div>
    """, unsafe_allow_html=True)

def glassmorphism_container_start():
    """
    Starts the glassmorphism container for the login/register form.
    """
    st.markdown("""
        <div class='login-form-container' style='
            background: rgba(255, 255, 255, 0.2);
            padding: 2rem;
            border-radius: 16px;
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.18);
        '>
    """, unsafe_allow_html=True)

def glassmorphism_container_end():
    """
    Closes the glassmorphism container.
    """
    st.markdown("</div>", unsafe_allow_html=True)

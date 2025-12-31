from database import get_user_by_email
import streamlit as st
import pandas as pd
import sqlite3
import bcrypt
import os
import json
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
import io
import base64
from ai_processor import process_excel_ai, detect_data_type
from database import init_db, create_user, get_user, update_usage, is_premium_user, reset_daily_usage
from utils import create_pdf_report, save_uploaded_file

# Page config
st.set_page_config(
    page_title="Excel AI SaaS 🚀",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
if os.path.exists("static/style.css"):
    with open('static/style.css', 'r') as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
else:
    st.warning("⚠️ Custom UI theme not found. Using default Streamlit theme.")

# Initialize session
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'daily_reset' not in st.session_state:
    st.session_state.daily_reset = False

# Database init
init_db()

# Custom Functions
@st.cache_data
def load_logo():
    return Image.open('static/logo.png') if os.path.exists('static/logo.png') else None

def check_usage_limit(user_id):
    usage = get_user_usage(user_id)
    return usage < 5 or is_premium_user(user_id)

def get_user_usage(user_id):
    user = get_user(user_id)
    return user['daily_usage'] if user else 0

# Header
st.markdown("""
<div class='header'>
    <h1>📊 Excel AI Automation Tool</h1>
    <p>Professional SaaS Level - Auto Reports, Attendance, Business Analytics</p>
</div>
""", unsafe_allow_html=True)

# Main App Logic
if not st.session_state.logged_in:
    # ============= LOGIN / REGISTER PAGE =============
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
    
    with tab1:
        st.markdown("<h3>Quick Login</h3>", unsafe_allow_html=True)
        email = st.text_input("Email", placeholder="your@email.com")
        password = st.text_input("Password", type="password")
        
        if st.button("🚀 Login", type="primary"):
            user = get_user_by_email(email)
            if user and bcrypt.checkpw(password.encode(), user['password']):
                st.session_state.logged_in = True
                st.session_state.user_id = user['id']
                st.session_state.plan = user['plan']
                st.success("✅ Login Successful!")
                st.rerun()
            else:
                st.error("❌ Invalid credentials!")
    
    with tab2:
        st.markdown("<h3>Create Free Account</h3>", unsafe_allow_html=True)
        new_email = st.text_input("Email", key="reg_email")
        new_password = st.text_input("Password", type="password", key="reg_pass")
        new_name = st.text_input("Name", key="reg_name")
        
        if st.button("📱 Create Account", type="primary"):
            if create_user(new_name, new_email, new_password):
                st.success("✅ Account created! Login now.")
            else:
                st.error("❌ Email already exists!")
    
else:
    # ============= DASHBOARD =============
    col1, col2, col3 = st.columns([1, 3, 1])
    
    with col1:
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.rerun()
    
    with col2:
        st.markdown(f"""
        <div class='user-info'>
            <h3>👋 Welcome {get_user(st.session_state.user_id)['name']}</h3>
            <p>Plan: <span class='badge {st.session_state.plan}'>{st.session_state.plan.upper()}</span></p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        usage = get_user_usage(st.session_state.user_id)
        limit = "Unlimited" if is_premium_user(st.session_state.user_id) else f"{5-usage}/5"
        st.metric("📈 Today Usage", f"{usage}/5", delta=f"Remaining: {limit}")
    
    # Reset daily usage
    from database import get_user

user = get_user(st.session_state.user_id)
if user:
    last_reset = datetime.fromisoformat(user.get('reset_time', str(datetime.now())))
    
    if last_reset.date() != datetime.now().date():
        reset_daily_usage(st.session_state.user_id)
        st.session_state.daily_reset = True
    
    # ============= MAIN FEATURES =============
    st.markdown("---")
    st.markdown("<h2>🎯 Choose Your Tool</h2>", unsafe_allow_html=True)
    
    col_a, col_b, col_c = st.columns(3)
    
    with col_a:
        if st.button("✨ **Auto Excel AI**", use_container_width=True, key="auto_excel"):
            st.session_state.current_tool = "auto_excel"
            st.rerun()
    
    with col_b:
        if st.button("👥 **Attendance AI**", use_container_width=True, key="attendance"):
            st.session_state.current_tool = "attendance"
            st.rerun()
    
    with col_c:
        if st.button("💼 **Business AI**", use_container_width=True, key="business"):
            st.session_state.current_tool = "business"
            st.rerun()
    
    # Tool Pages
    if 'current_tool' in st.session_state:
        st.markdown("---")
        
        if st.session_state.current_tool == "auto_excel":
            # AUTO EXCEL AI TOOL
            st.markdown("<h3>✨ Auto Excel Report Generator</h3>", unsafe_allow_html=True)
            
            # Check usage
            if not check_usage_limit(st.session_state.user_id):
                st.error("⚠️ Free limit reached! Upgrade to Premium.")
                st.stop()
            
            col1, col2 = st.columns(2)
            
            with col1:
                uploaded_file = st.file_uploader("📁 Upload Excel/CSV", type=['xlsx','xls','csv'])
                
                if uploaded_file:
                    # Save file
                    file_path = save_uploaded_file(uploaded_file)
                    st.success("✅ File uploaded!")
                    
                    # Detect type
                    data_type, confidence = detect_data_type(file_path)
                    st.info(f"🤖 AI Detected: **{data_type}** (Confidence: {confidence:.1%})")
            
            with col2:
                st.markdown("### ⚙️ AI Settings")
                auto_charts = st.checkbox("📈 Auto Charts", value=True)
                auto_summary = st.checkbox("💡 AI Insights", value=True)
                pdf_export = st.checkbox("📄 PDF Report", value=True)
            
            if uploaded_file and st.button("🚀 GENERATE AI REPORT", type="primary"):
                with st.spinner("🤖 AI Processing your data..."):
                    # Process
                    result = process_excel_ai(file_path, auto_charts, auto_summary)
                    
                    # Update usage
                    update_usage(st.session_state.user_id)
                    
                    # Display results
                    st.success("✅ AI Report Generated!")
                    
                    # Data Preview
                    st.subheader("📋 Cleaned Data Preview")
                    st.dataframe(result['df'].head(10))
                    
                    # Charts
                    if result['charts']:
                        st.subheader("📊 AI Generated Charts")
                        for chart in result['charts']:
                            st.plotly_chart(chart, use_container_width=True)
                    
                    # Insights
                    if result['insights']:
                        st.subheader("💡 AI Insights")
                        for insight in result['insights']:
                            st.info(insight)
                    
                    # Downloads
                    st.subheader("💾 Download Reports")
                    
                    # Excel
                    excel_buffer = io.BytesIO()
                    result['df'].to_excel(excel_buffer, index=False)
                    excel_buffer.seek(0)
                    st.download_button(
                        "📊 Download Excel",
                        excel_buffer,
                        "ai_excel_report.xlsx",
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                    
                    # PDF
                    if pdf_export:
                        pdf_buffer = create_pdf_report(result)
                        st.download_button(
                            "📄 Download PDF",
                            pdf_buffer,
                            "ai_report.pdf",
                            "application/pdf"
                        )
        
        elif st.session_state.current_tool == "attendance":
            st.markdown("<h3>👥 Attendance & Result AI</h3>", unsafe_allow_html=True)
            st.info("🔥 Coming Soon - Full Implementation Next!")
        
        elif st.session_state.current_tool == "business":
            st.markdown("<h3>💼 Business Finance AI</h3>", unsafe_allow_html=True)
            st.info("🔥 Coming Soon - Full Implementation Next!")

# Footer
st.markdown("---")
st.markdown("""
<div class='footer'>
    <p>Made with ❤️ for Excel Lovers | Professional SaaS Level</p>
</div>
""", unsafe_allow_html=True)

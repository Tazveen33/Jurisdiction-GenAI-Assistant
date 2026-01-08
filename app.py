import streamlit as st
import db_handler
import ai_logic
from dotenv import load_dotenv

load_dotenv()

# Initialize DB
db_handler.init_db()

st.set_page_config(page_title="Shia Islamic Assistant", page_icon="🕌")

st.title("Shia Islamic Assistant 🕌")

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# --- SIDEBAR ---
menu = st.sidebar.selectbox("Menu", ["Login", "Signup"])

if not st.session_state['logged_in']:
    if menu == "Signup":
        st.subheader("Create a New Account")
        new_user = st.text_input("Username")
        new_pass = st.text_input("Password", type='password')
        name = st.text_input("Full Name")
        age = st.number_input("Age", min_value=10)
        gender = st.selectbox("Gender", ["Male", "Female"])
        marja = st.selectbox("Who is your Marja (Taqleed)?", 
                             ["Ayatollah Sistani", "Ayatollah Khamenei", "Ayatollah Najafi"])
        
        if st.button("Signup"):
            if db_handler.add_user(new_user, new_pass, name, age, gender, marja):
                st.success("Account Created! Please Login.")
            else:
                st.error("Username already taken.")

    elif menu == "Login":
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type='password')
        if st.button("Login"):
            user = db_handler.get_user(username)
            if user and user[1] == password:
                st.session_state['logged_in'] = True
                st.session_state['user_info'] = {
                    'name': user[2], 'age': user[3], 'gender': user[4], 'marja': user[5]
                }
                st.rerun()
            else:
                st.error("Invalid credentials")

# --- CHAT ---
else:
    user = st.session_state['user_info']
    st.success(f"Welcome, {user['name']} | Taqleed: {user['marja']}")
    
    if st.button("Logout"):
        st.session_state['logged_in'] = False
        st.rerun()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display History
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Input Area
    if prompt := st.chat_input("Ask a question regarding your rulings..."):
        # 1. Show User Message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 2. Show AI Response
        with st.chat_message("assistant"):
            with st.spinner(f"Consulting {user['marja']}'s rulings..."):
                response_text = ai_logic.get_rag_response(prompt, user)
                st.markdown(response_text)
        
        # 3. Save Assistant Message
        st.session_state.messages.append({"role": "assistant", "content": response_text})
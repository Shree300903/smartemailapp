import streamlit as st
import os
import pyperclip
from datetime import datetime, timedelta
from dotenv import load_dotenv
from openai import OpenAI

# Set page config
st.set_page_config(
    page_title="✉️ Smart Email Writer",
    page_icon="✉️",
    layout="centered"
)

# Load environment variables and initialize OpenAI client
load_dotenv()
client = OpenAI()

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        max-width: 800px;
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 20px;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
    }
    .stTextArea>div>div>textarea {
        min-height: 150px;
    }
    .success-msg {
        color: #4CAF50;
        text-align: center;
        margin-top: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# App title and description
st.title("✉️ Smart Email Writer")
st.markdown("Generate professional emails in seconds with AI. Just fill in the details below!")

# Create columns for layout
col1, col2 = st.columns(2)

with col1:
    # Sender and Recipient
    sender_name = st.text_input("Your Name", placeholder="John Doe")
    recipient_name = st.text_input("Recipient's Name", placeholder="Manager/HR/Team")
    
with col2:
    # Email type and tone
    email_type = st.selectbox(
        "Email Type",
        ["General", "Leave Request", "Meeting Request", "Follow-up", "Thank You", "Other"]
    )
    tone = st.selectbox(
        "Tone",
        ["Formal", "Professional", "Friendly", "Polite", "Casual", "Urgent"]
    )

# Additional details based on email type
details = st.text_area(
    "Details/Keywords",
    placeholder="Briefly describe the purpose of the email or key points to include..."
)

 # Date picker for time-sensitive emails
 if email_type in ["Leave Request", "Meeting Request"]:
     date_col1, date_col2 = st.columns(2)
     with date_col1:
         start_date = st.date_input("Start Date", min_value=datetime.today().date())
     with date_col2:
         if email_type == "Leave Request":
             end_date = st.date_input("End Date", min_value=start_date)
         else:
             meeting_time = st.time_input("Meeting Time")

# Generate button
if st.button("✨ Generate Email"):
    if not details or not sender_name or not recipient_name:
        st.warning("Please fill in all required fields")
    else:
        with st.spinner("Crafting your perfect email..."):
            try:
                # Build the prompt based on inputs
                prompt = f"""
                Write a professional email with the following details:
                - Sender: {sender_name}
                - Recipient: {recipient_name}
                - Type: {email_type}
                - Tone: {tone}
                - Key Points: {details}
                """
                
                # Add date information if applicable
                if email_type == "Leave Request":
                    prompt += f"- Leave Period: {start_date.strftime('%B %d, %Y')} to {end_date.strftime('%B %d, %Y')}\n"
                elif email_type == "Meeting Request":
                    prompt += f"- Proposed Meeting Time: {start_date.strftime('%B %d, %Y')} at {meeting_time.strftime('%I:%M %p')}\n"
                
                prompt += "\nPlease provide a clear subject line and well-structured email body."

                # Call OpenAI API (SDK v1.x)
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a professional email assistant that helps write clear, concise, and effective emails."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=500
                )
                
                generated_text = response.choices[0].message.content
                
                # Split subject and body
                if "Subject:" in generated_text:
                    lines = generated_text.splitlines()
                    # Find the first line starting with Subject:
                    subject_line = next((ln for ln in lines if ln.strip().lower().startswith("subject:")), "")
                    subject = subject_line.split(":", 1)[1].strip() if ":" in subject_line else ""
                    # Body is everything after the subject line
                    try:
                        idx = lines.index(subject_line)
                        body = "\n".join(lines[idx + 1:]).strip()
                    except ValueError:
                        body = "\n".join(lines).strip()
                else:
                    subject = ""
                    body = generated_text
                
                # Display the generated email
                st.markdown("---")
                st.subheader("📧 Your Generated Email")
                
                # Subject
                st.markdown("**Subject:**")
                st.code(subject, language="text")
                
                # Email body
                st.markdown("**Email Body:**")
                st.text_area("", value=body, height=300, key="email_body")
                
                # Copy to clipboard button
                if st.button("📋 Copy to Clipboard"):
                    full_email = f"Subject: {subject}\n\n{body}"
                    pyperclip.copy(full_email)
                    st.markdown("<p class='success-msg'>Email copied to clipboard!</p>", unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.info("Please check your API key and internet connection.")

# Add footer
st.markdown("---")
st.markdown("*AI-powered email assistant | Created with ❤️ using Streamlit & OpenAI*")

import streamlit as st
from datetime import date
from dotenv import load_dotenv
from openai import OpenAI
import pyperclip

st.title("📧 Smart Emailer")
st.write("Fill the details below and generate a polished email instantly!")

# Initialize OpenAI client (reads OPENAI_API_KEY from .env or environment)
load_dotenv()
client = OpenAI()

# Collect inputs
name = st.text_input("✍️ Your Name")
recipient = st.text_input("👤 Recipient's Name")

email_type = st.selectbox(
    "📌 Email Type",
    ["Leave Letter", "Resignation", "Complaint", "Request", "General"]
)
 
# Template hints to help users quickly describe the case
template_hints = {
    "Leave Letter": "Reason for leave, dates, whether it's paid/unpaid, handover details, availability during leave.",
    "Resignation": "Reason (optional), last working day/notice period, appreciation, transition support, contact info.",
    "Complaint": "Issue details, when/where it happened, impact, any evidence, desired resolution.",
    "Request": "What you are requesting, reason/benefit, any dates/deadlines, supporting details.",
    "General": "Purpose of the email, key points to cover, any context/background and urgency if any."
}

col_hint1, col_hint2 = st.columns([3, 1])
with col_hint1:
    st.caption(f"Hint: {template_hints.get(email_type, '')}")
with col_hint2:
    if st.button("Use Hint"):
        st.session_state["reason"] = template_hints.get(email_type, "")

reason = st.text_area("📝 Reason / Keywords", value=st.session_state.get("reason", ""), key="reason")

# Date inputs only if Leave Letter is selected
start_date, end_date = None, None
if email_type == "Leave Letter":
    start_date = st.date_input("📅 Start Date", min_value=date.today())
    end_date = st.date_input("📅 End Date", min_value=date.today())


tone = st.selectbox(
    "🎭 Tone",
    ["Formal", "Polite", "Friendly"]
)

# Optional signature
signature = st.text_area("✒️ Signature (optional)", placeholder="Best regards,\nYour Name\nYour Role / Contact")

# Submit button
if st.button("Generate Email"):
    # Basic validation
    if not name or not recipient or not reason:
        st.warning("Please fill in Your Name, Recipient's Name, and Reason/Keywords.")
    elif email_type == "Leave Letter" and (not start_date or not end_date):
        st.warning("Please select both Start Date and End Date for a Leave Letter.")
    elif email_type == "Leave Letter" and end_date < start_date:
        st.warning("End Date cannot be earlier than Start Date.")
    else:
        with st.spinner("Generating your email..."):
            try:
                # Build prompt
                prompt = [
                    "Write a professional email using the following details:",
                    f"- Sender: {name}",
                    f"- Recipient: {recipient}",
                    f"- Type: {email_type}",
                    f"- Tone: {tone}",
                    f"- Key Points: {reason}",
                ]

                if email_type == "Leave Letter" and start_date and end_date:
                    prompt.append(f"- Leave Period: {start_date.strftime('%B %d, %Y')} to {end_date.strftime('%B %d, %Y')}")

                prompt.append("\nPlease include a clear Subject line followed by the email body.")

                # Add signature guidance if provided
                if signature.strip():
                    prompt.append("Include the following signature at the end of the email, formatted appropriately:")
                    prompt.append(signature.strip())

                # Call OpenAI
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": (
                            "You are a professional email assistant that writes clear, concise, and effective emails. "
                            "Match the requested tone strictly. Keep the subject short and the body well-structured with short paragraphs."
                        )},
                        {"role": "user", "content": "\n".join(prompt)}
                    ],
                    temperature=0.7,
                    max_tokens=500,
                )

                generated_text = response.choices[0].message.content

                # Extract subject and body
                subject = ""
                body = generated_text
                if "Subject:" in generated_text:
                    lines = generated_text.splitlines()
                    subject_line = next((ln for ln in lines if ln.strip().lower().startswith("subject:")), "")
                    if subject_line:
                        subject = subject_line.split(":", 1)[1].strip()
                        try:
                            idx = lines.index(subject_line)
                            body = "\n".join(lines[idx + 1:]).strip()
                        except ValueError:
                            body = "\n".join(lines).strip()

                # Display result (editable)
                st.markdown("---")
                st.subheader("📧 Your Generated Email")

                edited_subject = st.text_input("Subject", value=subject or "(No subject)")
                edited_body = st.text_area("Email Body", value=body, height=300, key="gen_email_body")

                col_a, col_b, col_c = st.columns([1, 1, 2])
                with col_a:
                    if st.button("📋 Copy to Clipboard"):
                        full_email = (f"Subject: {edited_subject}\n\n{edited_body}").strip()
                        pyperclip.copy(full_email)
                        st.success("Email copied to clipboard!")
                with col_b:
                    txt_content = (f"Subject: {edited_subject}\nTo: {recipient}\nFrom: {name}\n\n{edited_body}")
                    st.download_button(
                        label="⬇️ Download .txt",
                        data=txt_content,
                        file_name="email.txt",
                        mime="text/plain",
                        key="dl_txt"
                    )
                with col_c:
                    eml_content = (
                        f"Subject: {edited_subject}\n"
                        f"To: {recipient}\n"
                        f"From: {name}\n"
                        f"MIME-Version: 1.0\n"
                        f"Content-Type: text/plain; charset=UTF-8\n\n"
                        f"{edited_body}"
                    )
                    st.download_button(
                        label="⬇️ Download .eml",
                        data=eml_content,
                        file_name="email.eml",
                        mime="message/rfc822",
                        key="dl_eml"
                    )

            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.info("Please verify your OPENAI_API_KEY and internet connection.")

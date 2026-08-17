import streamlit as st
import json
import os
import smtplib
from email.mime.text import MIMEText
from datetime import date

st.set_page_config(page_title="Attendance Register", layout="centered")

# 1. App Password Set
MY_PASSWORD = "hanif205"

st.sidebar.title("🔒 Teacher Login")
user_input_pass = st.sidebar.text_input("Enter Password:", type="password")

# Open main app if password matches
if user_input_pass == MY_PASSWORD:
    st.title("📚 Student Attendance System")
    st.caption("Manage attendance by Batches and Classes.")

    STUDENT_FILE = "students.json"

    # Load saved batch and student data
    if os.path.exists(STUDENT_FILE):
        with open(STUDENT_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {}

    tab1, tab2, tab3 = st.tabs(["📂 Create Batch", "➕ Add Student", "✅ Take Attendance"])

    # Tab 1: Create New Batch / Class
    with tab1:
        st.subheader("Create New Batch / Class")
        new_batch_name = st.text_input("Batch Name (e.g., Class 11, Class 12, B.Com, English Batch):")
        
        if st.button("Create Batch"):
            if new_batch_name:
                if new_batch_name not in data:
                    data[new_batch_name] = {}
                    with open(STUDENT_FILE, "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False, indent=4)
                    st.success(f"Batch '{new_batch_name}' created successfully!")
                else:
                    st.warning("Batch already exists!")
            else:
                st.error("Please enter a valid batch name.")

    # Tab 2: Add Student to Selected Batch
    with tab2:
        st.subheader("Add Student to a Batch")
        batch_list = list(data.keys())
        
        if not batch_list:
            st.warning("No batches found! Please create a batch first in 'Create Batch' tab.")
        else:
            selected_batch = st.selectbox("Select Batch:", batch_list, key="add_student_batch")
            student_name = st.text_input("Student Name:")
            parent_email = st.text_input("Parent Email ID (Gmail):")
            
            if st.button("Add Student"):
                if student_name and parent_email:
                    data[selected_batch][student_name] = parent_email
                    with open(STUDENT_FILE, "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False, indent=4)
                    st.success(f"'{student_name}' added to '{selected_batch}' successfully!")
                else:
                    st.error("Please fill in both name and email correctly.")

    # Tab 3: Take Attendance for Selected Batch
    with tab3:
        st.subheader(f"Today's Date: {date.today()}")
        batch_list = list(data.keys())
        
        if not batch_list:
            st.warning("No batches found! Please create a batch first.")
        else:
            selected_batch_att = st.selectbox("Select Batch for Attendance:", batch_list, key="att_batch")
            students_in_batch = data.get(selected_batch_att, {})
            
            if not students_in_batch:
                st.warning(f"No students in '{selected_batch_att}'. Please add students first.")
            else:
                attendance_status = {}
                st.write("---")
                
                # Present / No Present options for selected batch
                for name in students_in_batch.keys():
                    col1, col2 = st.columns([2, 2])
                    with col1:
                        st.write(f"👤 **{name}**")
                    with col2:
                        status = st.radio(
                            f"Status for {name}:",
                            ["Present", "No Present"],
                            key=f"{selected_batch_att}_{name}",
                            horizontal=True
                        )
                        attendance_status[name] = status

                st.write("---")

                # Function to send email notification
                def send_email_notification(to_email, s_name, s_status, b_name):
                    my_email = "YOUR_GMAIL@gmail.com"
                    app_password = "YOUR_APP_PASSWORD"

                    msg = MIMEText(f"Dear Parent,\n\nToday ({date.today()}), your child {s_name} was '{s_status}' in {b_name} class.\n\nThank you.")
                    msg["Subject"] = f"Attendance Update ({b_name}) - {s_name}"
                    msg["From"] = my_email
                    msg["To"] = to_email

                    try:
                        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
                        server.login(my_email, app_password)
                        server.sendmail(my_email, to_email, msg.as_string())
                        server.close()
                        return True
                    except Exception as e:
                        return False

                # Submit Button
                if st.button("Save Attendance & Send Notifications"):
                    success_count = 0
                    st.info("Sending email notifications...")
                    
                    for s_name, s_status in attendance_status.items():
                        p_email = students_in_batch[s_name]
                        # send_email_notification(p_email, s_name, s_status, selected_batch_att)
                        success_count += 1
                    
                    st.success(f"Attendance completed for '{selected_batch_att}'! ({success_count} students saved)")

else:
    st.error("Please enter the correct password in the sidebar menu to use this app.")
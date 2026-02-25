import streamlit as st
import pandas as pd
import os
from datetime import datetime
import hashlib

st.set_page_config(page_title="Smart Hostel Management", layout="wide")

# =====================================================
# FILES
# =====================================================
STUDENT_FILE = "students.csv"
ROOM_FILE = "rooms.csv"
FEE_FILE = "fees.csv"
ATTENDANCE_FILE = "attendance.csv"
COMPLAINT_FILE = "complaints.csv"
MESS_FILE = "mess_menu.csv"
USER_FILE = "users.csv"

# =====================================================
# INITIALIZE FILES
# =====================================================
def initialize_files():

    if not os.path.exists(STUDENT_FILE):
        pd.DataFrame(columns=["id","name","age","course","room"]).to_csv(STUDENT_FILE,index=False)

    if not os.path.exists(ROOM_FILE):
        pd.DataFrame(columns=["room_no","capacity","occupied"]).to_csv(ROOM_FILE,index=False)

    if not os.path.exists(FEE_FILE):
        pd.DataFrame(columns=["student_id","monthly_fee","due_day","fine_per_day"]).to_csv(FEE_FILE,index=False)

    if not os.path.exists(ATTENDANCE_FILE):
        pd.DataFrame(columns=["student_id","date","status"]).to_csv(ATTENDANCE_FILE,index=False)

    if not os.path.exists(COMPLAINT_FILE):
        pd.DataFrame(columns=["id","student_name","complaint","status"]).to_csv(COMPLAINT_FILE,index=False)

    if not os.path.exists(MESS_FILE):
        pd.DataFrame({
            "day":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
            "breakfast":["Poha","Upma","Idli","Paratha","Poha","Upma","Puri Bhaji"],
            "lunch":["Dal Rice","Rajma Rice","Aloo Rice","Dal Makhani","Chole Rice","Fried Rice","Veg Thali"],
            "dinner":["Roti Sabzi","Paneer","Mixed Veg","Veg Biryani","Sabzi","Chana Masala","Special Dinner"]
        }).to_csv(MESS_FILE,index=False)

  if not os.path.exists(USER_FILE):
    pd.DataFrame([
        ["admin",""],
        ["warden",""]
    ], columns=["username","password"]).to_csv(USER_FILE,index=False)
      def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

initialize_files()

# =====================================================
# LOGIN SYSTEM
# =====================================================

def set_password():
    st.title("🔑 Set Your Password")

    new_password = st.text_input("New Password", type="password")
    confirm_password = st.text_input("Confirm Password", type="password")

    if st.button("Set Password"):
        if new_password != confirm_password:
            st.error("Passwords do not match")
            return

        users = pd.read_csv(USER_FILE)

        users.loc[
            users["username"] == st.session_state["set_password_user"],
            "password"
        ] = hash_password(new_password)

        users.to_csv(USER_FILE, index=False)

        st.success("Password Set Successfully! Please Login Again.")
        st.session_state["set_password_mode"] = False
        st.rerun()


def login():
    st.title("🔐 Smart Hostel Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        users = pd.read_csv(USER_FILE)

        user_row = users[users["username"] == username]

        if user_row.empty:
            st.error("User not found")
            return

        stored_password = user_row.iloc[0]["password"]

        # FIRST TIME LOGIN
        if pd.isna(stored_password) or stored_password == "":
            st.session_state["set_password_user"] = username
            st.session_state["set_password_mode"] = True
            st.rerun()

        # NORMAL LOGIN
        elif stored_password == hash_password(password):
            st.session_state["logged_in"] = True
            st.session_state["username"] = username
            st.success("Login Successful")
            st.rerun()

        else:
            st.error("Invalid Credentials")


# -----------------------
# Session Setup
# -----------------------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if "set_password_mode" not in st.session_state:
    st.session_state["set_password_mode"] = False


# -----------------------
# Flow Control
# -----------------------
if st.session_state["set_password_mode"]:
    set_password()
    st.stop()

if not st.session_state["logged_in"]:
    login()
    st.stop()

# =====================================================
# SIDEBAR
# =====================================================
st.sidebar.title("🏨 Smart Hostel System")
menu = st.sidebar.selectbox("Navigation",[
    "Dashboard",
    "Students",
    "Rooms",
    "Fees",
    "Attendance",
    "Leave Approval",
    "Complaints",
    "Mess Menu",
    "Reports",
    "Logout"
])

# =====================================================
# DASHBOARD
# =====================================================
if menu == "Dashboard":
    st.header("📊 Admin Dashboard")

    students = pd.read_csv(STUDENT_FILE)
    rooms = pd.read_csv(ROOM_FILE)
    complaints = pd.read_csv(COMPLAINT_FILE)

    col1,col2,col3 = st.columns(3)
    col1.metric("Total Students", len(students))
    col2.metric("Total Rooms", len(rooms))
    col3.metric("Total Complaints", len(complaints))

# =====================================================
# STUDENT MANAGEMENT
# =====================================================
elif menu == "Students":

    students = pd.read_csv(STUDENT_FILE)
    st.header("🎓 Student Management")

    tab1,tab2,tab3,tab4 = st.tabs(["View","Add","Update","Delete"])

    with tab1:
        st.dataframe(students)

    with tab2:
        name = st.text_input("Name")
        age = st.number_input("Age",15,30)
        course = st.text_input("Course")
        room = st.text_input("Room")

        if st.button("Add Student"):
            new_id = 1 if students.empty else students["id"].max()+1
            new_row = pd.DataFrame([[new_id,name,age,course,room]],
                                   columns=students.columns)
            students = pd.concat([students,new_row])
            students.to_csv(STUDENT_FILE,index=False)
            st.success("Student Added")

    with tab3:
        sid = st.number_input("Enter Student ID",step=1)
        new_name = st.text_input("New Name")
        new_age = st.number_input("New Age",15,30,key="uage")
        new_course = st.text_input("New Course")
        new_room = st.text_input("New Room")

        if st.button("Update Student"):
            students.loc[students["id"]==sid,["name","age","course","room"]] = [new_name,new_age,new_course,new_room]
            students.to_csv(STUDENT_FILE,index=False)
            st.success("Updated Successfully")

    with tab4:
        sid = st.number_input("Delete Student ID",step=1,key="del")
        if st.button("Delete"):
            students = students[students["id"]!=sid]
            students.to_csv(STUDENT_FILE,index=False)
            st.success("Deleted Successfully")

# =====================================================
# ROOM MANAGEMENT
# =====================================================
elif menu == "Rooms":

    rooms = pd.read_csv(ROOM_FILE)
    students = pd.read_csv(STUDENT_FILE)
    st.header("🏠 Room Management")

    tab1,tab2,tab3 = st.tabs(["View","Add Room","Allocate Room"])

    with tab1:
        st.dataframe(rooms)

    with tab2:
        room_no = st.text_input("Room Number")
        capacity = st.number_input("Capacity",1,10)

        if st.button("Add Room"):
            new_row = pd.DataFrame([[room_no,capacity,0]],columns=rooms.columns)
            rooms = pd.concat([rooms,new_row])
            rooms.to_csv(ROOM_FILE,index=False)
            st.success("Room Added")

    with tab3:
        sid = st.number_input("Student ID",step=1,key="alloc")
        for i,row in rooms.iterrows():
            if row["occupied"] < row["capacity"]:
                rooms.at[i,"occupied"] += 1
                students.loc[students["id"]==sid,"room"] = row["room_no"]
                rooms.to_csv(ROOM_FILE,index=False)
                students.to_csv(STUDENT_FILE,index=False)
                st.success(f"Room {row['room_no']} Allocated")
                break

# =====================================================
# FEES
# =====================================================
elif menu == "Fees":

    fees = pd.read_csv(FEE_FILE)
    st.header("💰 Fee Management")

    sid = st.number_input("Student ID",step=1)
    monthly = st.number_input("Monthly Fee")
    due_day = st.number_input("Due Day",1,28)
    fine = st.number_input("Fine Per Day")

    if st.button("Assign Fee"):
        new_row = pd.DataFrame([[sid,monthly,due_day,fine]],columns=fees.columns)
        fees = pd.concat([fees,new_row])
        fees.to_csv(FEE_FILE,index=False)
        st.success("Fee Assigned")

    if st.button("Calculate Fee"):
        row = fees[fees["student_id"]==sid]
        if not row.empty:
            today = datetime.now()
            due_date = datetime(today.year,today.month,int(row["due_day"]))
            late = max((today-due_date).days,0)
            total = float(row["monthly_fee"]) + late*float(row["fine_per_day"])
            st.write("Total Payable:", total)

# =====================================================
# ATTENDANCE
# =====================================================
elif menu == "Attendance":

    attendance = pd.read_csv(ATTENDANCE_FILE)
    st.header("📅 Attendance")

    sid = st.number_input("Student ID",step=1)
    status = st.selectbox("Status",["Present","Absent","Leave"])

    if st.button("Mark Attendance"):
        new_row = pd.DataFrame([[sid,datetime.now(),status]],columns=attendance.columns)
        attendance = pd.concat([attendance,new_row])
        attendance.to_csv(ATTENDANCE_FILE,index=False)
        st.success("Attendance Marked")

    if st.button("Check Percentage"):
        records = attendance[attendance["student_id"]==sid]
        if not records.empty:
            percent = (len(records[records["status"]=="Present"])/len(records))*100
            st.write("Attendance %:",round(percent,2))
            if percent < 75:
                st.warning("Attendance Below 75%")

# =====================================================
# LEAVE
# =====================================================
elif menu == "Leave Approval":

    st.header("📄 Leave Request")
    days = st.number_input("Leave Days Requested",1,30)
    max_auto = st.number_input("Max Auto Approve Days",1,30)

    if st.button("Submit Leave"):
        if days <= max_auto:
            st.success("Leave Auto Approved")
        else:
            st.warning("Requires Admin Approval")

# =====================================================
# COMPLAINTS
# =====================================================
elif menu == "Complaints":

    complaints = pd.read_csv(COMPLAINT_FILE)
    st.header("📢 Complaints")

    name = st.text_input("Student Name")
    comp = st.text_area("Complaint")

    if st.button("Submit Complaint"):
        cid = 1 if complaints.empty else complaints["id"].max()+1
        new_row = pd.DataFrame([[cid,name,comp,"Pending"]],columns=complaints.columns)
        complaints = pd.concat([complaints,new_row])
        complaints.to_csv(COMPLAINT_FILE,index=False)
        st.success("Complaint Submitted")

    st.dataframe(complaints)

# =====================================================
# MESS MENU
# =====================================================
elif menu == "Mess Menu":

    mess = pd.read_csv(MESS_FILE)
    st.header("🍽 Mess Menu")
    st.dataframe(mess)

# =====================================================
# REPORTS
# =====================================================
elif menu == "Reports":

    st.header("📊 Reports")
    if st.button("Export Students Backup"):
        students = pd.read_csv(STUDENT_FILE)
        students.to_csv("students_backup.csv",index=False)
        st.success("Backup Created")

# =====================================================
# LOGOUT
# =====================================================
elif menu == "Logout":
    st.session_state["logged_in"] = False
    st.success("Logged Out")
    st.rerun()

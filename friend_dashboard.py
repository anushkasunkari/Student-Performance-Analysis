
import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="Student Analytics Studio",
    page_icon="🎓",
    layout="wide"
)

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "friend_student_data.csv")

SUBJECTS = [
    "Python_Marks", "Java_Marks", "DBMS_Marks",
    "Statistics_Marks", "Excel_Marks"
]

st.markdown("""
<style>
.stApp {background:#0B1120;color:#F1F5F9;}
[data-testid="stSidebar"] {background:#151F35;}
[data-testid="stMetric"] {
    background:#192943;padding:18px;border-radius:15px;
    border:1px solid #30435F;
}
[data-testid="stMetricValue"] {color:#60A5FA;}
h1,h2,h3,p,label {color:#F1F5F9 !important;}
div.stButton>button {
    background:#2563EB;color:white;border-radius:9px;
}
</style>
""", unsafe_allow_html=True)

# LOAD DATA
if "students" not in st.session_state:
    st.session_state.students = pd.read_csv(DATA_FILE)

df = st.session_state.students.copy()

def save_data(data):
    data.to_csv(DATA_FILE, index=False)
    st.session_state.students = data.copy()

def calculate_result(marks):
    total = sum(marks)
    percentage = total / 5

    if percentage >= 90:
        grade = "A"
    elif percentage >= 75:
        grade = "B"
    elif percentage >= 60:
        grade = "C"
    elif percentage >= 40:
        grade = "D"
    else:
        grade = "F"

    result = "Pass" if min(marks) >= 35 else "Fail"
    return total, percentage, grade, result

# SIDEBAR
st.sidebar.title("🎓 STUDENT HUB")
st.sidebar.caption("Academic Intelligence Platform")

page = st.sidebar.radio(
    "NAVIGATION",
    ["Dashboard", "Subject Insights", "Student ID Search",
     "Student Management"]
)

st.sidebar.markdown("---")
st.sidebar.metric("Total Students", len(df))

# HEADER
st.title("Student Performance Studio")
st.caption("Academic analytics and student management platform.")
st.markdown("---")

# DASHBOARD
if page == "Dashboard":

    st.subheader("📊 Performance Overview")

    total = len(df)
    average = df["Percentage"].mean() if total else 0
    passed = (df["Result"].astype(str).str.lower() == "pass").sum()
    failed = total - passed

    a,b,c,d = st.columns(4)
    a.metric("Total Students", total)
    b.metric("Average Percentage", f"{average:.1f}%")
    c.metric("Passed", int(passed))
    d.metric("Failed", int(failed))

    left,right = st.columns(2)

    with left:
        results = df["Result"].value_counts().reset_index()
        results.columns = ["Result","Count"]
        fig = px.pie(results,names="Result",values="Count",
                     hole=.55,title="Pass / Fail Distribution")
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig,use_container_width=True)

    with right:
        grades = df["Grade"].value_counts().reset_index()
        grades.columns = ["Grade","Count"]
        fig = px.bar(grades,x="Grade",y="Count",color="Grade",
                     title="Grade Distribution",text_auto=True)
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig,use_container_width=True)

    department = df.groupby("Department",as_index=False)["Percentage"].mean()
    fig = px.bar(department,x="Department",y="Percentage",
                 color="Percentage",text_auto=".1f",
                 title="Department Performance")
    fig.update_layout(template="plotly_dark")
    st.plotly_chart(fig,use_container_width=True)

    st.subheader("All Student Records")
    st.dataframe(df,use_container_width=True,hide_index=True)

# SUBJECT ANALYSIS
elif page == "Subject Insights":

    st.subheader("📚 Subject Performance")

    averages = df[SUBJECTS].mean().reset_index()
    averages.columns = ["Subject","Average Marks"]
    averages["Subject"] = averages["Subject"].str.replace("_Marks","")

    fig = px.bar(averages,x="Subject",y="Average Marks",
                 color="Average Marks",text_auto=".1f",
                 title="Average Marks by Subject")
    fig.update_layout(template="plotly_dark")
    st.plotly_chart(fig,use_container_width=True)

    selected = st.multiselect("Select subjects",SUBJECTS,default=SUBJECTS)

    if selected:
        long_data = df.melt(
            id_vars=["Student_Name"],
            value_vars=selected,
            var_name="Subject",
            value_name="Marks"
        )
        fig = px.box(long_data,x="Subject",y="Marks",
                     color="Subject",title="Marks Distribution")
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig,use_container_width=True)

    st.dataframe(averages,use_container_width=True,hide_index=True)

# STUDENT ID SEARCH
elif page == "Student ID Search":

    st.subheader("🔍 Find Student Using Student ID")
    st.write("Enter a student ID to view the complete academic profile.")

    student_id = st.text_input(
        "Enter Student ID",
        placeholder="Example: STU0001"
    ).strip()

    if student_id:

        matches = df[
            df["Student_ID"].astype(str).str.upper() == student_id.upper()
        ]

        if not matches.empty:

            student = matches.iloc[0]

            st.success("Student record found!")

            st.markdown(f"## 👤 {student['Student_Name']}")

            a,b,c,d = st.columns(4)
            a.metric("Student ID",student["Student_ID"])
            b.metric("Percentage",f"{student['Percentage']}%")
            c.metric("Grade",student["Grade"])
            d.metric("Result",student["Result"])

            st.markdown("### Personal Information")

            st.write("**Gender:**",student["Gender"])
            st.write("**Department:**",student["Department"])
            st.write("**Semester:**",student["Semester"])
            st.write("**Attendance:**",str(student["Attendance_Percentage"])+"%")
            st.write("**Total Marks:**",student["Total_Marks"])

            st.markdown("### Subject-wise Performance")

            marks = pd.DataFrame({
                "Subject":[s.replace("_Marks","") for s in SUBJECTS],
                "Marks":[student[s] for s in SUBJECTS]
            })

            fig = px.bar(
                marks,x="Subject",y="Marks",
                color="Marks",text_auto=True,
                title="Individual Student Marks"
            )
            fig.update_layout(template="plotly_dark")
            st.plotly_chart(fig,use_container_width=True)

            st.markdown("### Complete Record")
            st.dataframe(
                matches,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.error("Student ID not found. Please check the ID.")

# STUDENT MANAGEMENT
elif page == "Student Management":

    st.subheader("👨‍🎓 Student Management Center")

    tab1,tab2,tab3 = st.tabs(["Add Student","Edit Student","Delete Student"])

    with tab1:

        with st.form("add_student"):

            sid = st.text_input("Student ID")
            name = st.text_input("Student Name")
            gender = st.selectbox("Gender",["Female","Male","Other"])
            department = st.text_input("Department")
            semester = st.number_input("Semester",1,12,1)

            p = st.number_input("Python Marks",0,100,0)
            j = st.number_input("Java Marks",0,100,0)
            db = st.number_input("DBMS Marks",0,100,0)
            stats = st.number_input("Statistics Marks",0,100,0)
            excel = st.number_input("Excel Marks",0,100,0)
            attendance = st.number_input("Attendance",0,100,0)

            submit = st.form_submit_button("Add Student")

            if submit:

                if not sid.strip() or not name.strip():
                    st.error("Enter Student ID and Name.")

                elif sid.upper() in df["Student_ID"].astype(str).str.upper().values:
                    st.error("Student ID already exists.")

                else:

                    marks = [p,j,db,stats,excel]
                    total,percentage,grade,result = calculate_result(marks)

                    new_record = {
                        "Student_ID":sid,
                        "Student_Name":name,
                        "Gender":gender,
                        "Department":department,
                        "Semester":semester,
                        "Python_Marks":p,
                        "Java_Marks":j,
                        "DBMS_Marks":db,
                        "Statistics_Marks":stats,
                        "Excel_Marks":excel,
                        "Attendance_Percentage":attendance,
                        "Total_Marks":total,
                        "Percentage":percentage,
                        "Grade":grade,
                        "Result":result
                    }

                    updated = pd.concat(
                        [df,pd.DataFrame([new_record])],
                        ignore_index=True
                    )
                    save_data(updated)
                    st.success("Student added successfully!")
                    st.rerun()

    with tab2:

        if not df.empty:

            edit_id = st.selectbox(
                "Select Student ID",
                df["Student_ID"].astype(str).tolist()
            )

            record = df[df["Student_ID"].astype(str)==edit_id].iloc[0]

            with st.form("edit_student"):

                name = st.text_input("Student Name",str(record["Student_Name"]))
                attendance = st.number_input(
                    "Attendance",0,100,int(record["Attendance_Percentage"])
                )

                p = st.number_input("Python",0,100,int(record["Python_Marks"]))
                j = st.number_input("Java",0,100,int(record["Java_Marks"]))
                db = st.number_input("DBMS",0,100,int(record["DBMS_Marks"]))
                stats = st.number_input(
                    "Statistics",0,100,int(record["Statistics_Marks"])
                )
                excel = st.number_input(
                    "Excel",0,100,int(record["Excel_Marks"])
                )

                update = st.form_submit_button("Update Student")

                if update:

                    marks = [p,j,db,stats,excel]
                    total,percentage,grade,result = calculate_result(marks)

                    updated = st.session_state.students.copy()
                    idx = updated.index[
                        updated["Student_ID"].astype(str)==edit_id
                    ][0]

                    updated.loc[idx,"Student_Name"] = name
                    updated.loc[idx,"Attendance_Percentage"] = attendance
                    updated.loc[idx,SUBJECTS] = marks
                    updated.loc[idx,"Total_Marks"] = total
                    updated.loc[idx,"Percentage"] = percentage
                    updated.loc[idx,"Grade"] = grade
                    updated.loc[idx,"Result"] = result

                    save_data(updated)
                    st.success("Student updated!")
                    st.rerun()

    with tab3:

        if not df.empty:

            delete_id = st.selectbox(
                "Select Student to Delete",
                df["Student_ID"].astype(str).tolist()
            )

            confirm = st.checkbox("Confirm deletion")

            if st.button("Delete Student"):
                if confirm:
                    updated = st.session_state.students[
                        st.session_state.students["Student_ID"].astype(str)
                        != delete_id
                    ].copy()

                    save_data(updated)
                    st.success("Student deleted!")
                    st.rerun()
                else:
                    st.warning("Please confirm deletion.")

    st.markdown("### Student Database")
    st.dataframe(
        st.session_state.students,
        use_container_width=True,
        hide_index=True
    )

# DOWNLOAD
st.sidebar.markdown("---")
st.sidebar.download_button(
    "⬇ Download Student Data",
    data=st.session_state.students.to_csv(index=False),
    file_name="friend_student_marks.csv",
    mime="text/csv"
)

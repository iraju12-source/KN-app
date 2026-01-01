import streamlit as st
import sqlite3
import pandas as pd

# --- 1. Database Management ---
def init_db():
    conn = sqlite3.connect('karkainandre.db')
    c = conn.cursor()
    # Table for Applicants
    c.execute('''CREATE TABLE IF NOT EXISTS applicants (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    phone TEXT,
                    status TEXT DEFAULT 'Applied',
                    evaluator_id TEXT,
                    level1_score INTEGER DEFAULT 0,
                    level2_score INTEGER DEFAULT 0,
                    level3_score INTEGER DEFAULT 0,
                    level4_score INTEGER DEFAULT 0,
                    level5_score INTEGER DEFAULT 0,
                    total_score INTEGER DEFAULT 0,
                    comments TEXT
                )''')
    conn.commit()
    conn.close()

def add_applicant(name, phone):
    conn = sqlite3.connect('karkainandre.db')
    c = conn.cursor()
    c.execute("INSERT INTO applicants (name, phone) VALUES (?, ?)", (name, phone))
    conn.commit()
    conn.close()

def assign_evaluator(applicant_ids, evaluator_name):
    conn = sqlite3.connect('karkainandre.db')
    c = conn.cursor()
    for app_id in applicant_ids:
        c.execute("UPDATE applicants SET evaluator_id = ?, status = 'Assigned' WHERE id = ?", (evaluator_name, app_id))
    conn.commit()
    conn.close()

def update_scores(app_id, s1, s2, s3, s4, s5, comments):
    total = s1 + s2 + s3 + s4 + s5
    conn = sqlite3.connect('karkainandre.db')
    c = conn.cursor()
    c.execute('''UPDATE applicants SET 
                 level1_score=?, level2_score=?, level3_score=?, level4_score=?, level5_score=?, 
                 total_score=?, comments=?, status='Evaluated' 
                 WHERE id=?''', (s1, s2, s3, s4, s5, total, comments, app_id))
    conn.commit()
    conn.close()

def load_data():
    conn = sqlite3.connect('karkainandre.db')
    df = pd.read_sql_query("SELECT * FROM applicants", conn)
    conn.close()
    return df

# --- 2. Interface Views ---

def applicant_view():
    st.header("📝 Student Application")
    with st.form("app_form"):
        name = st.text_input("Full Name")
        phone = st.text_input("Phone Number")
        submitted = st.form_submit_button("Submit Application")
        if submitted:
            if name and phone:
                add_applicant(name, phone)
                st.success(f"Application submitted for {name}!")
            else:
                st.error("Please fill in all details.")

def coordinator_view():
    st.header("ww Coordinator Dashboard")
    st.info("Assign students to Evaluators here.")
    
    df = load_data()
    # Filter only those not yet fully evaluated or needing reassignment
    unassigned_df = df.copy() 
    
    if not unassigned_df.empty:
        # Multi-select to assign batches
        selected_indices = st.multiselect("Select Students to Assign:", unassigned_df['name'] + " (ID: " + unassigned_df['id'].astype(str) + ")")
        
        # Parse IDs from selection
        selected_ids = [int(x.split("ID: ")[1].replace(")", "")) for x in selected_indices]
        
        # List of Evaluators (You can add more)
        evaluator_list = ["Evaluator A", "Evaluator B", "Evaluator C", "Evaluator D", "Evaluator E"]
        assign_to = st.selectbox("Assign to which Evaluator?", evaluator_list)
        
        if st.button("Assign Selected Batch"):
            if selected_ids:
                assign_evaluator(selected_ids, assign_to)
                st.success(f"Assigned {len(selected_ids)} students to {assign_to}")
                st.rerun()
            else:
                st.warning("Please select at least one student.")
    else:
        st.write("No applications found.")

    st.subheader("Current Database")
    st.dataframe(df)

def evaluator_view():
    st.header("✅ Evaluator Portal")
    
    # Simple login simulation
    my_id = st.selectbox("Who are you?", ["Evaluator A", "Evaluator B", "Evaluator C"])
    
    df = load_data()
    # Filter only students assigned to this evaluator
    my_tasks = df[df['evaluator_id'] == my_id]
    
    if my_tasks.empty:
        st.write("No students assigned to you yet.")
    else:
        st.write(f"You have {len(my_tasks)} students assigned.")
        
        # Select student to grade
        student_choice = st.selectbox("Select Student to Grade", my_tasks['name'] + " (ID: " + my_tasks['id'].astype(str) + ")")
        student_id = int(student_choice.split("ID: ")[1].replace(")", ""))
        
        st.divider()
        st.subheader(f"Grading: {student_choice}")
        
        # 5 Level Test - 20 Marks Each
        col1, col2 = st.columns(2)
        with col1:
            s1 = st.number_input("Level 1 Score (Max 20)", 0, 20)
            s2 = st.number_input("Level 2 Score (Max 20)", 0, 20)
            s3 = st.number_input("Level 3 Score (Max 20)", 0, 20)
        with col2:
            s4 = st.number_input("Level 4 Score (Max 20)", 0, 20)
            s5 = st.number_input("Level 5 Score (Max 20)", 0, 20)
            
        comments = st.text_area("Evaluator Comments")
        
        if st.button("Submit Scores"):
            update_scores(student_id, s1, s2, s3, s4, s5, comments)
            st.success(f"Scores saved for {student_choice}. Total: {s1+s2+s3+s4+s5}/100")
            st.rerun()

def admin_view():
    st.header("🏆 Admin Reports")
    df = load_data()
    
    # Metrics
    total_apps = len(df)
    evaluated = len(df[df['status'] == 'Evaluated'])
    st.metric("Total Applications", total_apps)
    st.metric("Completed Evaluations", evaluated)
    
    st.subheader("Leaderboard (Top Scores)")
    if not df.empty:
        st.dataframe(df.sort_values(by="total_score", ascending=False))
        
        # Download button for Excel/CSV
        st.download_button("Download Report as CSV", df.to_csv(), "report.csv")

# --- 3. Main App Structure ---
def main():
    st.set_page_config(page_title="Karkainandre Project", layout="wide")
    init_db()
    
    st.sidebar.title("Karkainandre Project")
    role = st.sidebar.radio("Select Role", ["Applicant", "Coordinator", "Evaluator", "Admin"])
    
    if role == "Applicant":
        applicant_view()
    elif role == "Coordinator":
        coordinator_view()
    elif role == "Evaluator":
        evaluator_view()
    elif role == "Admin":
        admin_view()

if __name__ == '__main__':
    main()
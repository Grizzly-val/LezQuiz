from tkinter import *
from tkinter import messagebox
from tkinter import ttk
import mysql.connector

# --- DATA DICTIONARIES ---
DBMS_QNA = {
    "What acts as a virtual table based on the result of an SQL query?": "View",
    "Which command is used to save changes permanently to the database?": "COMMIT",
    "Which command restores the database to its previous condition?": "ROLLBACK",
    "What constraint ensures that a column cannot have an empty value?": "NOT NULL",
    "What term represents a value that is unknown or missing?": "NULL",
    "Which clause is used to group query results by a specific column?": "GROUP BY",
    "Which clause is used to filter data after it has been grouped?": "HAVING",
    "What command is used to modify the structure of an existing table?": "ALTER",
    "What function is used to count the number of rows in a query?": "COUNT",
    "What category of SQL commands defines the database structure?": "DDL",
    "What category of commands handles data manipulation like inserting or updating?": "DML",
    "What constraint uniquely identifies each record in a table?": "Primary Key",
    "What key is used to link two tables together by referring to a primary key?": "Foreign Key",
    "Which command retrieves data from a database?": "SELECT",
    "Which command adds new rows to a table?": "INSERT",
    "Which command modifies existing data in a table?": "UPDATE",
    "Which command removes rows from a table?": "DELETE",
    "Which command removes a table or object permanently?": "DROP",
    "What type of DBMS manages data as a collection of related tables?": "RDBMS",
    "Which clause is used to filter rows based on a specific condition?": "WHERE"
}

# [Image of free body diagram physics]

PHYSICS_QNA = {
    "Rate of work?": "Power",
    "Push or pull?": "Force",
    "Mass times velocity?": "Momentum",
    "Resistance to motion?": "Inertia",
    "Unit of frequency?": "Hertz",
    "Path of projectile?": "Trajectory",
    "Bending of light?": "Refraction",
    "Center seeking force?": "Centripetal",
    "Magnitude and direction?": "Vector",
    "Disorder measure?": "Entropy"
}

# [Image of CPU Von Neumann architecture diagram]

COAL_QNA = {
    "Volatile memory?": "RAM",
    "CPU high-speed storage?": "Cache",
    "Instruction code?": "Opcode",
    "Binary digit?": "Bit",
    "Base-16 system?": "Hexadecimal",
    "Assembly translator?": "Assembler",
    "Instruction pointer?": "PC",
    "Internal CPU memory?": "Register",
    "Logical inverter?": "NOT",
    "Data pathway?": "Bus"
}

SUBJECT_MAP = {
    "DBMS": 1,
    "Physics": 2,
    "COAL": 3
}


def get_db_connection():
    return mysql.connector.connect(
        host="localhost", user="root", password="", database="lezquiz_db"
    )



def initialize_subjects():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Data based on your dictionaries: (ID, Name, TotalItems)
        subjects = [
            (101, "DBMS", len(DBMS_QNA)),
            (102, "Physics", len(PHYSICS_QNA)),
            (103, "COAL", len(COAL_QNA))
        ]
        
        query = """
            INSERT IGNORE INTO Subject (SubjectID, SubjectName, SubjectPoints) 
            VALUES (%s, %s, %s)
        """
        
        cursor.executemany(query, subjects)
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error initializing subjects: {e}")

initialize_subjects()






# --- UPDATED QUIZ WINDOW ---
# Added 'user_id' parameter so we know who to save
def start_quiz_window(parent, user_id, subject_name, qna_dict):
    quiz_win = Toplevel(parent)
    quiz_win.title(f"{subject_name} Quiz")
    quiz_win.geometry("700x350")
    quiz_win.config(bg="#e4ffbd")

    questions = list(qna_dict.keys())
    total_q = len(questions)
    state = {"current_index": 0, "score": 0}

    lbl_title = Label(quiz_win, text=f"Question {state['current_index'] + 1}/{total_q}", 
                      font=("Arial", 14, "bold"), bg="#e4ffbd")
    lbl_title.pack(pady=10)

    lbl_question = Label(quiz_win, text=questions[0], font=("Arial", 12), bg="#e4ffbd")
    lbl_question.pack(pady=20)

    ans_entry = Entry(quiz_win, font=("Arial", 12))
    ans_entry.pack(pady=5)
    ans_entry.focus()

    def check_answer():
        user_ans = ans_entry.get().strip().lower()
        current_q_text = questions[state["current_index"]]
        correct_ans = qna_dict[current_q_text].lower()

        if user_ans == correct_ans:
            state["score"] += 1
            messagebox.showinfo("Correct!", "Good job!")
        else:
            messagebox.showerror("Wrong", f"The correct answer was: {qna_dict[current_q_text]}")

        state["current_index"] += 1
        ans_entry.delete(0, END)

        if state["current_index"] < total_q:
            lbl_title.config(text=f"Question {state['current_index'] + 1}/{total_q}")
            lbl_question.config(text=questions[state['current_index']])
        else:
            # --- THIS IS THE SECTION YOU ASKED FOR ---
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                
                # Get the integer ID for the current subject
                sub_id = SUBJECT_MAP[subject_name] + 100
                final_score = state['score']

                # Insert the Record
                query = """
                    INSERT INTO QuizRecord (TakerID, SubjectID, Points) 
                    VALUES (%s, %s, %s)
                """
                cursor.execute(query, (user_id, sub_id, final_score))
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Quiz Finished", f"Score Saved!\nYou scored {final_score} out of {total_q}!")
            except Exception as e:
                messagebox.showerror("Save Error", f"Could not save score: {str(e)}")
            
            quiz_win.destroy()

    btn_submit = Button(quiz_win, text="Submit Answer", command=check_answer, 
                        bg="#182624", fg="white", font=("Arial", 10, "bold"))
    btn_submit.pack(pady=20)
    quiz_win.bind('<Return>', lambda event: check_answer())


def login():
    login_window = Toplevel(window)
    login_window.title("Login")
    login_window.geometry("300x250")
    login_window.config(bg="#e4ffbd")

    Label(login_window, text="Email:", bg="#e4ffbd").pack(pady=5)
    login_email = Entry(login_window)
    login_email.pack()

    Label(login_window, text="Password:", bg="#e4ffbd").pack(pady=5)
    login_password = Entry(login_window, show="*")
    login_password.pack()


    def show_overview(user_id, full_name):
        stats_win = Toplevel(window)
        stats_win.title(f"Stats for {full_name}")
        stats_win.geometry("600x400")
        stats_win.config(bg="#e4ffbd")

        Label(stats_win, text="Performance Overview", font=("Arial", 16, "bold"), bg="#e4ffbd").pack(pady=10)

        # Create a Table (Treeview) to display data nicely
        columns = ("subject", "best", "worst", "avg", "total", "takes")
        tree = ttk.Treeview(stats_win, columns=columns, show="headings", height=8)
        
        # Define Headings
        tree.heading("subject", text="Subject")
        tree.heading("best", text="Best Score")
        tree.heading("worst", text="Worst Score")
        tree.heading("avg", text="Average")
        tree.heading("total", text="Total Points")
        tree.heading("takes", text="Total Takes")
        
        # Define Column Widths
        tree.column("subject", width=100, anchor=CENTER)
        tree.column("best", width=80, anchor=CENTER)
        tree.column("worst", width=80, anchor=CENTER)
        tree.column("avg", width=80, anchor=CENTER)
        tree.column("total", width=80, anchor=CENTER)
        tree.column("takes", width=80, anchor=CENTER)
        tree.pack(pady=10)

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # --- SQL AGGREGATION QUERY ---
            # 1. Join QuizTaken with Subject to get names
            # 2. Filter by current User ID
            # 3. Group by Subject to calculate Math
            query = """
                SELECT 
                    Subject.SubjectName,
                    Subject.SubjectPoints,
                    COUNT(*),
                    MAX(QuizRecord.Points), 
                    MIN(QuizRecord.Points), 
                    AVG(QuizRecord.Points)
                FROM QuizRecord
                JOIN Subject ON QuizRecord.SubjectID = Subject.SubjectID    
                WHERE QuizRecord.TakerID = %s
                GROUP BY Subject.SubjectName
            """
            
            cursor.execute(query, (user_id,))
            results = cursor.fetchall()
            conn.close()

            if not results:
                Label(stats_win, text="No quizzes taken yet!", bg="#e4ffbd", fg="red").pack()
            
            for row in results:
                subject = row[0]
                subjectPts = row[1]
                numberTakes = row[2]
                best = row[3]
                worst = row[4]
                # Format average to 2 decimal places
                avg = f"{float(row[5]):.2f}"
            

                
                tree.insert("", END, values=(subject, best, worst, avg, subjectPts, numberTakes))

        except Exception as e:
            messagebox.showerror("Fetch Error", str(e))


        def reset_stats():
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                
                reset_query = "DELETE FROM QuizRecord WHERE TakerID = %s"

                cursor.execute(reset_query, (user_id,))

                conn.commit()

                messagebox.showinfo("Reset", "Account reset executed")
                conn.close()
            except Exception as e:
                messagebox.showerror("Reset failed ", str(e))

            
        Button(stats_win, text="Reset", command=reset_stats, bg="#821F1F", fg="white").pack(pady=10)
        Button(stats_win, text="Close", command=stats_win.destroy, bg="#800000", fg="white").pack(pady=10)

            




    # Added user_id parameter here
    def in_account(user_id, full_name):
  
        login_window.destroy()
        inAcc_window = Toplevel(window)
        inAcc_window.title(f"Dashboard - {full_name}")
        inAcc_window.geometry("300x400")
        inAcc_window.config(bg="#e4ffbd")

        Label(inAcc_window, text=f"Hello, {full_name}", font=("Arial", 10), bg="#e4ffbd").pack(pady=10)
        Label(inAcc_window, text="Select a Subject", font=("Arial", 14, "bold"), bg="#e4ffbd").pack(pady=10)

        # PASS THE user_id TO THE QUIZ WINDOW
        Button(inAcc_window, text="Take DBMS Quiz", width=20, bg="#182624", fg="white",
               command=lambda: start_quiz_window(inAcc_window, user_id, "DBMS", DBMS_QNA)).pack(pady=10)

        Button(inAcc_window, text="Take Physics Quiz", width=20, bg="#182624", fg="white",
               command=lambda: start_quiz_window(inAcc_window, user_id, "Physics", PHYSICS_QNA)).pack(pady=10)

        Button(inAcc_window, text="Take COAL Quiz", width=20, bg="#182624", fg="white",
               command=lambda: start_quiz_window(inAcc_window, user_id, "COAL", COAL_QNA)).pack(pady=10)
        
        Label(inAcc_window, text="-----------------", bg="#e4ffbd").pack()
        Button(inAcc_window, text="View Account Overview", width=20, bg="#004d40", fg="white",
                    command=lambda: show_overview(user_id, full_name)).pack(pady=10)

        Button(inAcc_window, text="Log Out", width=20, bg="#800000", fg="white",
               command=inAcc_window.destroy).pack(pady=20)


    def enter_account():
        email = login_email.get()
        password = login_password.get()
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # WE NOW FETCH TakerID ALSO
            query = "SELECT TakerID, FullName FROM QuizTaker WHERE Email = %s AND Password = %s"
            
            cursor.execute(query, (email, password))
            result = cursor.fetchone()
            conn.close()


            if result:
                # result[0] is TakerID, result[1] is FullName
                messagebox.showinfo("Success", f"Welcome back, {result[1]}!")
                in_account(result[0], result[1])
            else:
                messagebox.showerror("Error", "Invalid Email or Password")

        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        
    Button(login_window, text="Login", command=enter_account, bg="#182624", fg="white").pack(pady=20)



# --- REGISTRATION ---
def register_taker():
    reg_window = Toplevel(window)
    reg_window.title("Register New Taker")
    reg_window.geometry("300x350")
    reg_window.config(bg="#e4ffbd")

    Label(reg_window, text="Full Name:", bg="#e4ffbd").pack(pady=5)
    entry_name = Entry(reg_window)
    entry_name.pack()

    Label(reg_window, text="Email:", bg="#e4ffbd").pack(pady=5)
    entry_email = Entry(reg_window)
    entry_email.pack()

    Label(reg_window, text="Password:", bg="#e4ffbd").pack(pady=5)
    entry_password = Entry(reg_window, show="*")
    entry_password.pack()



    def save_to_db():
        name = entry_name.get()
        email = entry_email.get()
        password = entry_password.get()

        if not name or not email or not password:
            messagebox.showerror("Error", "All fields are required!")
            return
        
        if len(password) < 4 or len(password) > 20: 
            messagebox.showerror("Error", "Password must be between 4 and 20 characters")
            return

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # --- FIXED LOGIC: Single Table Insert ---
            # We insert everything into one table. No second query needed.
            query = "INSERT INTO QuizTaker (FullName, Email, Password) VALUES (%s, %s, %s)"
            cursor.execute(query, (name, email, password))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", f"User {name} Registered! Please Login.")
            reg_window.destroy()
            
        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", "Email already exists!")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))



    Button(reg_window, text="Register", command=save_to_db, bg="#182624", fg="white").pack(pady=20)



# --- UPDATE EMAIL LOGIC ---
def update_email_window():
    update_win = Toplevel(window)
    update_win.title("Update Email Address")
    update_win.geometry("350x350")
    update_win.config(bg="#e4ffbd")

    Label(update_win, text="Verify Credentials", font=("Arial", 10, "bold"), bg="#e4ffbd").pack(pady=10)

    Label(update_win, text="Current Email:", bg="#e4ffbd").pack()
    old_email_entry = Entry(update_win)
    old_email_entry.pack()

    Label(update_win, text="Password:", bg="#e4ffbd").pack()
    pass_entry = Entry(update_win, show="*")
    pass_entry.pack()

    Label(update_win, text="-----------------", bg="#e4ffbd").pack(pady=5)

    Label(update_win, text="New Email:", bg="#e4ffbd").pack()
    new_email_entry = Entry(update_win)
    new_email_entry.pack()

    def process_update():
        old_email = old_email_entry.get()
        password = pass_entry.get()
        new_email = new_email_entry.get()

        if not old_email or not password or not new_email:
            messagebox.showerror("Error", "All fields are required")
            return

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            # 1. Check if user exists with Old Email + Password
            check_query = "SELECT TakerID FROM QuizTaker WHERE Email = %s AND Password = %s"
            cursor.execute(check_query, (old_email, password))
            user = cursor.fetchone()

            if user:
                # 2. Update the email
                update_query = "UPDATE QuizTaker SET Email = %s WHERE TakerID = %s"
                try:
                    cursor.execute(update_query, (new_email, user[0]))
                    conn.commit()
                    messagebox.showinfo("Success", "Email updated successfully!")
                    update_win.destroy()
                except mysql.connector.IntegrityError:
                    messagebox.showerror("Error", "That new email is already taken!")
            else:
                messagebox.showerror("Error", "Invalid Old Email or Password")
            
            conn.close()

        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    Button(update_win, text="Update Email", command=process_update, bg="#182624", fg="white").pack(pady=20)


# --- DELETE ACCOUNT LOGIC ---
def delete_account_window():
    del_win = Toplevel(window)
    del_win.title("Delete Account")
    del_win.geometry("300x250")
    del_win.config(bg="#e4ffbd")

    Label(del_win, text="WARNING: This cannot be undone!", fg="red", bg="#e4ffbd").pack(pady=10)

    Label(del_win, text="Enter Email to Confirm:", bg="#e4ffbd").pack()
    del_email_entry = Entry(del_win)
    del_email_entry.pack()

    Label(del_win, text="Enter Password to Confirm:", bg="#e4ffbd").pack()
    del_pass_entry = Entry(del_win, show="*")
    del_pass_entry.pack()

    def process_delete():
        email = del_email_entry.get()
        password = del_pass_entry.get()

        if not email or not password:
            messagebox.showerror("Error", "Credentials required")
            return

        confirm = messagebox.askyesno("Confirm Delete", "Are you sure? All your quiz history will be lost.")
        if not confirm:
            return

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            # 1. Verify User
            check_query = "SELECT TakerID FROM QuizTaker WHERE Email = %s AND Password = %s"
            cursor.execute(check_query, (email, password))
            user = cursor.fetchone()

            if user:
                user_id = user[0]
                
                # 2. DELETE HISTORY FIRST (Foreign Key Constraint)

                cursor.execute("DELETE FROM QuizRecord WHERE TakerID = %s", (user_id,))
                
                # 3. DELETE USER
                cursor.execute("DELETE FROM QuizTaker WHERE TakerID = %s", (user_id,))
                
                conn.commit()
                messagebox.showinfo("Goodbye", "Account and data deleted successfully.")
                del_win.destroy()
            else:
                messagebox.showerror("Error", "Invalid Credentials")
            
            conn.close()

        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    Button(del_win, text="PERMANENTLY DELETE", command=process_delete, bg="#800000", fg="white").pack(pady=20)




# --- MAIN WINDOW ---
window = Tk()
window.geometry("500x550")
window.title("LezQuiz! Database Management System")
window.config(background="#e4ffbd")

label = Label(window, text="Welcome to LezQuiz!", font=("Sans-Serif", 24, "bold"), fg="#182624", bg="#e4ffbd")
label.pack(pady=30)

btn_frame = Frame(window, bg="#e4ffbd")
btn_frame.pack(pady=10)


btn_login = Button(btn_frame, text="1. Login", font=("Arial", 12), 
                   bg="#182624", fg="white", width=25, command=login)
btn_login.pack(pady=10)



btn_reg = Button(btn_frame, text="2. Register as Quiz Taker", font=("Arial", 12), 
                 bg="#182624", fg="white", width=25, command=register_taker)
btn_reg.pack(pady=10)




Label(btn_frame, text="--- Account Settings ---", bg="#e4ffbd", fg="#555").pack(pady=5)




btn_update = Button(btn_frame, text="3. Update Email", font=("Arial", 12), 
                 bg="#004d40", fg="white", width=25, command=update_email_window)
btn_update.pack(pady=10)


btn_delete = Button(btn_frame, text="4. Delete Account", font=("Arial", 12), 
                 bg="#800000", fg="white", width=25, command=delete_account_window)
btn_delete.pack(pady=10)

window.mainloop()
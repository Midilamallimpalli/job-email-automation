from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import os

app = Flask(__name__)
app.secret_key = "secretkey"

# ---------------- DATABASE CONFIG ----------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Midila@2004'
app.config['MYSQL_DB'] = 'job_email_db'

mysql = MySQL(app)
bcrypt = Bcrypt(app)

# ---------------- HOME ----------------
@app.route('/')
def home():
    return redirect('/login')

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = bcrypt.generate_password_hash(
            request.form['password']
        ).decode('utf-8')

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",
            (name,email,password)
        )
        mysql.connection.commit()
        cur.close()
        return redirect('/login')

    return render_template('register.html')

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()  # user will be a tuple like (id, name, email, password_hash)
        cur.close()

        if user and bcrypt.check_password_hash(user[3], password):
            # Login successful
            session['user_id'] = user[0]   # store user id in session
            return redirect('/dashboard')  # redirect to dashboard

        # Login failed
        return render_template('login.html', error="Invalid email or password")

    return render_template('login.html')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')  # redirect to login if not logged in

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM recruiters")
    recruiters = cur.fetchall()
    cur.close()
    return render_template('dashboard.html', recruiters=recruiters)

# ---------------- ADD RECRUITER ----------------
@app.route('/add_recruiter', methods=['POST'])
def add_recruiter():
    name = request.form['recruiter_name']
    email = request.form['recruiter_email']
    org = request.form['organization']
    role = request.form['job_role']

    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO recruiters(recruiter_name,recruiter_email,organization,job_role) VALUES(%s,%s,%s,%s)",
        (name,email,org,role)
    )
    mysql.connection.commit()
    cur.close()
    return redirect('/dashboard')

# ---------------- SEND EMAIL ----------------
@app.route('/send_email/<email>')
def send_email(email):

    sender = "mallimpallimidila@gmail.com"
    password = "ypyhllwggrfbflep"  # your app password

    # --- CREATE EMAIL MESSAGE ---
    msg = MIMEMultipart()
    msg['From'] = sender
    msg['To'] = email
    msg['Subject'] = "Job Application"

    body = """
Hello,

I am interested in applying for this role.
Please find my resume attached.

Thank you.
"""
    msg.attach(MIMEText(body, 'plain'))

    # --- FIND RESUME AUTOMATICALLY ---
    uploads_folder = os.path.join(os.path.dirname(__file__), 'uploads')
    if not os.path.exists(uploads_folder):
        raise FileNotFoundError(f"Uploads folder not found: {uploads_folder}")

    # Pick the first PDF in uploads
    pdf_files = [f for f in os.listdir(uploads_folder) if f.lower().endswith('.pdf')]
    if not pdf_files:
        raise FileNotFoundError(f"No PDF found in uploads folder: {uploads_folder}")

    resume_path = os.path.join(uploads_folder, pdf_files[0])

    # Attach the resume
    with open(resume_path, "rb") as f:
        part = MIMEApplication(f.read(), Name=pdf_files[0])
        part['Content-Disposition'] = f'attachment; filename="{pdf_files[0]}"'
        msg.attach(part)

    # --- SEND EMAIL ---
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender, password)
    server.send_message(msg)
    server.quit()

    return redirect('/dashboard')


if __name__ == '__main__':
    app.run(debug=True)
from flask import Flask, render_template, redirect, url_for, session, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import bcrypt
import time
from datetime import timedelta
import requests
from bs4 import BeautifulSoup
import certifi
import urllib3
import sqlite3
import os
from langchain_google_genai import GoogleGenerativeAI
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__, static_url_path='/static')
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///HealthRadar.db'
API_KEY = os.getenv("News_API_key")
TRUSTED_SOURCES = "medical-news-today,healthline,webmd"

api_key=os.getenv("Google_API_key")
llm=GoogleGenerativeAI(model="gemini-1.5-flash",google_api_key=api_key,temperature=0.7)

db = SQLAlchemy(app)

class Member(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    name=db.Column(db.String(150))
    username=db.Column(db.String(150))
    email=db.Column(db.String(200), unique=True)
    password=db.Column(db.String(200))

class Doctor(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    name=db.Column(db.String(150))
    username=db.Column(db.String(150))
    email=db.Column(db.String(200), unique=True)
    password=db.Column(db.String(200))

class Diseases(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    title=db.Column(db.String(200), nullable=False)
    info=db.Column(db.Text, nullable=False)
    name=db.Column(db.String(150), nullable=False)

@app.route('/')
def home():
    return render_template('Home.html')

@app.route("/newdiseaseschatbot", methods=["GET", "POST"])
def newdiseaseschatbot():
    if request.method == "POST":
        if request.is_json:
            data = request.get_json()
            user_input = data.get("disease", "")
            answer = llm.invoke(f"Give a detailed answer on effects, solutions, and causes of {user_input} like a doctor explaining this to the victim.")
            return jsonify({"answer": answer})
        else:
            return jsonify({"error": "Request must be JSON"}), 415

    return render_template("newdiseaseschatbot.html")

@app.route("/api/news")
def get_health_news():
    url = (
        f"https://newsapi.org/v2/top-headlines?"
        f"sources={TRUSTED_SOURCES}&language=en&pageSize=9&apiKey={API_KEY}"
    )
    response = requests.get(url)
    data = response.json()

    articles = []
    if "articles" in data:
        for article in data["articles"]:
            articles.append({
                "title": article.get("title"),
                "description": article.get("description"),
                "url": article.get("url"),
                "urlToImage": article.get("urlToImage") or "https://via.placeholder.com/400x200",
                "source": article["source"]["name"]
            })

    return jsonify(articles)

@app.route('/register/<role>', methods=['GET', 'POST'])
def register(role):
    if request.method == "POST":
        name=request.form['name']
        username=request.form['username']
        email=request.form['email'].lower()
        password=request.form['password']

        hashed_password=bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        if role == "member":
            new_user=Member(name=name, username=username, email=email, password=hashed_password)
            db.session.add(new_user)
        elif role == "doctor":
            new_user=Doctor(name=name, username=username, email=email, password=hashed_password)
            db.session.add(new_user)

        db.session.commit()
        return redirect(url_for("login", role=role))
    return render_template("Register.html", role=role)

@app.route('/login/<role>', methods=['GET', 'POST'])
def login(role):
    if request.method == "POST":
        username=request.form['username']
        password=request.form['password']

        user=None

        if role == "member":
            user=Member.query.filter_by(username=username).first()
        elif role == "doctor":
            user=Doctor.query.filter_by(username=username).first()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user.password):
            session['user_id'] = user.id
            session['name'] = user.name
            session['username'] = user.username
            session['email'] = user.email
            session['role'] = role

            if role == "member":
                return redirect(url_for("memberdashboard"))
            elif role == "doctor":
                return redirect(url_for("doctordashboard"))
            
        else:
            flash("Invalid Credentials")
    return render_template("Login.html", role=role)

@app.route('/member/dashboard')
def memberdashboard():
    if 'role' in session and session['role'] == "member":
        return render_template("MemberDashboard.html", name=session['name'], username=session['username'], email=session['email'])
    return redirect(url_for("login", role='member'))

@app.route('/doctor/dashboard')
def doctordashboard():
    if 'role' in session and session['role'] == "doctor":
        return render_template("DoctorDashboard.html", name=session['name'], username=session['username'], email=session['email'])
    return redirect(url_for("login", role='doctor'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/doctordiseaserepository")
def doctordiseaserepository():
    diseases = Diseases.query.all()
    return render_template("DoctorDiseaseRepository.html", diseases=diseases)

@app.route('/addingdiseases', methods=['GET', 'POST'])
def addingdiseases():
    if request.method == "POST":
        title=request.form['title']
        info=request.form['info']
        name=request.form['name']

        new_diseases=Diseases(title=title, info=info, name=name)

        db.session.add(new_diseases)
        db.session.commit()
        return redirect(url_for("doctordiseaserepository"))
    
    diseases = Diseases.query.all()
    return render_template("DoctorDiseaseRepository.html", diseases=diseases)

@app.route("/diseaserepositoryinformation")
def diseases():
    return render_template("DiseaseInformationDashboard.html")

@app.route("/diseaserepository")
def diseaserepository():
    diseases = Diseases.query.all()
    return render_template("DiseasesRepository.html", diseases=diseases)

@app.route("/disease/<int:disease_id>")
def viewrepository(disease_id):
    diseases = Diseases.query.get_or_404(disease_id)
    return render_template("ViewRepository.html", diseases=diseases)

@app.route('/diseasechatbot')
def diseasechatbot():
    return render_template("diseasechatbot.html")

@app.route('/healthlibrary')
def healthlibrary():
    return render_template("HealthLibrary.html")

@app.route('/Diseases and Conditions')
def diseases_and_conditions():
    return render_template('diseasesandcondition.html')

@app.route('/Abdominal Pain in Adults')
def abdominal_pain_in_adults():
    return render_template('abdominalpaininadults.html')

@app.route('/Back Pain in Adults')
def back_pain_in_adults():
    return render_template('backpaininadults.html')

@app.route('/Chest Pain in Adults')
def chest_pain_in_adults():
    return render_template('chestpaininadults.html')

@app.route('/Constipation in Adults')
def constipation_in_adults():
    return render_template('constipationinadults.html')

@app.route('/Cough in Adults')
def cough_in_adults():
    return render_template('coughinadults.html')

@app.route('/Dizziness in Adults')
def dizziness_in_adults():
    return render_template('dizzinessinadults.html')

@app.route('/Eye Problem in Adults')
def eye_problems_in_adults():
    return render_template('eyeproblemsinadults.html')

@app.route('/Knee Pain in Adults')
def knee_pain_in_adults():
    return render_template('kneepaininadults.html')

@app.route('/Fever in Children')
def fever_in_children():
    return render_template('feverinchildren.html')

@app.route('/Diarrohea in Children')
def diarrohea_in_children():
    return render_template('diarroheainchildren.html')

@app.route('/Abdominal Pain in Children')
def abdominal_pain_in_children():
    return render_template('abdominalpaininchildren.html')

@app.route('/Joint Pain in Children')
def joint_pain_in_children():
    return render_template('jointpaininchildren.html')

@app.route('/Ear Problems in Children')
def ear_problems_in_children():
    return render_template('earproblemsinchildren.html')

@app.route('/Headaches in Children')
def headaches_in_children():
    return render_template('headachesinchildren.html')

@app.route('/Cough in Children')
def cough_in_children():
    return render_template('coughinchildren.html')

@app.route('/Eye Problems in Children')
def eye_problems_in_children():
    return render_template('eyeproblemsinchildren.html')

@app.route('/First Aid')
def first_aid():
    return render_template('firstaid.html')

@app.route('/verify', methods=['GET', 'POST'])
def verify():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login', role='doctor'))

    doctor = Doctor.query.get(session['user_id'])

    if request.method == 'POST':
        doctor_name = request.form.get('name', '').strip()

        if search_nmc_doctor(doctor_name):
            doctor.verified = True
            db.session.commit()
            flash("Verification complete!")
            return redirect(url_for('doctordashboard'))
        else:
            flash("Verification failed. Name not found in government database.")
            return redirect(url_for('doctordashboard'))

    return render_template('verified.html')

def search_nmc_doctor(doctor_name):
    url = "https://www.nmc.org.in/information-desk/registered-medical-practitioners/"
    params = {"name": doctor_name}

    try:
        response = requests.get(url, params=params, verify=certifi.where(), timeout=10)
        response.raise_for_status()
    except requests.exceptions.SSLError:
        response = requests.get(url, params=params, verify=False)
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
        return False

    soup = BeautifulSoup(response.text, "html.parser")
    table = soup.find("table")
    if not table:
        return False

    rows = table.find_all("tr")[1:]
    for row in rows:
        cols = row.find_all("td")
        if len(cols) < 4:
            continue
        name = cols[0].text.strip()
        if name.lower() == doctor_name.lower():
            return True

    return False


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
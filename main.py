from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "campus_secret_key"

UPLOAD_FOLDER = 'static/uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
DB_PATH = os.path.join(os.path.dirname(__file__), 'campus_life.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Added 'contact' TEXT column
    c.execute('''CREATE TABLE IF NOT EXISTS items 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  status TEXT, category TEXT, title TEXT, school TEXT, image_path TEXT, contact TEXT)''')
    conn.commit()
    conn.close()

@app.route('/')
def select_school():
    if 'school' in session:
        return render_template('index.html', school=session['school'])
    return render_template('select_school.html')

@app.route('/set_school', methods=['POST'])
def set_school():
    session['school'] = request.form['school']
    return redirect('/')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'school' not in session: return redirect('/')
    
    if request.method == 'POST':
        title = request.form['title']
        category = request.form['category']
        status = request.form['status']
        contact = request.form.get('contact', '') # Get contact from form
        school = session['school']
        
        file = request.files.get('image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            image_path = filename
        else:
            image_path = ""

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # Insert 6 values now including contact
        c.execute("INSERT INTO items (status, category, title, school, image_path, contact) VALUES (?, ?, ?, ?, ?, ?)",
                  (status, category, title, school, image_path, contact))
        conn.commit()
        conn.close()
        return redirect('/browse')
    return render_template('upload.html')

@app.route('/browse')
def browse():
    if 'school' not in session: return redirect('/')
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM items WHERE school = ?", (session['school'],))
    items = c.fetchall()
    conn.close()
    return render_template('browse.html', items=items, school=session['school'])

@app.route('/set_school_manual')
def reset_school():
    session.pop('school', None)
    return redirect('/')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
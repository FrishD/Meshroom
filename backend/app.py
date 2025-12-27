from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
import os
import uuid
import subprocess
import sqlite3
from config import config
from functools import wraps

app = Flask(__name__)
app.config.from_object(config[os.getenv('FLASK_CONFIG', 'default')])
CORS(app, supports_credentials=True)

# --- Database ---
def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE_PATH'])
    conn.row_factory = sqlite3.Row
    return conn

# --- Auth ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return jsonify({"message": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated_function

# --- Routes ---
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if username == app.config['ADMIN_USERNAME'] and password == app.config['ADMIN_PASSWORD']:
        session['logged_in'] = True
        return jsonify({"message": "Login successful!"}), 200
    else:
        return jsonify({"message": "Invalid credentials"}), 401

@app.route('/logout', methods=['POST'])
@login_required
def logout():
    session.pop('logged_in', None)
    return jsonify({"message": "Logout successful!"}), 200


@app.route('/upload', methods=['POST'])
@login_required
def upload_files():
    if 'images' not in request.files:
        return jsonify({"message": "No images part in the request"}), 400

    files = request.files.getlist('images')
    if not files or files[0].filename == '':
        return jsonify({"message": "No selected files"}), 400

    location = request.form.get('location')
    date = request.form.get('date')
    description = request.form.get('description')

    session_id = str(uuid.uuid4())
    session_folder = os.path.join(app.config['UPLOAD_FOLDER'], session_id)
    os.makedirs(session_folder)

    for file in files:
        if file:
            filename = file.filename
            file.save(os.path.join(session_folder, filename))

    conn = get_db_connection()
    conn.execute(
        'INSERT INTO projects (session_id, status, location, date, description) VALUES (?, ?, ?, ?, ?)',
        (session_id, 'processing', location, date, description)
    )
    conn.commit()
    conn.close()

    script_path = os.path.join(os.getcwd(), 'scripts', 'process_images.py')
    absolute_session_folder = os.path.abspath(session_folder)
    subprocess.Popen(['python', script_path, absolute_session_folder, session_id])

    return jsonify({"message": f"Files uploaded. Processing started for session {session_id}"}), 200

@app.route('/projects', methods=['GET'])
@login_required
def get_projects():
    conn = get_db_connection()
    projects = conn.execute('SELECT * FROM projects').fetchall()
    conn.close()
    return jsonify([dict(ix) for ix in projects])

@app.route('/models/<session_id>/<model_name>')
@login_required
def get_model(session_id, model_name):
    project_folder = os.path.join(app.config['UPLOAD_FOLDER'], session_id, 'output')

    # In a real application, you would have a more robust way of finding the model file
    # For now, we'll assume the model is the first .obj file in the directory
    for file in os.listdir(project_folder):
        if file == "texturedMesh.obj":
            return send_from_directory(project_folder, file)

    return jsonify({"message": "Model not found"}), 404


if __name__ == '__main__':
    if not os.path.exists(app.config['DATABASE_PATH']):
        import init_db
        init_db.init_db()
    app.run(host='0.0.0.0', port=5000)

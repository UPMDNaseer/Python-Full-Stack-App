from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import sessionmaker, declarative_base
import jwt
import datetime
from functools import wraps
import os

SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret")

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# --- Database (SQLite + SQLAlchemy) ---
engine = create_engine('sqlite:///app.db', connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    password = Column(String(200), nullable=False)  # plain for demo only

class Note(Base):
    __tablename__ = 'notes'
    id = Column(Integer, primary_key=True, index=True)
    user = Column(String(100), nullable=False)
    title = Column(String(200))
    content = Column(Text)

Base.metadata.create_all(bind=engine)

# --- Auth helpers ---
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth = request.headers.get('Authorization', None)
        if auth and auth.startswith("Bearer "):
            token = auth.split(" ", 1)[1]
        if not token:
            return jsonify({"message":"Token is missing!"}), 401
        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            current_user = data['sub']
        except Exception as e:
            return jsonify({"message":"Token is invalid!", "error": str(e)}), 401
        return f(current_user, *args, **kwargs)
    return decorated
# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({"message":"username and password required"}), 400
    db = SessionLocal()
    if db.query(User).filter_by(username=username).first():
        db.close()
        return jsonify({"message":"username already exists"}), 400
    user = User(username=username, password=password)
    db.add(user); db.commit(); db.close()
    return jsonify({"message":"registered"}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username'); password = data.get('password')
    db = SessionLocal()
    user = db.query(User).filter_by(username=username, password=password).first()
    db.close()
    if not user:
        return jsonify({"message":"invalid credentials"}), 401
    token = jwt.encode({
        "sub": username,
        "iat": datetime.datetime.utcnow().timestamp(),
        "exp": (datetime.datetime.utcnow() + datetime.timedelta(days=2)).timestamp()
    }, SECRET_KEY, algorithm="HS256")
    return jsonify({"token": token})

@app.route('/api/notes', methods=['GET'])
@token_required
def get_notes(current_user):
    db = SessionLocal()
    notes = db.query(Note).filter_by(user=current_user).all()
    result = [{"id":n.id,"title":n.title,"content":n.content} for n in notes]
    db.close()
    return jsonify(result)

@app.route('/api/notes', methods=['POST'])
@token_required
def create_note(current_user):
    data = request.json
    title = data.get('title')
    content = data.get('content')
    db = SessionLocal()
    note = Note(user=current_user, title=title, content=content)
    db.add(note); db.commit()
    db.refresh(note)
    db.close()
    return jsonify({"id": note.id, "title": note.title, "content": note.content}), 201

@app.route('/api/notes/<int:note_id>', methods=['PUT'])
@token_required
def update_note(current_user, note_id):
    data = request.json
    db = SessionLocal()
    note = db.query(Note).filter_by(id=note_id, user=current_user).first()
    if not note:
        db.close()
        return jsonify({"message":"not found"}), 404
    note.title = data.get('title', note.title)
    note.content = data.get('content', note.content)
    db.commit(); db.refresh(note); db.close()
    return jsonify({"id":note.id,"title":note.title,"content":note.content})

@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
@token_required
def delete_note(current_user, note_id):
    db = SessionLocal()
    note = db.query(Note).filter_by(id=note_id, user=current_user).first()
    if not note:
        db.close()
        return jsonify({"message":"not found"}), 404
    db.delete(note); db.commit(); db.close()
    return jsonify({"message":"deleted"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

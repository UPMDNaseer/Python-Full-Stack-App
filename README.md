# Python Full-Stack Example (Flask + Vanilla JS)
## What's inside
- Flask backend with JWT-based simple auth (demo, do NOT use plain passwords in production)
- SQLite database (app.db)
- Simple frontend (templates/index.html + static/app.js) that talks to the API

## Run locally
1. Create a virtualenv:
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
2. Install requirements:
   pip install -r requirements.txt
3. Run:
   python app.py
4. Open http://127.0.0.1:5000 in your browser.

## Notes
- This is a compact demo. For production use: hash passwords, use refresh tokens, validate inputs, enable HTTPS, etc.

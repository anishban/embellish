# Backend database setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m flask --app app db init        # once
python -m flask --app app db migrate -m "Initial database"
python -m flask --app app db upgrade
python seed.py
python app.py
```

SQLite is located at `backend/instance/saree_store.db`; inspect it with DB Browser for SQLite or `sqlite3 instance/saree_store.db ".tables"`.

To reset development data, stop Flask, delete `instance/saree_store.db`, then run `python -m flask --app app db upgrade` and `python seed.py`. Do not expose this operation through an API.

Models use Flask-SQLAlchemy and migrations are managed with Flask-Migrate. React communicates only with Flask REST endpoints; it never accesses SQLite directly.

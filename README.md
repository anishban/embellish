# Saanvi Weaves

A responsive React prototype for a small saree boutique, with a separate Flask API skeleton.

## Start everything

From the repository root, run this single PowerShell command:

```powershell
.\start.ps1
```

It creates the backend virtual environment if needed, installs dependencies, applies migrations, seeds the CSV inventory, and opens backend and frontend terminals.

## Run the frontend

```powershell
cd frontend
npm install
npm run dev
```

The React source is divided into `components`, customer/owner `pages`, `layouts`, mock `data`, state `context`, and future-facing `services`. The prototype persists authentication, cart, wishlist, orders, and inventory changes to localStorage.

## Run the backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

The API starts at `http://127.0.0.1:5000`; `GET /api/health` is a simple health check. Blueprint route files cover auth, products, orders, cart/wishlist, and owner APIs with realistic-shaped placeholder JSON.

## Demo behaviour

- Customer login accepts any ten-digit phone number. Its development OTP is `1234`.
- Owner login: `owner@saanvi.test` / `saanvi123`.
- Checkout uses Cash on Delivery. BHIM UPI is visibly disabled until a payment integration is added.

## Future integration points

- Replace the mock OTP in `backend/routes/auth.py` and `backend/services/auth_service.py` with an SMS provider.
- Add Flask-SQLAlchemy/database configuration to `backend/config.py`; model field definitions already reflect the intended relational tables.
- Replace frontend local state in `frontend/src/context/StoreContext.jsx` with calls through `frontend/src/services/` when APIs are implemented.
- Add BHIM UPI order initiation and verification in the order service/API, then enable it in `Checkout.jsx`.

4) Payment gateway (Razorpay)

To accept real payments via Razorpay:
- Add Razorpay API keys to your environment:

```powershell
setx RAZORPAY_KEY_ID "your_key_id"
setx RAZORPAY_KEY_SECRET "your_key_secret"
```
- Install the SDK (already in `backend/requirements.txt`):

```powershell
# activate venv first
pip install -r backend\requirements.txt
```
- The backend exposes two endpoints:
	- `POST /api/auth/payments/razorpay/create-order/` — server creates a Razorpay order for a previously created `Order` and returns `razorpay_order` and `key_id` for checkout.
	- `POST /api/auth/payments/razorpay/verify/` — frontend posts `payment_id`, `razorpay_order_id`, `razorpay_payment_id`, and `razorpay_signature` after checkout; server verifies signature and marks payment completed.

Notes on local testing: Razorpay webhooks require a public URL (use `ngrok` or similar) to test server-side webhook events. Frontend payment flow will still open the Razorpay checkout in the browser.
Backend setup and WebSocket (Channels) instructions

1) Create / activate virtual environment and install requirements (Windows):

```powershell
# from project root
scripts\setup_env.bat
```

2) Manual commands (if you prefer):

```powershell
python -m venv venv
call venv\Scripts\activate
pip install --upgrade pip
pip install -r backend\requirements.txt
python manage.py migrate
python manage.py runserver
```

3) To enable WebSocket real-time tracking (Channels + Daphne):

```powershell
call venv\Scripts\activate
pip install channels daphne
# start Daphne (ASGI server)
daphne -b 0.0.0.0 -p 8000 core.asgi:application
```

Notes:
- `backend/requirements.txt` now includes `channels` and `daphne`.
- The project `core/settings.py` and `core/asgi.py` are resilient if `channels` is not installed; install Channels to enable WebSocket support.
- For production, replace the in-memory channel layer with Redis. See Django Channels docs.

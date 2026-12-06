# DorisA-Kitchen---Confectionery
A static website with a Python/Flask backend.

## Run locally

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`.

## API

- `GET /api/health` - Backend health status
- `GET /api/services` - Available catering services
- `POST /api/contact` - Submit an inquiry

The contact endpoint accepts JSON:

```json
{
  "name": "Customer name",
  "email": "customer@example.com",
  "phone": "+234...",
  "message": "Event details"
}
```

Inquiries are stored in `inquiries.db`. Set `DATABASE_PATH` to use a custom SQLite database path.

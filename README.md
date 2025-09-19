    # Smart Appointment Scheduler (Voice & SMS)

This project is a starter full-stack app (Django backend + React frontend) that demonstrates voice- and SMS-based appointment booking using Twilio.

## Features
- Twilio voice webhook to let callers book appointments conversationally
- Simple SMS confirmations
- API to list providers and create bookings (used by frontend)
- Seed command to create demo providers and availability

## Quickstart
1. unzip and cd into project
2. Edit backend/.env.example and set TWILIO creds and PUBLIC_BASE_URL (use ngrok for local dev)
3. Start the backend and frontend
   - Locally: run backend (python manage.py migrate & runserver) and frontend (npm start)
   - Or use Docker Compose: docker-compose up --build
4. Seed demo data: python manage.py seed_providers
5. Test by visiting the frontend and booking demo slots or call your Twilio number configured to POST to /api/voice/


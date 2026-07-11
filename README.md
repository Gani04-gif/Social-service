# NightLift

NightLift is a polished, production-ready concept for a community ride-sharing platform focused on affordable and safe night travel.

## Features
- Landing page with hero, features, safety, booking, verification, and footer sections
- OTP-driven authentication flows for login and signup
- Passenger ride request and fare estimation APIs
- Dashboard view for passenger status and ride snapshot
- JSON-backed demo store for users, rides, notifications, and OTP state

## Run locally
1. Install dependencies: `pip install -r requirements.txt`
2. Start the Flask app: `python app.py`
3. Open http://localhost:5000

## Test
Run: `python -m unittest discover -s tests -v`

## Notes
The current implementation uses local JSON storage for a demo-ready experience. It is designed to be extended into a full MongoDB + Node/React stack later.

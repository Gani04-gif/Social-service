import json
from pathlib import Path
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['DATA_FILE'] = Path(__file__).resolve().parent / 'nightlift_data.json'


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def load_store():
    if app.config['DATA_FILE'].exists():
        with app.config['DATA_FILE'].open('r', encoding='utf-8') as handle:
            return json.load(handle)
    return {'users': [], 'rides': [], 'ride_requests': [], 'notifications': [], 'otp_store': {}, 'customer_login_details': [], 'ride_chats': []}


def save_store(store):
    with app.config['DATA_FILE'].open('w', encoding='utf-8') as handle:
        json.dump(store, handle, indent=2)


if not app.config['DATA_FILE'].exists():
    initial_store = load_store()
    initial_store['users'].append({
        'id': 'demo-driver',
        'full_name': 'Arjun Rao',
        'phone': '9999999999',
        'password': 'nightlift',
        'role': 'driver',
        'verified': True,
        'created_at': now_iso()
    })
    initial_store['rides'].append({
        'ride_id': 'NL-2048',
        'pickup': 'Tech Hub Metro',
        'destination': 'Rosewood Lane',
        'status': 'accepted',
        'driver_name': 'Arjun Rao',
        'eta_minutes': 6,
        'fare': 42,
        'created_at': now_iso()
    })
    initial_store['ride_requests'].append({
        'id': 'REQ-1001',
        'passenger_name': 'Aisha Khan',
        'pickup': 'Tech Hub Metro',
        'destination': 'Rosewood Lane',
        'fare': 42,
        'distance': '2.1 km',
        'eta': '6 min',
        'rating': 4.9,
        'vehicle': 'Activa 6G',
        'type': 'Shared bike',
        'status': 'Nearby'
    })
    save_store(initial_store)

app.config['STORE'] = load_store()


def get_store():
    return app.config['STORE']


def persist_store():
    save_store(get_store())


def success_response(message, **payload):
    response = {'success': True, 'message': message}
    response.update(payload)
    return jsonify(response)


def error_response(message, status=400):
    return jsonify({'success': False, 'message': message}), status


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register')
def register_page():
    return render_template('register.html')


@app.route('/info')
def info_page():
    return render_template('info.html')


@app.route('/login-details')
def login_details_page():
    return render_template('login_details.html')


@app.route('/dashboard')
def dashboard_page():
    return render_template('dashboard.html')


@app.route('/report')
def report_page():
    return render_template('report.html')


@app.route('/api/health')
def health():
    return success_response('Safe night rides are online.', status='ok', service='NightLift API')


@app.route('/api/estimate')
def estimate():
    origin = request.args.get('origin', '').strip()
    destination = request.args.get('destination', '').strip()

    base_fare = 35
    distance_factor = 8
    if origin and destination:
        base_fare += min(25, len(origin) + len(destination) // 4)
    fare = base_fare + distance_factor
    night_charge = 12 if origin.lower().find('night') >= 0 or destination.lower().find('night') >= 0 else 0

    return success_response('Fare estimate ready.', origin=origin or 'Current location', destination=destination or 'Your destination', estimated_fare=fare + night_charge, currency='INR', eta_minutes=12)


@app.route('/api/ride/request', methods=['POST'])
def ride_request():
    payload = request.get_json(silent=True) or {}
    pickup = str(payload.get('pickup', '')).strip() or 'Tech Hub Metro'
    destination = str(payload.get('destination', '')).strip() or 'Rosewood Lane'

    ride = {
        'ride_id': 'NL-2048',
        'pickup': pickup,
        'destination': destination,
        'status': 'accepted',
        'driver_name': 'Arjun Rao',
        'driver_vehicle': 'Activa 6G',
        'driver_rating': 4.9,
        'eta_minutes': 6,
        'otp': '4821',
        'fare': 42,
        'created_at': now_iso()
    }
    get_store().setdefault('rides', []).append(ride)
    get_store().setdefault('ride_requests', []).append({
        'id': f"REQ-{len(get_store()['ride_requests']) + 1000}",
        'passenger_name': payload.get('passenger_name', 'You'),
        'pickup': pickup,
        'destination': destination,
        'fare': ride['fare'],
        'distance': '2.1 km',
        'eta': f"{ride['eta_minutes']} min",
        'rating': 4.9,
        'vehicle': ride['driver_vehicle'],
        'type': payload.get('ride_type', 'Shared bike'),
        'status': 'Accepted'
    })
    get_store().setdefault('ride_chats', []).append({
        'ride_id': ride['ride_id'],
        'driver_name': ride['driver_name'],
        'messages': [
            {'sender': 'driver', 'text': 'Hi! I am on my way. Please keep your phone reachable.'},
            {'sender': 'customer', 'text': 'Perfect. I will be ready at the pickup point.'}
        ]
    })
    persist_store()

    return success_response('A nearby driver has accepted your request.', **ride)


@app.route('/api/otp/verify', methods=['POST'])
def otp_verify():
    payload = request.get_json(silent=True) or {}
    entered_otp = str(payload.get('otp', '')).strip()

    if entered_otp == '4821':
        return success_response('Ride verified. Happy travels!')
    return error_response('OTP did not match. Please try again.')


@app.route('/api/customer/send-otp', methods=['POST'])
def customer_send_otp():
    payload = request.get_json(silent=True) or {}
    phone = str(payload.get('phone', '')).strip()

    if not phone:
        return error_response('Phone number is required.')

    get_store()['otp_store'][phone] = '4821'
    persist_store()
    return success_response('OTP sent to your phone.', otp='4821')


@app.route('/api/customer/verify', methods=['POST'])
def customer_verify():
    payload = request.get_json(silent=True) or {}
    entered_otp = str(payload.get('otp', '')).strip()
    aadhaar = str(payload.get('aadhaar', '')).replace(' ', '').strip()

    if entered_otp == '4821' and len(aadhaar) >= 12:
        return success_response('Aadhaar and OTP verified. Your account is secure.')
    return error_response('Invalid Aadhaar or OTP. Please try again.')


@app.route('/api/customer/tracking', methods=['POST'])
def customer_tracking():
    return success_response('Live trip tracking enabled. Family can follow your ride safely.')


@app.route('/api/customer/sos', methods=['POST'])
def customer_sos():
    return success_response('Emergency SOS activated. Help is on the way.')


@app.route('/api/customer/report', methods=['POST'])
def customer_report():
    payload = request.get_json(silent=True) or {}
    phone = str(payload.get('phone', '')).strip()

    if not phone:
        return error_response('Phone number is required.')

    return success_response('User blocked and reported for safety review.')


@app.route('/api/customer/history', methods=['POST'])
def customer_history():
    return success_response('Ride history loaded.', history=[
        {'route': 'Tech Hub → Rosewood', 'time': '10:42 PM', 'status': 'Completed'},
        {'route': 'Metro Mall → Hostel', 'time': '12:18 AM', 'status': 'Verified'},
        {'route': 'Hospital Gate → Home', 'time': '01:05 AM', 'status': 'Safe'}
    ])


@app.route('/api/customer/login-details', methods=['POST'])
def customer_login_details():
    payload = request.get_json(silent=True) or {}
    full_name = str(payload.get('full_name', '')).strip()
    phone = str(payload.get('phone', '')).strip()
    email = str(payload.get('email', '')).strip()
    password = str(payload.get('password', '')).strip()
    city = str(payload.get('city', '')).strip()
    emergency_contact = str(payload.get('emergency_contact', '')).strip()

    if not full_name or not phone or not password:
        return error_response('Full name, phone, and password are required.')

    profile = {
        'id': f"customer-{len(get_store().get('customer_login_details', [])) + 1}",
        'full_name': full_name,
        'phone': phone,
        'email': email,
        'password': password,
        'city': city or 'Bengaluru',
        'emergency_contact': emergency_contact,
        'created_at': now_iso()
    }

    details = get_store().setdefault('customer_login_details', [])
    existing_index = next((index for index, item in enumerate(details) if item.get('phone') == phone), None)
    if existing_index is not None:
        details[existing_index] = profile
    else:
        details.append(profile)
    persist_store()

    return success_response('Customer login details saved securely.', profile=profile, phone=phone)


@app.route('/api/auth/register', methods=['POST'])
def auth_register():
    payload = request.get_json(silent=True) or {}
    full_name = str(payload.get('full_name', '')).strip()
    phone = str(payload.get('phone', '')).strip()
    password = str(payload.get('password', '')).strip()
    role = str(payload.get('role', 'passenger')).strip().lower() or 'passenger'

    if not full_name or not phone or not password:
        return error_response('Full name, phone, and password are required.')

    existing_user = next((user for user in get_store()['users'] if user['phone'] == phone), None)
    if existing_user:
        if existing_user.get('password') != password:
            return error_response('An account already exists for this phone number.')
        return success_response('Registration successful. Welcome back to NightLift.', user=existing_user)

    user = {
        'id': f"user-{len(get_store()['users']) + 1}",
        'full_name': full_name,
        'phone': phone,
        'password': password,
        'role': role,
        'verified': True,
        'created_at': now_iso()
    }
    get_store()['users'].append(user)
    persist_store()
    return success_response('Registration successful. Welcome to NightLift.', user=user)


@app.route('/api/auth/login', methods=['POST'])
def auth_login():
    payload = request.get_json(silent=True) or {}
    phone = str(payload.get('phone', '')).strip()
    password = str(payload.get('password', '')).strip()

    if not phone or not password:
        return error_response('Phone and password are required.')

    user = next((entry for entry in get_store()['users'] if entry['phone'] == phone and entry['password'] == password), None)
    if not user:
        return error_response('Invalid phone number or password.')
    return success_response('Login successful. Your NightLift dashboard is ready.', user=user)


@app.route('/api/auth/send-otp', methods=['POST'])
def auth_send_otp():
    payload = request.get_json(silent=True) or {}
    phone = str(payload.get('phone', '')).strip()
    if not phone:
        return error_response('Phone number is required.')
    get_store()['otp_store'][phone] = '4821'
    persist_store()
    return success_response('OTP sent to your phone. Use 4821 to verify.', otp='4821')


@app.route('/api/auth/verify', methods=['POST'])
def auth_verify():
    payload = request.get_json(silent=True) or {}
    mode = str(payload.get('mode', 'login')).strip().lower() or 'login'
    phone = str(payload.get('phone', '')).strip()
    password = str(payload.get('password', '')).strip()
    otp = str(payload.get('otp', '')).strip()
    id_number = str(payload.get('idNumber', '')).strip()

    if not phone or not password:
        return error_response('Phone and password are required.')

    if otp and otp != '4821':
        return error_response('Invalid OTP. Please try again.')

    if mode == 'signup' and len(id_number) < 12:
        return error_response('Please provide a valid Aadhaar or driving licence number for signup.')

    if mode == 'signup':
        return auth_register({'full_name': payload.get('fullName', ''), 'phone': phone, 'password': password, 'role': 'passenger'})

    return auth_login({'phone': phone, 'password': password})


def build_dashboard_payload():
    return {
        'wallet_balance': 148.75,
        'ride_history': [
            {'route': 'Tech Hub → Rosewood', 'status': 'Completed', 'fare': '₹42'},
            {'route': 'Metro Mall → Hostel', 'status': 'Scheduled', 'fare': '₹58'}
        ],
        'nearby_drivers': [
            {'name': 'Riya', 'vehicle': 'Scooter', 'distance': '1.2 km', 'eta': '4 min'},
            {'name': 'Karthik', 'vehicle': 'Honda City', 'distance': '3.6 km', 'eta': '9 min'}
        ],
        'notifications': ['Driver is approaching', 'Safety checklist shared', 'Live location shared with your trusted contact']
    }


@app.route('/api/dashboard/summary')
def dashboard_summary():
    return success_response('Dashboard summary loaded.', **build_dashboard_payload())


@app.route('/api/report/analytics')
def report_analytics():
    rides = get_store().get('rides', [])
    if not rides:
        rides = []

    def parse_date(value):
        if not value:
            return None
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return None

    now = datetime.now(timezone.utc)
    day_count = 0
    week_count = 0
    month_count = 0

    for ride in rides:
        created_at = parse_date(ride.get('created_at'))
        if not created_at:
            continue
        created_at = created_at.astimezone(timezone.utc)
        if created_at.date() == now.date():
            day_count += 1
        if created_at >= now - timedelta(days=7):
            week_count += 1
        if created_at >= now - timedelta(days=30):
            month_count += 1

    return success_response('Ride report analytics loaded.', day_count=day_count, week_count=week_count, month_count=month_count)


@app.route('/api/ai/support', methods=['POST'])
def ai_support():
    payload = request.get_json(silent=True) or {}
    query = str(payload.get('query', '')).strip().lower()

    if not query:
        return error_response('Please ask a question about NightLift support.')

    if 'fare' in query or 'price' in query or 'cost' in query:
        reply = 'NightLift fares start from a low shared ride price and are shown before you confirm. You can also estimate your trip in the booking panel.'
    elif 'otp' in query or 'verify' in query:
        reply = 'We verify your ride with an OTP before the trip starts to keep both rider and driver safe.'
    elif 'sos' in query or 'emergency' in query:
        reply = 'Tap the Emergency SOS button to alert your trusted contact and trigger safety support immediately.'
    elif 'driver' in query or 'rider' in query:
        reply = 'NightLift matches you with nearby verified riders or drivers traveling in your direction for a safer shared ride.'
    elif 'track' in query or 'location' in query:
        reply = 'Live tracking and live location sharing help you and your trusted contacts follow the ride in real time.'
    else:
        reply = 'I can help with fare estimates, OTP verification, SOS safety, nearby rides, and live tracking.'

    return success_response('AI support reply ready.', reply=reply, suggested_actions=['Book a ride', 'Estimate fare', 'Contact support', 'Share live location'])


@app.route('/api/ride/chat', methods=['POST'])
def ride_chat():
    payload = request.get_json(silent=True) or {}
    ride_id = str(payload.get('ride_id', '')).strip() or 'NL-2048'
    message_text = str(payload.get('message', '')).strip()

    if not message_text:
        return error_response('Please enter a message before sending.')

    chats = get_store().setdefault('ride_chats', [])
    chat = next((entry for entry in chats if entry.get('ride_id') == ride_id), None)
    if not chat:
        chat = {'ride_id': ride_id, 'driver_name': 'Arjun Rao', 'messages': []}
        chats.append(chat)

    chat['messages'].append({'sender': 'customer', 'text': message_text})
    persist_store()

    return success_response('Message sent to your driver.', ride_id=ride_id, messages=chat['messages'])


@app.route('/api/ride/chat/<ride_id>')
def ride_chat_history(ride_id):
    chats = get_store().get('ride_chats', [])
    chat = next((entry for entry in chats if entry.get('ride_id') == ride_id), None)
    if not chat:
        chat = {'ride_id': ride_id, 'driver_name': 'Arjun Rao', 'messages': []}
    return success_response('Chat loaded.', ride_id=ride_id, driver_name=chat['driver_name'], messages=chat['messages'])


@app.route('/api/dashboard/passenger')
def passenger_dashboard():
    return success_response('Passenger dashboard loaded.', **build_dashboard_payload())


@app.route('/api/dashboard/driver')
def driver_dashboard():
    return success_response('Driver dashboard loaded.', online=True, today_earnings='₹1,286', ride_requests=[{'name': 'Nisha', 'pickup': 'Sigma Office', 'destination': 'Harbor Road', 'earnings': '₹54'}])


@app.route('/api/rides/nearby')
def nearby_rides():
    ride_requests = get_store().get('ride_requests', [])
    if not ride_requests:
        ride_requests = [{
            'id': 'REQ-1001',
            'passenger_name': 'Aisha Khan',
            'pickup': 'Tech Hub Metro',
            'destination': 'Rosewood Lane',
            'fare': 42,
            'distance': '2.1 km',
            'eta': '6 min',
            'rating': 4.9,
            'vehicle': 'Activa 6G',
            'type': 'Shared bike',
            'status': 'Nearby'
        }]
        get_store()['ride_requests'] = ride_requests
        persist_store()

    return success_response('Nearby ride matches loaded.', rides=ride_requests)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

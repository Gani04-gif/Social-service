const statusBox = document.getElementById('status');
const rideForm = document.getElementById('ride-form');
const estimateBtn = document.getElementById('estimate-btn');
const verifyBtn = document.getElementById('verify-btn');
const fareValue = document.getElementById('fare-value');
const etaValue = document.getElementById('eta-value');
const driverName = document.getElementById('driver-name');
const otpInput = document.getElementById('otp-input');
const pickupInput = document.getElementById('pickup');
const destinationInput = document.getElementById('destination');
const mapIframe = document.getElementById('map-iframe');
const phoneInput = document.getElementById('phone-number');
const aadhaarInput = document.getElementById('aadhaar-number');
const authForm = document.getElementById('auth-form');
const authStatus = document.getElementById('auth-status');
const authPhoneInput = document.getElementById('auth-phone');
const authPasswordInput = document.getElementById('auth-password');
const authIdInput = document.getElementById('auth-id');
const authOtpInput = document.getElementById('auth-otp');
const sendAuthOtpBtn = document.getElementById('send-auth-otp');
const authTabs = Array.from(document.querySelectorAll('.auth-tab'));
const fullNameInput = document.getElementById('full-name');
let activeMode = 'login';
const customerOtpInput = document.getElementById('customer-otp');
const sendOtpBtn = document.getElementById('send-otp-btn');
const verifyCustomerBtn = document.getElementById('verify-customer-btn');
const trackingBtn = document.getElementById('tracking-btn');
const sosBtn = document.getElementById('sos-btn');
const reportBtn = document.getElementById('report-btn');
const historyBtn = document.getElementById('history-btn');
const customerStatus = document.getElementById('customer-status');
const verificationState = document.getElementById('verification-state');
const trackingState = document.getElementById('tracking-state');
const sosState = document.getElementById('sos-state');
const historyState = document.getElementById('history-state');
const historyList = document.getElementById('history-list');
const nearbyRidesList = document.getElementById('nearby-rides-list');
const chatMessages = document.getElementById('chat-messages');
const mobileMenuToggle = document.querySelector('.mobile-menu-toggle');
const navLinks = document.getElementById('nav-links');
const aiSupportForm = document.getElementById('ai-support-form');
const aiQueryInput = document.getElementById('ai-query');
const aiChatBox = document.getElementById('ai-chat-box');
const dashboardAiForm = document.getElementById('dashboard-ai-form');
const dashboardAiQueryInput = document.getElementById('dashboard-ai-query');
const dashboardAiChatBox = document.getElementById('dashboard-ai-chat-box');
const dayCountEl = document.getElementById('day-count');
const weekCountEl = document.getElementById('week-count');
const monthCountEl = document.getElementById('month-count');
const reportStatusEl = document.getElementById('report-status');
const chatForm = document.getElementById('chat-form');
const chatMessageInput = document.getElementById('chat-message');
const registerForm = document.getElementById('register-form');
const customerLoginForm = document.getElementById('customer-login-form');
const customerLoginStatus = document.getElementById('customer-login-status');
const customerFullNameInput = document.getElementById('customer-full-name');
const customerPhoneInput = document.getElementById('customer-phone');
const customerEmailInput = document.getElementById('customer-email');
const customerPasswordInput = document.getElementById('customer-password');
const customerCityInput = document.getElementById('customer-city');
const customerEmergencyInput = document.getElementById('customer-emergency');
const registerStatus = document.getElementById('register-status');
const registerNameInput = document.getElementById('register-full-name');
const registerPhoneInput = document.getElementById('register-phone');
const registerPasswordInput = document.getElementById('register-password');
const registerIdInput = document.getElementById('register-id');

function updateMap() {
  const pickup = pickupInput.value.trim() || 'Tech Hub Metro';
  const destination = destinationInput.value.trim() || 'Rosewood Lane';
  const query = `${pickup} to ${destination}`;
  mapIframe.src = `https://www.google.com/maps?q=${encodeURIComponent(query)}&z=13&output=embed`;
}

async function setStatus(message) { statusBox.textContent = message; }
function setCustomerStatus(message) { customerStatus.textContent = message; }
function setAuthStatus(message) { authStatus.textContent = message; }
function activateTab(mode) { activeMode = mode; authTabs.forEach((tab) => tab.classList.toggle('active', tab.dataset.mode === mode)); }
async function postJson(url, payload) { const response = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }); return response.json(); }
async function loadNearbyRides() {
  if (!nearbyRidesList) return;
  try {
    const data = await fetch('/api/rides/nearby').then((response) => response.json());
    if (data.success) {
      nearbyRidesList.innerHTML = data.rides.map((ride) => `
        <div class="history-item">
          <strong>${ride.passenger_name || 'Passenger'} • ${ride.pickup} → ${ride.destination}</strong>
          <span>${ride.type} • ${ride.distance} • ${ride.eta} • ₹${ride.fare} • ${ride.status}</span>
        </div>
      `).join('');
    }
  } catch (error) {
    nearbyRidesList.innerHTML = '<div class="history-item"><strong>Ride discovery unavailable</strong><span>Retry in a moment to refresh nearby options.</span></div>';
  }
}

async function loadChatMessages() {
  if (!chatMessages) return;
  try {
    const data = await fetch('/api/ride/chat/NL-2048').then((response) => response.json());
    if (data.success) {
      chatMessages.innerHTML = data.messages.map((message) => `
        <div class="chat-bubble ${message.sender === 'customer' ? 'customer' : 'driver'}">
          <strong>${message.sender === 'customer' ? 'You' : data.driver_name}</strong>
          <span>${message.text}</span>
        </div>
      `).join('');
    }
  } catch (error) {
    chatMessages.innerHTML = '<div class="history-item"><strong>Chat unavailable</strong><span>Retry in a moment to refresh messages.</span></div>';
  }
}

if (pickupInput && destinationInput) { pickupInput.addEventListener('input', updateMap); destinationInput.addEventListener('input', updateMap); }
authTabs.forEach((tab) => tab.addEventListener('click', () => activateTab(tab.dataset.mode)));
activateTab(activeMode);

if (authForm) {
  authForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const payload = {
        mode: activeMode,
        fullName: fullNameInput.value.trim(),
        phone: authPhoneInput.value.trim(),
        password: authPasswordInput.value.trim(),
        idNumber: authIdInput.value.trim(),
        otp: authOtpInput.value.trim()
      };
      const data = await postJson(activeMode === 'signup' ? '/api/auth/register' : '/api/auth/login', activeMode === 'signup' ? { full_name: payload.fullName, phone: payload.phone, password: payload.password, role: 'passenger' } : { phone: payload.phone, password: payload.password });
      setAuthStatus(data.message || 'Authentication completed.');
      if (data.success) {
        window.location.href = '/dashboard';
      }
    } catch (error) {
      setAuthStatus('Authentication failed.');
    }
  });
}

if (registerForm) {
  registerForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const data = await postJson('/api/auth/register', {
        full_name: registerNameInput.value.trim(),
        phone: registerPhoneInput.value.trim(),
        password: registerPasswordInput.value.trim(),
        role: 'passenger'
      });
      if (registerStatus) {
        registerStatus.textContent = data.message || 'Account created.';
      }
      if (data.success) {
        window.location.href = '/dashboard';
      }
    } catch (error) {
      if (registerStatus) {
        registerStatus.textContent = 'Registration failed. Please try again.';
      }
    }
  });
}

if (customerLoginForm) {
  customerLoginForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const data = await postJson('/api/customer/login-details', {
        full_name: customerFullNameInput.value.trim(),
        phone: customerPhoneInput.value.trim(),
        email: customerEmailInput.value.trim(),
        password: customerPasswordInput.value.trim(),
        city: customerCityInput.value.trim(),
        emergency_contact: customerEmergencyInput.value.trim()
      });
      if (customerLoginStatus) {
        customerLoginStatus.textContent = data.message || 'Customer details saved.';
      }
      if (data.success) {
        window.location.href = '/dashboard';
      }
    } catch (error) {
      if (customerLoginStatus) {
        customerLoginStatus.textContent = 'Unable to save customer details.';
      }
    }
  });
}

if (sendAuthOtpBtn) {
  sendAuthOtpBtn.addEventListener('click', async () => {
    try {
      const data = await postJson('/api/auth/send-otp', { phone: authPhoneInput.value.trim() });
      setAuthStatus(data.message);
    } catch (error) {
      setAuthStatus('OTP could not be sent.');
    }
  });
}

if (rideForm) {
  rideForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const pickup = pickupInput.value.trim();
    const destination = destinationInput.value.trim();
    try {
      const response = await fetch('/api/ride/request', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ pickup, destination }) });
      const data = await response.json();
      if (data.success) {
        fareValue.textContent = `₹${data.fare}`;
        etaValue.textContent = `${data.eta_minutes} min`;
        driverName.textContent = data.driver_name;
        setStatus(`${data.message} Ride ID ${data.ride_id}. OTP: ${data.otp}`);
      } else {
        setStatus('Unable to create ride request.');
      }
    } catch (error) {
      setStatus('Network error. Please try again.');
    }
  });
}

if (estimateBtn) {
  estimateBtn.addEventListener('click', async () => {
    const pickup = pickupInput.value.trim();
    const destination = destinationInput.value.trim();
    try {
      const response = await fetch(`/api/estimate?origin=${encodeURIComponent(pickup)}&destination=${encodeURIComponent(destination)}`);
      const data = await response.json();
      fareValue.textContent = `₹${data.estimated_fare}`;
      etaValue.textContent = `${data.eta_minutes} min`;
      setStatus(`${data.origin} → ${data.destination} • Approx. fare ${data.currency} ${data.estimated_fare}`);
    } catch (error) {
      setStatus('Fare estimate failed.');
    }
  });
}

if (mobileMenuToggle && navLinks) {
  mobileMenuToggle.addEventListener('click', () => {
    navLinks.classList.toggle('open');
  });

  navLinks.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => navLinks.classList.remove('open'));
  });
}

async function appendAiReply(chatBox, message, isUser = false) {
  const bubble = document.createElement('div');
  bubble.className = `chat-bubble ${isUser ? 'customer' : 'driver'}`;
  bubble.innerHTML = `<strong>${isUser ? 'You' : 'NightLift AI'}</strong><span>${message}</span>`;
  chatBox.appendChild(bubble);
  chatBox.scrollTop = chatBox.scrollHeight;
}

if (aiSupportForm && aiQueryInput && aiChatBox) {
  aiSupportForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const query = aiQueryInput.value.trim();
    if (!query) return;
    appendAiReply(aiChatBox, query, true);
    try {
      const data = await postJson('/api/ai/support', { query });
      appendAiReply(aiChatBox, data.reply || 'I can help with that.');
    } catch (error) {
      appendAiReply(aiChatBox, 'I am offline for a moment. Please try again shortly.');
    }
    aiQueryInput.value = '';
  });
}

if (dashboardAiForm && dashboardAiQueryInput && dashboardAiChatBox) {
  dashboardAiForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const query = dashboardAiQueryInput.value.trim();
    if (!query) return;
    appendAiReply(dashboardAiChatBox, query, true);
    try {
      const data = await postJson('/api/ai/support', { query });
      appendAiReply(dashboardAiChatBox, data.reply || 'I can help with that.');
    } catch (error) {
      appendAiReply(dashboardAiChatBox, 'I am offline for a moment. Please try again shortly.');
    }
    dashboardAiQueryInput.value = '';
  });
}

async function loadReportAnalytics() {
  if (!dayCountEl || !weekCountEl || !monthCountEl || !reportStatusEl) return;
  try {
    const data = await fetch('/api/report/analytics').then((response) => response.json());
    if (data.success) {
      dayCountEl.textContent = data.day_count;
      weekCountEl.textContent = data.week_count;
      monthCountEl.textContent = data.month_count;
      reportStatusEl.textContent = `NightLift has recorded ${data.month_count} rides in the last 30 days, with ${data.week_count} in the past week and ${data.day_count} today.`;
    } else {
      reportStatusEl.textContent = data.message || 'Reports are unavailable right now.';
    }
  } catch (error) {
    reportStatusEl.textContent = 'Unable to load the latest ride report.';
  }
}

if (mapIframe) { updateMap(); }
if (nearbyRidesList) { loadNearbyRides(); }
if (chatMessages) { loadChatMessages(); }
if (dayCountEl || weekCountEl || monthCountEl) { loadReportAnalytics(); }

if (chatForm) {
  chatForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const message = chatMessageInput.value.trim();
    if (!message) return;
    try {
      const data = await postJson('/api/ride/chat', { ride_id: 'NL-2048', message });
      if (data.success) {
        chatMessageInput.value = '';
        loadChatMessages();
      }
    } catch (error) {
      chatMessages.innerHTML = '<div class="history-item"><strong>Message not sent</strong><span>Please try again in a moment.</span></div>';
    }
  });
}

if (sendOtpBtn) {
  sendOtpBtn.addEventListener('click', async () => {
    try {
      const data = await postJson('/api/customer/send-otp', { phone: phoneInput.value.trim() });
      setCustomerStatus(data.message);
    } catch (error) {
      setCustomerStatus('OTP sending failed.');
    }
  });
}

if (verifyCustomerBtn) {
  verifyCustomerBtn.addEventListener('click', async () => {
    try {
      const data = await postJson('/api/customer/verify', { phone: phoneInput.value.trim(), aadhaar: aadhaarInput.value.trim(), otp: customerOtpInput.value.trim() });
      if (data.success) {
        verificationState.textContent = 'Verified';
        setCustomerStatus(data.message);
      } else {
        setCustomerStatus(data.message);
      }
    } catch (error) {
      setCustomerStatus('Aadhaar verification failed.');
    }
  });
}

if (trackingBtn) {
  trackingBtn.addEventListener('click', async () => {
    try {
      const data = await postJson('/api/customer/tracking', {});
      trackingState.textContent = 'On';
      setCustomerStatus(data.message);
    } catch (error) {
      setCustomerStatus('Live tracking could not be enabled.');
    }
  });
}

if (sosBtn) {
  sosBtn.addEventListener('click', async () => {
    try {
      const data = await postJson('/api/customer/sos', {});
      sosState.textContent = 'Alerted';
      setCustomerStatus(data.message);
    } catch (error) {
      setCustomerStatus('SOS failed.');
    }
  });
}

if (reportBtn) {
  reportBtn.addEventListener('click', async () => {
    try {
      const data = await postJson('/api/customer/report', { phone: phoneInput.value.trim() });
      setCustomerStatus(data.message);
    } catch (error) {
      setCustomerStatus('Reporting failed.');
    }
  });
}

if (historyBtn) {
  historyBtn.addEventListener('click', async () => {
    try {
      const data = await postJson('/api/customer/history', { phone: phoneInput.value.trim() });
      historyState.textContent = `${data.history.length} rides logged`;
      historyList.innerHTML = data.history.map((ride) => `<div class="history-item"><strong>${ride.route}</strong><span>${ride.time} • ${ride.status}</span></div>`).join('');
      setCustomerStatus('Security ride history loaded.');
    } catch (error) {
      setCustomerStatus('Ride history could not be loaded.');
    }
  });
}

if (verifyBtn) {
  verifyBtn.addEventListener('click', async () => {
    const otp = otpInput.value.trim();
    try {
      const response = await fetch('/api/otp/verify', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ otp }) });
      const data = await response.json();
      setStatus(data.message || 'Verification completed.');
    } catch (error) {
      setStatus('Verification failed.');
    }
  });
}

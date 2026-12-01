# ✈️ Zika Airlines Reservation System (Full-Stack Web Application)

A comprehensive, enterprise-grade **Airline Reservation & Management System** built with **Python (Flask)**, **MySQL**, and **Bootstrap 5**. Designed according to **3rd Normal Form (3NF)** database standards with modular Blueprint architecture.

---

## 🌟 Key Features

### 1. Security & Authentication Gateway
- **Mandatory Login Gateway:** Protects all routes until user authentication is verified.
- **Egyptian Mobile Validation & SMS OTP:** Validates 11-digit Egyptian phone numbers (`010`, `011`, `012`, `015`) against the database and issues a 4-digit OTP verification code for login.
- **Role-Based Access Control (RBAC):** Distinct portals and permissions for **Passengers** and **Administrators**.

### 2. Flight Search & Interactive Booking
- **Dynamic Multi-Criteria Search:** Filter flights by origin airport, destination airport, and departure date using multi-table SQL `JOIN` queries.
- **Interactive Aircraft Seat Map:** Real-time cabin layout showing available, selected, and booked seats to prevent double-booking.
- **Dynamic Class Pricing:** Automatic fare calculation for **Economy** and **Business** classes (`1.5x` multiplier).
- **Digital Boarding Pass:** Instant PNR generation (`ZK-XXXXX`) with passenger, passport, and seat details.

### 3. Decoupled Cancellation & Refund Module
- **Independent Cancellations Entity:** Cancellations are recorded in a dedicated `cancellations` table separated from active bookings.
- **Automated Refund & Seat Release:** Calculates an **85% refund**, logs the cancellation reason, and automatically restores seat availability on the flight.

### 4. Admin CMS Dashboard
- Manage **Airports**, **Airlines**, and **Flights** (Add/Delete).
- Monitor all active **Bookings** and inspect the independent **Cancellations Log**.

---

## 🗄️ Database Architecture (`zika_airline_db` - 7 Normalized Tables)

| Table | Description |
| :--- | :--- |
| `users` | Stores passenger and admin accounts (`user`, `admin`) |
| `airlines` | Independent airline carriers (`airline_code`, `airline_name`, `country`) |
| `airports` | Global airports directory (`airport_code`, `airport_name`, `city`, `country`) |
| `aircrafts` | Fleet models, registration numbers, and seating capacities |
| `flights` | Scheduled flights linked via Foreign Keys to airlines, aircrafts, and airports |
| `bookings` | Confirmed passenger reservations, seat numbers, and PNR codes |
| `cancellations` | Dedicated table tracking cancelled bookings, reasons, and 85% refund amounts |

---

## 🛠️ Tech Stack

- **Backend:** Python 3.15, Flask (Blueprints Architecture), Werkzeug Security
- **Database:** MySQL (XAMPP / phpMyAdmin), `mysql-connector-python`
- **Frontend:** HTML5, CSS3 (Glassmorphism UI), Bootstrap 5 RTL, Font Awesome 6, JavaScript

---

## 🚀 Setup & Installation

1. **Database Setup:**
   - Open `http://localhost/phpmyadmin` and import the included `zika_airline_db.sql` file.
2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
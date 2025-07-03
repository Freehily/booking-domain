# booking-system

## Progress Log

---

### 03/07/2025 (Tom)

- Created `frontend/` with React
- Installed Axios and React Router
- Rendered business list to UI
- Confirmed CORS configuration for API requests (was not needed for local build, keep in mind for native deployment)
- Frontend now successfully fetches and displays data from backend

---

### 03/07/2025 (Tom)

- Added `POST /bookings` route to API
  - Validates payload
  - Prevents double-booking of time slots
  - Updates slot as `is_booked = true` upon successful booking
- Created full test suite for `POST /bookings`
  - Covers: success, already booked, and missing fields
  - Includes DB resets between test runs

- Added `GET /services?business_id=` route
- Added `GET /availability?business_id=&date=` route
- Created test coverage for both endpoints

- Built first API call to `GET /businesses` using Axios

---

### 03/07/2025 (Tom)

- Backend bootstrapped using Node.js + Express
- `db.js` file created to connect to Supabase Postgres using `pg` + `.env`
- First API route `GET /businesses` built and tested successfully
- Postman installed and working — able to hit localhost endpoints
- Testing framework added using Jest + Supertest
- Initial tests created:
  - Database connection
  - `GET /businesses` returns array of results

---

### 03/07/2025 (Tom)

**INITIAL SETUP**

- Schema created with the following tables:
  - `users` — user accounts with roles (consumer, business_owner, admin)
  - `businesses` — profiles created by business owners
  - `services` — services offered by each business
  - `availability` — time slots that businesses define
  - `bookings` — links consumers to booked services & slots

- Hosted on Supabase for development and testing
- `.env` file configured to connect backend or scripts to Supabase DB
- Supabase server: https://supabase.com/dashboard/project/ayuyipksxdajfmecamam/database/schemas

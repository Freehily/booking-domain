# booking-system


## Progress Log

### 03/07/2025 (Tom)

- Schema created with the following tables:
  - `users` — user accounts with roles (consumer, business_owner, admin)
  - `businesses` — profiles created by business owners
  - `services` — services offered by each business
  - `availability` — time slots that businesses define
  - `bookings` — links consumers to booked services & slots

- Hosted on Supabase for development and testing
- `.env` file configured to connect backend or scripts to Supabase DB

- superbase server can be found at: https://supabase.com/dashboard/project/ayuyipksxdajfmecamam/database/schemas

---

### 01/07/2025 (Tom)

- Backend bootstrapped using Node.js + Express
- `db.js` file created to connect to Supabase Postgres using `pg` + `.env`
- First API route `GET /businesses` built and tested successfully
- Postman installed and working — able to hit localhost endpoints
- Confirmed full end-to-end data flow from DB → API → client

---

### 01/07/2025 (Tom)

- Added a testing folder and structure
- Can now test the initial database connection and one of the businesses api end points.

### 01/07/2025 (Tom)

- Added first POST api call for making a booking
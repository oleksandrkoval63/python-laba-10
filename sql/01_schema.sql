CREATE TABLE IF NOT EXISTS clients (
  client_id      SERIAL PRIMARY KEY,
  company_name   VARCHAR(120) NOT NULL,
  bank_account   VARCHAR(34)  NOT NULL,
  phone          VARCHAR(20)  NOT NULL,
  contact_person VARCHAR(120) NOT NULL,
  address        VARCHAR(200) NOT NULL
);

CREATE TABLE IF NOT EXISTS cars (
  car_id     SERIAL PRIMARY KEY,
  brand      VARCHAR(20) NOT NULL CHECK (brand IN ('fiesta','focus','fusion','mondeo')),
  new_price  NUMERIC(12,2) NOT NULL CHECK (new_price > 0),
  client_id  INT NOT NULL REFERENCES clients(client_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS repairs (
  repair_id        SERIAL PRIMARY KEY,
  start_date       DATE NOT NULL,
  car_id           INT NOT NULL REFERENCES cars(car_id) ON DELETE CASCADE,
  repair_type      VARCHAR(20) NOT NULL CHECK (repair_type IN ('гарантійний','плановий','капітальний')),
  hourly_rate_uah  NUMERIC(10,2) NOT NULL CHECK (hourly_rate_uah > 0),
  discount_pct     INT NOT NULL CHECK (discount_pct BETWEEN 0 AND 10),
  hours_needed     INT NOT NULL CHECK (hours_needed > 0)
);
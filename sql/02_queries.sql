-- Q1: всі гарантійні ремонти + сортування клієнтів за алфавітом
SELECT
  r.repair_id,
  r.start_date,
  c.company_name,
  ca.brand,
  r.repair_type,
  r.hourly_rate_uah,
  r.discount_pct,
  r.hours_needed
FROM repairs r
JOIN cars ca ON ca.car_id = r.car_id
JOIN clients c ON c.client_id = ca.client_id
WHERE r.repair_type = 'гарантійний'
ORDER BY c.company_name ASC;

-- Q2: вартість ремонту та з урахуванням знижки для кожного авто
SELECT
  ca.car_id,
  c.company_name,
  ca.brand,
  (r.hourly_rate_uah * r.hours_needed) AS cost_uah,
  (r.hourly_rate_uah * r.hours_needed) * (1 - r.discount_pct/100.0) AS cost_with_discount_uah
FROM repairs r
JOIN cars ca ON ca.car_id = r.car_id
JOIN clients c ON c.client_id = ca.client_id
ORDER BY ca.car_id, r.repair_id;

-- Q3: ремонти для всіх авто заданої марки (параметр)
-- :brand -> fiesta/focus/fusion/mondeo
SELECT
  r.repair_id, r.start_date, ca.brand, c.company_name, r.repair_type, r.hours_needed
FROM repairs r
JOIN cars ca ON ca.car_id = r.car_id
JOIN clients c ON c.client_id = ca.client_id
WHERE ca.brand = :brand
ORDER BY r.start_date DESC;

-- Q4: загальна сума, яку сплатив кожен клієнт (підсумковий)
SELECT
  c.company_name,
  SUM((r.hourly_rate_uah * r.hours_needed) * (1 - r.discount_pct/100.0)) AS total_paid_uah
FROM repairs r
JOIN cars ca ON ca.car_id = r.car_id
JOIN clients c ON c.client_id = ca.client_id
GROUP BY c.company_name
ORDER BY c.company_name;

-- Q5: кількість кожного типу ремонтів для кожного клієнта (перехресний)
SELECT
  c.company_name,
  COUNT(*) FILTER (WHERE r.repair_type='гарантійний') AS warranty_cnt,
  COUNT(*) FILTER (WHERE r.repair_type='плановий')   AS planned_cnt,
  COUNT(*) FILTER (WHERE r.repair_type='капітальний') AS capital_cnt
FROM repairs r
JOIN cars ca ON ca.car_id = r.car_id
JOIN clients c ON c.client_id = ca.client_id
GROUP BY c.company_name
ORDER BY c.company_name;

-- Q6: кількість ремонтів для кожної марки авто
SELECT
  ca.brand,
  COUNT(*) AS repairs_cnt
FROM repairs r
JOIN cars ca ON ca.car_id = r.car_id
GROUP BY ca.brand
ORDER BY ca.brand;
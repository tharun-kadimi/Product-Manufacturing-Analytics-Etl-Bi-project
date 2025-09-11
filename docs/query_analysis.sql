-- Insights
-- 1. Top 5 products by production volume
SELECT product_name, total_production
FROM (
    SELECT p.product_name, SUM(f.quantity) AS total_production,
           DENSE_RANK() OVER (ORDER BY SUM(f.quantity) DESC) AS r
    FROM fact_production_orders f
    JOIN DIM_PRODUCT_FOR_MANUFACTURING p ON f.product_id = p.product_id
    GROUP BY p.product_name
) sub
WHERE r <= 5;


-- 2. Material cost vs product revenue trend (monthly)
SELECT d.year, d.month,
       SUM(f.total_cost) AS total_material_cost,
       SUM(f.quantity * p.unit_price) AS total_revenue
FROM fact_production_orders f
JOIN DIM_PRODUCT_FOR_MANUFACTURING p ON f.product_id = p.product_id
JOIN DIM_DATE_FOR_MANUFACTURING d ON f.production_date = d.DATE_VALUE
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

-- 3. Supplier performance
SELECT s.supplier_name,
       COUNT(f.order_id) AS orders_supplied,
       AVG(s.rating) AS avg_rating
FROM fact_production_orders f
JOIN DIM_RAW_MATERIALS m ON f.material_id = m.material_id
JOIN dim_supplier s ON m.supplier_id = s.supplier_id
GROUP BY s.supplier_name
ORDER BY orders_supplied DESC;

--3.b Supplier cost contribution 
select s.supplier_name,
       sum(m.cost_per_unit) as total_cost_contribution
  from dim_raw_materials m
  join dim_supplier s
on m.supplier_id = s.supplier_id
 group by s.supplier_name
 order by 2 desc;


-- 4. destination-wise revenue
SELECT dest.destination,
       SUM(f.quantity * p.unit_price) AS revenue
FROM fact_shipments sh
JOIN fact_production_orders f ON sh.order_id = f.order_id
JOIN DIM_PRODUCT_FOR_MANUFACTURING p ON sh.product_id = p.product_id
JOIN dim_destination dest ON sh.destination_id = dest.destination_id
GROUP BY dest.destination
ORDER BY revenue DESC;

-- 4-b. Shipment delays & destination-wise revenue
SELECT dest.destination,
       SUM(f.quantity * p.unit_price) AS revenue
FROM fact_shipments sh
JOIN fact_production_orders f ON sh.order_id = f.order_id
JOIN DIM_PRODUCT_FOR_MANUFACTURING p ON sh.product_id = p.product_id
JOIN dim_destination dest ON sh.destination_id = dest.destination_id
where status='Pending'
GROUP BY dest.destination
ORDER BY revenue DESC;




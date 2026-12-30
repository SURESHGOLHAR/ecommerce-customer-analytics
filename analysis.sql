SELECT delivery, count(*) AS orders, round(avg(1.0*rating),2) AS mean_rating,
       sum(CASE WHEN status='Delivered' THEN amount ELSE 0 END) AS revenue
FROM facts GROUP BY delivery ORDER BY orders DESC;

WITH purchases AS (
 SELECT customer, id, delivery, event_date,
 row_number() OVER (PARTITION BY customer ORDER BY event_date,id) AS seq
 FROM facts WHERE status='Delivered'
), first_orders AS (SELECT * FROM purchases WHERE seq=1)
SELECT a.delivery, count(*) AS customers, count(b.id) AS repeat_buyers,
 round(100.0*count(b.id)/count(*),2) AS repeat_pct
FROM first_orders a LEFT JOIN purchases b ON a.customer=b.customer AND b.seq=2
GROUP BY a.delivery ORDER BY a.delivery;

SELECT month, sum(CASE WHEN status='Delivered' THEN amount ELSE 0 END) AS revenue,
 round(100.0*sum(CASE WHEN status='Delivered' THEN 1 ELSE 0 END)/count(*),2) AS fulfilled_pct
FROM facts GROUP BY month ORDER BY month;

SELECT country, COUNT(DISTINCT customer_id) AS shoppers
FROM customers WHERE country <> 'Unknown'
GROUP BY country HAVING COUNT(*) > 2 ORDER BY shoppers DESC;

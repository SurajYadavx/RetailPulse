SELECT c.country, p.product, SUM(l.quantity) AS units
FROM customers c JOIN invoices i ON i.customer_id=c.customer_id
JOIN invoice_lines l ON i.invoice=l.invoice JOIN products p ON p.product=l.product
WHERE i.cancelled=0 AND l.quantity>0 AND p.product IN
 (SELECT product FROM invoice_lines GROUP BY product HAVING COUNT(*)>10)
GROUP BY c.country,p.product ORDER BY units DESC LIMIT 10;

-- SQLite registers a Python equivalent of MySQL DATEDIFF.
SELECT i.customer_id, DATEDIFF('2011-09-01',MAX(i.invoice_date)) AS recency,
 COUNT(DISTINCT i.invoice) AS frequency, ROUND(SUM(l.quantity*l.price),2) AS spend
FROM invoices i JOIN invoice_lines l ON i.invoice=l.invoice
WHERE i.invoice_date<'2011-09-01' AND i.cancelled=0 AND l.quantity>0 AND l.price>0
GROUP BY i.customer_id;

-- DATE and SUBSTR work in both databases.
SELECT SUBSTR(CAST(DATE(i.invoice_date) AS CHAR(10)),1,7) AS sale_month,
       UPPER(TRIM(c.country)) AS market,
       CASE WHEN SUM(l.quantity*l.price) >= 10000 THEN 'Large' ELSE 'Small' END AS volume,
       ROUND(SUM(l.quantity*l.price),2) AS sales
FROM invoices i JOIN invoice_lines l ON l.invoice=i.invoice
JOIN customers c ON c.customer_id=i.customer_id
WHERE i.cancelled=0 AND i.invoice NOT LIKE 'C%' AND l.quantity>0
AND i.customer_id IS NOT NULL AND l.price>0
GROUP BY SUBSTR(CAST(DATE(i.invoice_date) AS CHAR(10)),1,7), UPPER(TRIM(c.country));

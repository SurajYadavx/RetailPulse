INSERT INTO customers VALUES (99999999,'Example');
INSERT INTO churn_scores VALUES (99999999,0.4,'Medium','Example','Practice only');
SELECT * FROM churn_scores WHERE customer_id=99999999;
UPDATE churn_scores SET probability=0.2,risk_band='Low' WHERE customer_id=99999999;
DELETE FROM churn_scores WHERE customer_id=99999999;
DELETE FROM customers WHERE customer_id=99999999;

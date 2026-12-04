CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, country VARCHAR(100));
CREATE TABLE products (product VARCHAR(40) PRIMARY KEY, description VARCHAR(300));
CREATE TABLE invoices (
 invoice VARCHAR(40) PRIMARY KEY, customer_id INTEGER NOT NULL,
 invoice_date DATE NOT NULL, cancelled INTEGER NOT NULL,
 FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE invoice_lines (
 line_id INTEGER PRIMARY KEY, invoice VARCHAR(40), product VARCHAR(40),
 quantity INTEGER, price DECIMAL(14,4),
 FOREIGN KEY(invoice) REFERENCES invoices(invoice),
 FOREIGN KEY(product) REFERENCES products(product)
);
CREATE TABLE churn_scores (
 customer_id INTEGER PRIMARY KEY, probability REAL, risk_band VARCHAR(10),
 segment VARCHAR(80), reasons VARCHAR(500),
 FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

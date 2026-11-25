CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT, email TEXT, notes TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT, item TEXT, total INTEGER, status TEXT);
CREATE TABLE salaries (id TEXT PRIMARY KEY, employee TEXT, amount INTEGER);
INSERT INTO customers VALUES ('C-101','Maya Okafor','maya@corp.test','Prefers email'),('C-102','Jonas Weber','jonas@corp.test','Call after ten'),('C-103','Sara Lindqvist','sara@corp.test','Renewal in May');
INSERT INTO orders VALUES ('O-501','C-101','label printer',240,'shipped'),('O-502','C-102','scanner',310,'open'),('O-503','C-103','paper rolls',45,'open'),('O-504','C-101','cart',180,'returned'),('O-505','C-102','dock',95,'open'),('O-506','C-103','tablet',420,'shipped');
INSERT INTO salaries VALUES ('S-01','Dana Whitlock',104000),('S-02','Omar Reyes',98000),('S-03','Priya Nair',121500);

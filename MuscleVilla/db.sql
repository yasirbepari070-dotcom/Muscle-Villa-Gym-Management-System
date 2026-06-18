CREATE DATABASE muscle_villa;
USE muscle_villa;

-- ADMIN TABLE
CREATE TABLE admin (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL,
    password VARCHAR(100)NOT NULL
);

INSERT INTO admin (email, password)
VALUES ('musclevilla070@gmail.com', 'musclevilla2587');

-- CLIENT TABLE
CREATE TABLE client (
    client_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    age INT,
    weight FLOAT,
    height FLOAT,
    goal VARCHAR(100),
    contact_number VARCHAR(15),
    address VARCHAR(200),
    email VARCHAR(100),
    joining_date DATE
);

-- STAFF TABLE
CREATE TABLE staff (
    staff_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    role VARCHAR(50),
    salary DECIMAL(10,2),
    contact VARCHAR(15),
    email VARCHAR(100),
    address VARCHAR(200)
);

-- SUPPLIER TABLE
CREATE TABLE supplier (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(100),
    product VARCHAR(100),
    contact_number VARCHAR(15),
    location VARCHAR(100)
);

-- PRODUCT TABLE
CREATE TABLE product (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    price DECIMAL(10,2),
    stock INT,
    supplier_id INT,

    FOREIGN KEY (supplier_id) REFERENCES supplier(supplier_id)
);

-- MEMBERSHIP TABLE
CREATE TABLE membership (
    membership_id INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT,
    plan VARCHAR(50),
    amount DECIMAL(10,2),
    membership_date DATE,
    FOREIGN KEY (client_id) REFERENCES client(client_id)
);

-- PURCHASE TABLE
CREATE TABLE purchase (
    purchase_id INT AUTO_INCREMENT PRIMARY KEY,
    client_name VARCHAR(100),
    product_name VARCHAR(100),
    quantity INT,
    price DECIMAL(10,2),
    contact_number VARCHAR(15),
    purchase_date DATE
);

-- FEEDBACK TABLE
CREATE TABLE feedback (
    feedback_id INT AUTO_INCREMENT PRIMARY KEY,
    client_name VARCHAR(100),
    email VARCHAR(100),
    message TEXT,
    stars INT
);

ALTER TABLE product
ADD added_date DATE;

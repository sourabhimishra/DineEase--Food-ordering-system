# DineEase--Food-ordering-system
A Flask and MySQL based online food ordering web application with user authentication, menu browsing, and cart management.
Database (MySQL)
This project uses MySQL as the backend database to store user, menu, and order-related data.
📌 Database Name
Copy code

dineease
Tables Used
 users
Sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(100),
    contact VARCHAR(15),
    address TEXT
);
 menu
Stores food menu details.
Copy code
Sql
CREATE TABLE menu (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    category VARCHAR(50),
    type VARCHAR(20),      -- Veg / Non-Veg
    price DECIMAL(10,2),
    image_url TEXT
);

database Configuration (Flask)
Python
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'dineease'

# E-Commerce API

A RESTful API for managing users, products, and orders in an e-commerce system using **Flask**, **SQLAlchemy**, **Marshmallow**, and **MySQL**.

---

## Table of Contents

- [Project Overview](#project-overview)  
- [Features](#features)  
- [Requirements](#requirements)  
- [Setup Instructions](#setup-instructions)  
- [Database Models](#database-models)  
- [API Endpoints](#api-endpoints)  
  - [Users](#users)  
  - [Products](#products)  
  - [Orders](#orders)  
- [Testing the API](#testing-the-api)  
- [Notes](#notes)  

---

## Project Overview

This project demonstrates:

- **Database Design:** Creating relational models with one-to-many and many-to-many relationships.  
- **API Development:** Building RESTful endpoints for CRUD operations using Flask.  
- **Serialization & Validation:** Using Marshmallow to serialize data and validate input.  
- **Testing:** Ensuring functionality with Postman and MySQL Workbench.  

---

## Features

- Users can be created, updated, retrieved, and deleted.  
- Products can be managed with full CRUD operations.  
- Orders link users to multiple products with many-to-many relationships.  
- Association table prevents duplicate products in an order.  
- Robust error handling with JSON responses for invalid input or database errors.  

---

## Requirements

- Python 3.9+  
- MySQL 8+  
- Dependencies (install in virtual environment):

```bash
pip install Flask Flask-SQLAlchemy Flask-Marshmallow marshmallow-sqlalchemy mysql-connector-python


---

## Setup Instructions
1. Clone the repository 
    git clone https://github.com/kwinsacowski/ecommerce_api_1_19_26
    cd ecommerce_api

2. Set up a virtual enivironment
    python3 -m venv venv

3. Activate the virtual environment
    venv\Scripts\activate

4. Install dependencies
    pip install -r requirements.txt

5. Set up the MSQL database
    Open MySQL Workbench
    Create database:
        CREATE DATABASE ecommerce_api;

6. Configure the Flask app
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:<YOUR_PASSWORD>@localhost/ecommerce_api'

7. Run the app
    python app.py

---

Database Models

User
    Column	Type	Constraints
    id	Integer	Primary key, auto-increment
    name	String	Not null
    address	String	Not null
    email	String	Unique, not null

    Relationships: One user → many orders

Product
    Column	Type	Constraints
    id	Integer	Primary key, auto-increment
    name	String	Not null
    price	Float	Not null

    Relationships: Many products ↔ many orders

Order
    Column	Type	Constraints
    id	Integer	Primary key, auto-increment
    order_date	DateTime	Not null
    user_id	Integer	Foreign key → users.id

    Relationships:
        Belongs to a User
        Has many Products via association table

Order_Product (Association Table)
    Column	Type	Constraints
    order_id	Integer	Foreign key → orders.id, part of composite PK
    product_id	Integer	Foreign key → products.id, part of composite PK
***Composite primary key ensures no duplicate products in the same order.***

---

API Endpoints ****All tested

Users
    Method	Endpoint	Description
    GET	/users	Retrieve all users
    GET	/users/<id>	Retrieve a user by ID
    POST	/users	Create a new user
    PUT	/users/<id>	Update a user by ID
    DELETE	/users/<id>	Delete a user by ID

Products
    Method	Endpoint	Description
    GET	/products	Retrieve all products
    GET	/products/<id>	Retrieve a product by ID
    POST	/products	Create a new product
    PUT	/products/<id>	Update a product by ID
    DELETE	/products/<id>	Delete a product by ID

Orders
    Method	Endpoint	Description
    POST	/orders	Create a new order (user_id + product_ids)
    PUT	/orders/<order_id>/add_product/<product_id>	Add a product to an order (no duplicates)
    DELETE	/orders/<order_id>/remove_product/<product_id>	Remove a product from an order
    GET	/orders/user/<user_id>	Get all orders for a user
    GET	/orders/<order_id>/products	Get all products in an order

---

Testing the API

Postman: Send requests to http://127.0.0.1:5000/.

Workflow:
Create Users → note IDs
Create Products → note IDs
Create Orders with user ID and product IDs
Test adding/removing products from orders
Retrieve orders by user and order details
Update and delete users/products to verify DB integrity

Expected Responses:
200 → success
201 → resource created
204 → resource deleted
400 → invalid input
404 → resource not found
500 → server/database error

---

Notes

All CRUD operations use try/except with rollback on errors.
Marshmallow schemas handle serialization and validation.
Order creation automatically sets order_date if not provided.
Many-to-many relationships prevent duplicate products in an order.


---

Author

Kayla Salmon
Module Project: RESTful API with Flask, SQLAlchemy, Marshmallow, and MySQL
# E-Commerce API

A RESTful API built with Flask, SQLAlchemy, Marshmallow, and MySQL for managing users, orders, and products.

## Features

- Create, retrieve, update, and delete users
- Create, retrieve, update, and delete products
- Create orders
- Add products to orders
- Remove products from orders
- View all orders for a user
- View all products in an order

## Technologies Used

- Flask
- Flask-SQLAlchemy
- Flask-Marshmallow
- SQLAlchemy
- Marshmallow
- MySQL
- Python

## API Endpoints

User Endpoints

GET /users: Retrieve all users

GET /users/<id>: Retrieve a user by ID

POST /users: Create a new user

PUT /users/<id>: Update a user by ID

DELETE /users/<id>: Delete a user by ID



Product Endpoints

GET /products: Retrieve all products

GET /products/<id>: Retrieve a product by ID

POST /products: Create a new product

PUT /products/<id>: Update a product by ID

DELETE /products/<id>: Delete a product by ID



Order Endpoints

POST /orders: Create a new order (requires user ID and order date)

PUT /orders/<order_id>/add_product/<product_id>: Add a product to an order (prevent duplicates)

DELETE /orders/<order_id>/remove_product/<product_id>: Remove a product from an order

GET /orders/user/<user_id>: Get all orders for a user

GET /orders/<order_id>/products: Get all products for an order

## Validation

- User name is required and must be between 1 and 50 characters.
- Address is required and must be between 1 and 100 characters.
- Email must be a valid email address.
- Product name is required and must be between 1 and 50 characters.
- Product price must be greater than or equal to 0.
- Order date is required.
- User ID is required when creating an order.
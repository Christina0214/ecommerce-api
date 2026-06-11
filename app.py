from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column
from sqlalchemy import ForeignKey, Table, Column, String, select, DateTime, Float
from marshmallow import ValidationError, fields, validate
from typing import List
from datetime import datetime

#Initialize Flask app
app = Flask(__name__)

#MySQL database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:password@localhost/ecommerce_api'

#Creating our Base Model
class Base(DeclarativeBase):
    pass

#Initialize SQLAlchemy and Marshmallow
db = SQLAlchemy(model_class=Base)
db.init_app(app)
ma = Marshmallow(app)

#Association table
order_product = Table(
    "order_product",
    Base.metadata,
    Column("order_id", ForeignKey("orders.id"), primary_key=True),
    Column("product_id", ForeignKey("products.id"), primary_key=True)
)

#Create a User table
class User(Base):
    __tablename__= "users"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    address: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(200), unique=True)
    
    #One-to-Many: User -> List of Order objects
    orders: Mapped[List["Order"]] = relationship(back_populates="customer", cascade="all, delete-orphan")
    
#Create an Order table    
class Order(Base):
    __tablename__= "orders"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    order_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    
    #Many-to-One: Order -> User
    customer: Mapped["User"] = relationship(back_populates="orders")
    #Many-to-Many: Order <-> Product
    products: Mapped[List["Product"]] = relationship(secondary=order_product, back_populates="orders")

#Create a Product table    
class Product(Base):
    __tablename__= "products"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    product_name: Mapped[str] = mapped_column(String(50))
    price: Mapped[float] = mapped_column(Float)
    
    #Many-to-Many: Product <-> Order
    orders: Mapped[List["Order"]] = relationship(secondary=order_product, back_populates="products")
    
#User Schema
class UserSchema(ma.SQLAlchemyAutoSchema):
    name = fields.String(
        required=True,
        validate=validate.Length(min=1, max=50)
    )

    address = fields.String(
        required=True,
        validate=validate.Length(min=1, max=100)
    )

    email = fields.Email(
        required=True
    )
    
    class Meta:
        model = User
        
#Order Schema
class OrderSchema(ma.SQLAlchemyAutoSchema):
    order_date = fields.DateTime(required=True)
    
    class Meta:
        model = Order
        include_fk = True
        
#Product Schema
class ProductSchema(ma.SQLAlchemyAutoSchema):
    product_name = fields.String(
        required=True,
        validate=validate.Length(min=1, max=50)
    )

    price = fields.Float(
        required=True,
        validate=validate.Range(min=0)
    )
    
    class Meta:
        model = Product

#Initialize Schemas
user_schema = UserSchema()
users_schema = UserSchema(many=True)
order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)

#User Endpoints
#Create a new user
@app.route('/users', methods=['POST'])
def create_user():
    try:
        user_data = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    new_user = User(name=user_data['name'], address=user_data['address'], email=user_data['email'])
    db.session.add(new_user)
    db.session.commit()
    
    return user_schema.jsonify(new_user), 201

#Retrieve all users
@app.route('/users', methods=['GET'])
def get_users():
    query = select(User)
    users = db.session.execute(query).scalars().all()
    
    return users_schema.jsonify(users), 200

#Retrieve a user by ID
@app.route('/users/<int:id>', methods=['GET'])
def get_user(id):
    user = db.session.get(User, id)
    
    if not user:
        return jsonify({"message": "Invalid user id"}), 400
    
    return user_schema.jsonify(user), 200

#Update a user by ID
@app.route('/users/<int:id>', methods=['PUT'])
def update_user(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message": "Invalid user id"}), 400
    
    try:
        user_data = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    user.name = user_data['name']
    user.address = user_data['address']
    user.email = user_data['email']

    db.session.commit()
    return user_schema.jsonify(user), 200

#Delete a user by ID
@app.route('/users/<int:id>', methods=['DELETE'])
def delete_user(id):
    user = db.session.get(User, id)

    if not user:
        return jsonify({"message": "Invalid user id"}), 400
    
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": f"succefully deleted user {id}"}), 200

#Product Endpoints
#Create a new product
@app.route('/products', methods=['POST'])
def create_product():
    try:
        product_data = product_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    new_product = Product(product_name=product_data['product_name'], price=product_data['price'])
    db.session.add(new_product)
    db.session.commit()
    
    return product_schema.jsonify(new_product), 201

#Retrieve all products
@app.route('/products', methods=['GET'])
def get_products():
    query = select(Product)
    products = db.session.execute(query).scalars().all()
    
    return products_schema.jsonify(products), 200

#Retrieve a product by ID
@app.route('/products/<int:id>', methods=['GET'])
def get_product(id):
    product = db.session.get(Product, id)
    
    if not product:
        return jsonify({"message": "Invalid product id"}), 400
    
    return product_schema.jsonify(product), 200

#Update a product by ID
@app.route('/products/<int:id>', methods=['PUT'])
def update_product(id):
    product = db.session.get(Product, id)
    
    if not product:
        return jsonify({"message": "Invalid user id"}), 400
    
    try:
        product_data = product_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    product.product_name = product_data['product_name']
    product.price = product_data['price']
    
    db.session.commit()
    return product_schema.jsonify(product), 200

#Delete a product by ID
@app.route('/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    product = db.session.get(Product, id)
    
    if not product:
        return jsonify({"message": "Invalid product id"}), 400

    db.session.delete(product)
    db.session.commit()
    return jsonify({"message": f"Successfully deleted product {id}"}), 200
    
#Order Endpoints
#Create a new order
@app.route('/orders', methods=['POST'])
def create_order():
    try:
        order_data = order_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    user = db.session.get(User, order_data['user_id'])
    
    if not user:
        return jsonify({"message": "Invalid user id"}), 400
    
    new_order = Order(order_date=order_data['order_date'], user_id=order_data['user_id'])
    
    db.session.add(new_order)
    db.session.commit()
    
    return order_schema.jsonify(new_order), 201

#Get all orders
@app.route('/orders', methods=['GET'])
def get_all_orders():
    query = select(Order)
    orders = db.session.execute(query).scalars().all()
    
    return orders_schema.jsonify(orders), 200

#Add a product to an order    
@app.route('/orders/<int:order_id>/add_product/<int:product_id>', methods=['PUT'])
def add_product(order_id, product_id):
    order = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)
    
    if not order:
        return jsonify({"message": "Invalid order id"}), 400
    
    if not product:
        return jsonify({"message": "Invalid product id"}), 400
    
    #Prevent duplicates
    if product in order.products:
        return jsonify({"message": "Product already in order!"}), 400
    
    order.products.append(product)
    db.session.commit()
        
    return jsonify({"message": f"Product {product.product_name} added to order {order.id}!"}), 200

#Remove a product from an order
@app.route('/orders/<int:order_id>/remove_product/<int:product_id>', methods=['DELETE'])
def remove_product(order_id, product_id):
    order = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)
    
    if not order:
        return jsonify({"message": "Invalid order id"}), 400
    
    if not product:
        return jsonify({"message": "Invalid product id"}), 400
    
    if product not in order.products:
        return jsonify({"message": "Product not in order"}), 400
    
    order.products.remove(product)
    db.session.commit()
    return jsonify({"message": f"Successfully removed product {product.product_name} from order {order.id}"}), 200

#Get all orders from a user
@app.route('/orders/user/<int:user_id>', methods=['GET'])
def get_orders(user_id):
    user = db.session.get(User, user_id)
    
    if not user:
        return jsonify({"message": "Invalid user id"}), 400
    
    return orders_schema.jsonify(user.orders), 200

#Get all products for an order
@app.route('/orders/<int:order_id>/products', methods=['GET'])
def show_products(order_id):
    order = db.session.get(Order, order_id)
    
    if not order:
        return jsonify({"message": "Invalid order id"}), 400

    return products_schema.jsonify(order.products), 200

if __name__ == "__main__":
    
    with app.app_context():
        #db.drop_all()
        db.create_all()
    print(app.url_map)    
    app.run(debug=True)
    
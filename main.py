from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from datetime import datetime

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:Jalicegp7%21@localhost/ecommerce_api'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
ma = Marshmallow(app)

order_product = db.Table(
    'order_product',
    db.Column('order_id', db.Integer, db.ForeignKey('orders.id'), primary_key=True),
    db.Column('product_id', db.Integer, db.ForeignKey('products.id'), primary_key=True)
)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, autoincrement=True, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)

    orders = db.relationship('Order', back_populates='user', cascade='all, delete-orphan')

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, autoincrement=True, primary_key=True)
    order_date = db.Column(db.DateTime, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    user = db.relationship('User', back_populates='orders')
    products = db.relationship('Product', secondary=order_product, back_populates='orders' )

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, autoincrement=True, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)

    orders = db.relationship('Order', secondary=order_product, back_populates='products')

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        include_relationships = True

class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order
        include_fk = True
        include_relationships = True

class ProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product
        include_relationships = True

with app.app_context():
    db.create_all()

#CRUD endpoints for User, Order, and Product would go here

@app.route('/users', methods=['GET'])
def get_users():
    try:
        users = User.query.all()
        user_schema = UserSchema(many=True)
        return user_schema.jsonify(users)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        user_schema = UserSchema()
        return user_schema.jsonify(user)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/users', methods=['POST'])
def create_user():
    try:
        data = request.get_json()
        if not all(key in data for key in ('name', 'address', 'email')):
            return jsonify({'error': 'Missing required fields'}), 400
    
        new_user = User(
            name=data['name'],
            address=data['address'],
            email=data['email']
        )
        db.session.add(new_user)
        db.session.commit()

        user_schema = UserSchema()
        return user_schema.jsonify(new_user), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    try:
        user = User.query.get_or_404(user_id)

        data = request.get_json()
        user.name = data.get('name', user.name)
        user.address = data.get('address', user.address)
        user.email = data.get('email', user.email)

        db.session.commit()

        user_schema = UserSchema()
        return user_schema.jsonify(user)
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        user = User.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    
@app.route('/products', methods=['GET'])
def get_products():
    try:
        products = Product.query.all()
        product_schema = ProductSchema(many=True)
        return product_schema.jsonify(products)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        product_schema = ProductSchema()
        return product_schema.jsonify(product)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/products', methods=['POST'])
def create_product():
    try:
        data = request.get_json()
        if not all(key in data for key in ('name', 'price')):
            return jsonify({'error': 'Missing required fields'}), 400
    
        new_product = Product(
            name=data['name'],
            price=data['price']
        )
        db.session.add(new_product)
        db.session.commit()

        product_schema = ProductSchema()
        return product_schema.jsonify(new_product), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
    
@app.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)

        data = request.get_json()
        product.name = data.get('name', product.name)
        product.price = data.get('price', product.price)

        db.session.commit()

        product_schema = ProductSchema()
        return product_schema.jsonify(product)
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
    
@app.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        db.session.delete(product)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/orders', methods=['POST'])
def create_order():
    try:
        data = request.get_json()
        if not all(key in data for key in ('user_id', 'product_ids')):
            return jsonify({'error': 'Missing required fields'}), 400

        user = User.query.get_or_404(data['user_id'])
        products = Product.query.filter(Product.id.in_(data['product_ids'])).all()

        new_order = Order(user=user, products=products, order_date=datetime.now())
        db.session.add(new_order)
        db.session.commit()

        order_schema = OrderSchema()
        return order_schema.jsonify(new_order), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/orders/<int:order_id>/add_product/<int:product_id>', methods=['PUT'])
def add_product_to_order(order_id, product_id):
    try:
        order = Order.query.get_or_404(order_id)
        product = Product.query.get_or_404(product_id)

        if product not in order.products:
            order.products.append(product)
            db.session.commit()

        order_schema = OrderSchema()
        return order_schema.jsonify(order)
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
    
@app.route('/orders/<int:order_id>/remove_product/<int:product_id>', methods=['DELETE'])
def remove_product_from_order(order_id, product_id):
    try:
        order = Order.query.get_or_404(order_id)
        product = Product.query.get_or_404(product_id)

        if product in order.products:
            order.products.remove(product)
            db.session.commit()

        order_schema = OrderSchema()
        return order_schema.jsonify(order)
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/orders/user/<int:user_id>', methods=['GET'])
def get_orders_by_user(user_id):
    try:
        orders = Order.query.filter_by(user_id=user_id).all()
        orders_schema = OrderSchema(many=True)
        return orders_schema.jsonify(orders)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/orders/<int:order_id>/products', methods=['GET'])
def get_order(order_id):
    try:
        order = Order.query.get_or_404(order_id)
        order_schema = OrderSchema()
        return order_schema.jsonify(order)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
if __name__ == '__main__':
    app.run(debug=True)
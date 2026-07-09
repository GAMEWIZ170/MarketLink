from flask import Flask, render_template, request, redirect, url_for
from flask import session, flash
from flask_migrate import Migrate
from models import db, User, Product
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Allow up to 16MB
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'your_secret_key'

db.init_app(app)
migrate = Migrate(app, db)

@app.route('/')
@app.route('/home')
def home():
    all_products = Product.query.all()
    user = None
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
    return render_template('index.html', products=all_products, user=user)

  
@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if 'user_id' not in session:
        flash("You must be logged in to sell products.", "warning")
        return redirect(url_for('login'))

    if request.method == "POST":
        p_name = request.form.get('name')
        p_desc = request.form.get('description')
        p_price = request.form.get('price')
        file = request.files.get('image')

        #Save filename string to DB
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            image_path = os.path.join('static', 'product_images', filename)
            file.save(image_path)
        else:
            flash("No image uploaded. Using default image.", 'danger')
            return render_template('add_product.html')
        
        new_product = Product(
    name=p_name, 
    description=p_desc, 
    price=float(p_price), 
    image_url=filename if file and file.filename != '' else 'default.jpg',
    seller_id=session['user_id']
)
        
        db.session.add(new_product)
        db.session.commit()
        return redirect(url_for('home'))

    return render_template('add_product.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        login_input = request.form.get('username')
        password = request.form.get('password')

        #Find the user in the database
        user = User.query.filter_by(username=login_input).first()
        if not user:
            user = User.query.filter_by(email=login_input).first()

        if user and user.password == password:
            session['user_id'] = user.id
            return redirect(url_for('home'))
        else:       
            flash("Login failed. Please check your credentials and try again.", "danger")

    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    #Get data from the form
    if request.method == "POST":
        name = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        existing_user = User.query.filter((User.username == name) | (User.email == email)).first()
        if existing_user:
            flash("Username or email already exists. Please choose another.", "danger")
            return redirect(url_for('register'))
        
        #Create a new user and add to the database
        user = User(username=name, email=email, password=password)
        
        #Save to the database
        db.session.add(user)
        db.session.commit()

        flash("Registration successful!", "success")
        return redirect(url_for('home'))

    return render_template('register.html') 

@app.route('/marketplace')
def marketplace():
    all_products = Product.query.all()
    return render_template('marketplace.html', products=all_products)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
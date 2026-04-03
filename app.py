import os
import uuid
from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, Recipe
from forms import RegistrationForm, LoginForm, RecipeForm
from PIL import Image

# ✅ ADD THIS IMPORT
from flask_wtf import CSRFProtect

app = Flask(__name__)
app.config.from_object(Config)

app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024

# ✅ ADD THIS SECRET KEY (if not already in config)
app.config['SECRET_KEY'] = app.config.get('SECRET_KEY', 'supersecretkey')

# Init extensions
db.init_app(app)

# ✅ INITIALIZE CSRF
csrf = CSRFProtect(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ─── Helpers ────────────────────────────────────────────────────────────────

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def save_image(file):
    ext = file.filename.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    upload_path = app.config['UPLOAD_FOLDER']
    os.makedirs(upload_path, exist_ok=True)

    filepath = os.path.join(upload_path, unique_name)

    image = Image.open(file)
    image = image.convert("RGB")
    image.thumbnail((800, 800))  # resize

    image.save(filepath, optimize=True, quality=70)

    return unique_name


# ─── Routes ─────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    q = request.args.get('q', '').strip()
    if q:
        recipes = Recipe.query.filter(
            Recipe.title.ilike(f'%{q}%') | Recipe.ingredients.ilike(f'%{q}%')
        ).order_by(Recipe.created_at.desc()).all()
    else:
        recipes = Recipe.query.order_by(Recipe.created_at.desc()).all()
    return render_template('index.html', recipes=recipes, query=q, categories=Recipe.CATEGORIES)


@app.route('/category/<n>')
def category(n):
    if n not in Recipe.CATEGORIES:
        abort(404)
    recipes = Recipe.query.filter_by(category=n).order_by(Recipe.created_at.desc()).all()
    return render_template('category.html', recipes=recipes, category=n, categories=Recipe.CATEGORIES)


@app.route('/recipe/<int:recipe_id>')
def recipe_detail(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    ingredients = [line.strip() for line in recipe.ingredients.split('\n') if line.strip()]
    steps = [line.strip() for line in recipe.steps.split('\n') if line.strip()]
    return render_template('recipe_detail.html', recipe=recipe, ingredients=ingredients, steps=steps)


@app.route('/add_recipe', methods=['GET', 'POST'])
@login_required
def add_recipe():
    form = RecipeForm()
    if form.validate_on_submit():
        image_filename = 'default_recipe.jpg'
        if form.image.data and allowed_file(form.image.data.filename):
            image_filename = save_image(form.image.data)
        recipe = Recipe(
            title=form.title.data,
            description=form.description.data,
            category=form.category.data,
            ingredients=form.ingredients.data,
            steps=form.steps.data,
            prep_time=form.prep_time.data or 0,
            cook_time=form.cook_time.data or 0,
            servings=form.servings.data or 2,
            image_filename=image_filename,
            user_id=current_user.id
        )
        db.session.add(recipe)
        db.session.commit()
        flash('Recipe added successfully! 🎉', 'success')
        return redirect(url_for('recipe_detail', recipe_id=recipe.id))
    return render_template('add_recipe.html', form=form, title='Add New Recipe')


@app.route('/edit_recipe/<int:recipe_id>', methods=['GET', 'POST'])
@login_required
def edit_recipe(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    if recipe.author != current_user:
        abort(403)
    form = RecipeForm(obj=recipe)
    if form.validate_on_submit():
        if form.image.data and allowed_file(form.image.data.filename):
            if recipe.image_filename != 'default_recipe.jpg':
                old_path = os.path.join(app.config['UPLOAD_FOLDER'], recipe.image_filename)
                if os.path.exists(old_path):
                    os.remove(old_path)
            recipe.image_filename = save_image(form.image.data)
        recipe.title = form.title.data
        recipe.description = form.description.data
        recipe.category = form.category.data
        recipe.ingredients = form.ingredients.data
        recipe.steps = form.steps.data
        recipe.prep_time = form.prep_time.data or 0
        recipe.cook_time = form.cook_time.data or 0
        recipe.servings = form.servings.data or 2
        db.session.commit()
        flash('Recipe updated successfully! ✅', 'success')
        return redirect(url_for('recipe_detail', recipe_id=recipe.id))
    return render_template('edit_recipe.html', form=form, recipe=recipe, title='Edit Recipe')


@app.route('/delete_recipe/<int:recipe_id>', methods=['POST'])
@login_required
def delete_recipe(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    if recipe.author != current_user:
        abort(403)
    if recipe.image_filename != 'default_recipe.jpg':
        img_path = os.path.join(app.config['UPLOAD_FOLDER'], recipe.image_filename)
        if os.path.exists(img_path):
            os.remove(img_path)
    db.session.delete(recipe)
    db.session.commit()
    flash('Recipe deleted.', 'info')
    return redirect(url_for('profile'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f'Account created for {user.username}! You can now log in. 🎉', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.username}! 👋', 'success')
            return redirect(next_page or url_for('index'))
        flash('Invalid email or password. Please try again.', 'danger')
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out. See you soon! 👋', 'info')
    return redirect(url_for('index'))


@app.route('/profile')
@login_required
def profile():
    recipes = Recipe.query.filter_by(user_id=current_user.id).order_by(Recipe.created_at.desc()).all()
    return render_template('profile.html', recipes=recipes)


# ─── Error Handlers ──────────────────────────────────────────────────────────

@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', code=403, message="You don't have permission to do that."), 403

@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', code=404, message="The page you're looking for doesn't exist."), 404


# ─── CLI: seed sample data ────────────────────────────────────────────────────

@app.cli.command('seed')
def seed_db():
    db.create_all()
    if not User.query.filter_by(email='demo@recipes.com').first():
        user = User(username='chef_demo', email='demo@recipes.com')
        user.set_password('demo1234')
        db.session.add(user)
        db.session.flush()
        db.session.commit()
        print('✅ Demo user created')
    else:
        print('ℹ️  Demo data already exists.')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
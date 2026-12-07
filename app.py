from flask import Flask, render_template, redirect, url_for, flash, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User, Recipe, Tag
from forms import RegisterForm, LoginForm, RecipeForm

app = Flask(__name__)

app.config['SECRET_KEY'] = 'flavourbook-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///flavourbook.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route('/')
def index():
    recipes = Recipe.query.order_by(Recipe.id.desc()).all()
    return render_template('index.html', recipes=recipes)


# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    form = RegisterForm()

    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already exists!', 'danger')
            return render_template('register.html', form=form)

        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered!', 'danger')
            return render_template('register.html', form=form)

        user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=generate_password_hash(form.password.data)
        )

        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html', form=form)


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('index'))

        flash('Invalid username or password!', 'danger')

    return render_template('login.html', form=form)


# Logout
@app.route('/logout', methods=['POST'])
@login_required
def logout():
    form = LoginForm()

    # Logout is performed through a CSRF-protected POST form.
    from flask_wtf.csrf import validate_csrf
    from wtforms.validators import ValidationError

    try:
        validate_csrf(__import__('flask').request.form.get('csrf_token'))
    except ValidationError:
        abort(400)

    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))


# Create recipe
@app.route('/recipe/new', methods=['GET', 'POST'])
@login_required
def create_recipe():
    form = RecipeForm()

    if form.validate_on_submit():
        recipe = Recipe(
            title=form.title.data,
            ingredients=form.ingredients.data,
            cook_time=form.cook_time.data,
            user_id=current_user.id
        )

        for tag_name in set(
            name.strip().lower()
            for name in (form.tags.data or '').split(',')
            if name.strip()
        ):
            tag = Tag.query.filter_by(name=tag_name).first()

            if not tag:
                tag = Tag(name=tag_name)
                db.session.add(tag)

            recipe.tags.append(tag)

        db.session.add(recipe)
        db.session.commit()

        flash('Recipe created successfully!', 'success')
        return redirect(url_for('index'))

    return render_template('recipe_form.html', form=form, heading='Create Recipe')


# View recipe
@app.route('/recipe/<int:recipe_id>')
def recipe_detail(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    return render_template('recipe_detail.html', recipe=recipe)


# Update recipe
@app.route('/recipe/<int:recipe_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_recipe(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)

    if recipe.user_id != current_user.id:
        abort(403)

    form = RecipeForm()

    if form.validate_on_submit():
        recipe.title = form.title.data
        recipe.ingredients = form.ingredients.data
        recipe.cook_time = form.cook_time.data

        recipe.tags.clear()

        for tag_name in set(
            name.strip().lower()
            for name in (form.tags.data or '').split(',')
            if name.strip()
        ):
            tag = Tag.query.filter_by(name=tag_name).first()

            if not tag:
                tag = Tag(name=tag_name)
                db.session.add(tag)

            recipe.tags.append(tag)

        db.session.commit()

        flash('Recipe updated successfully!', 'success')
        return redirect(url_for('recipe_detail', recipe_id=recipe.id))

    if not form.is_submitted():
        form.title.data = recipe.title
        form.ingredients.data = recipe.ingredients
        form.cook_time.data = recipe.cook_time
        form.tags.data = ', '.join(tag.name for tag in recipe.tags)

    return render_template('recipe_form.html', form=form, heading='Edit Recipe')


# Delete recipe
@app.route('/recipe/<int:recipe_id>/delete', methods=['POST'])
@login_required
def delete_recipe(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)

    if recipe.user_id != current_user.id:
        abort(403)

    db.session.delete(recipe)
    db.session.commit()

    flash('Recipe deleted successfully!', 'success')
    return redirect(url_for('index'))


# Filter recipes by tag
@app.route('/recipes/tag/<tag_name>')
def recipes_by_tag(tag_name):
    tag = Tag.query.filter_by(name=tag_name.lower()).first_or_404()
    recipes = tag.recipes

    return render_template(
        'tag_recipes.html',
        recipes=recipes,
        tag=tag
    )


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    app.run(debug=True)

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Email, EqualTo


class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField(
        'Confirm Password',
        validators=[DataRequired(), EqualTo('password')]
    )
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class RecipeForm(FlaskForm):
    title = StringField(
        'Title',
        validators=[DataRequired(), Length(max=150)]
    )

    ingredients = TextAreaField(
        'Ingredients',
        validators=[DataRequired()]
    )

    cook_time = IntegerField(
        'Cook Time (minutes)',
        validators=[
            DataRequired(),
            NumberRange(min=1, max=300)
        ]
    )

    tags = StringField('Tags (comma-separated)')

    submit = SubmitField('Save Recipe')

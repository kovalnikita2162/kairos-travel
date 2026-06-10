from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, IntegerField, BooleanField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Optional, ValidationError
from app.models import User


class login_form(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')


class register_form(FlaskForm):
    username = StringField('Имя пользователя', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Подтвердите пароль', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Зарегистрироваться')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Имя пользователя уже занято')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('Email уже используется')


class booking_form(FlaskForm):
    people_count = IntegerField('Количество человек', validators=[DataRequired(), NumberRange(min=1, max=20)])
    submit = SubmitField('Забронировать')


class review_form(FlaskForm):
    text = TextAreaField('Ваш отзыв', validators=[DataRequired(), Length(min=10, max=1000)])
    rating = SelectField('Оценка', choices=[(5, '5 звезд'), (4, '4 звезды'), (3, '3 звезды'), (2, '2 звезды'), (1, '1 звезда')], coerce=int)
    submit = SubmitField('Оставить отзыв')


class tour_form(FlaskForm):
    title = StringField('Название тура', validators=[DataRequired(), Length(max=200)])
    country = StringField('Страна', validators=[DataRequired(), Length(max=100)])
    city = StringField('Город/Курорт', validators=[DataRequired(), Length(max=100)])
    price = IntegerField('Цена (руб)', validators=[DataRequired(), NumberRange(min=1)])
    nights = IntegerField('Количество ночей', validators=[DataRequired(), NumberRange(min=1, max=90)])
    description = TextAreaField('Описание', validators=[Optional()])
    image_url = StringField('URL изображения', validators=[Optional(), Length(max=500)])
    is_hot = BooleanField('Горящий тур')
    discount = IntegerField('Скидка (%)', validators=[NumberRange(min=0, max=100)], default=0)
    category_id = SelectField('Категория', coerce=int)
    submit = SubmitField('Сохранить')

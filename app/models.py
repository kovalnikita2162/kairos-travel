from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager

# таблица для связи many-to-many: избранные туры пользователя
favorites = db.Table(
    'favorites',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True),
    db.Column('tour_id', db.Integer, db.ForeignKey('tours.id'), primary_key=True)
)


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user')  # user или admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship('Booking', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    favorite_tours = db.relationship('Tour', secondary=favorites, backref='favorited_by', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == 'admin'

    @classmethod
    def create(cls, **kwargs):
        try:
            user = cls(**kwargs)
            db.session.add(user)
            db.session.commit()
            return user
        except Exception as e:
            db.session.rollback()
            print(f'{cls} create error: {e}')

    def __repr__(self):
        return f'<Пользователь: {self.username}, email: {self.email}, роль: {self.role}>'


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)

    tours = db.relationship('Tour', backref='category', lazy='dynamic')

    @classmethod
    def create(cls, **kwargs):
        try:
            cat = cls(**kwargs)
            db.session.add(cat)
            db.session.commit()
            return cat
        except Exception as e:
            db.session.rollback()
            print(f'{cls} create error: {e}')

    def __repr__(self):
        return f'<Категория: {self.name}>'


class Tour(db.Model):
    __tablename__ = 'tours'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    nights = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(500), default='images/product-1-720x480.jpg')
    is_hot = db.Column(db.Boolean, default=False)
    discount = db.Column(db.Integer, default=0)  # скидка в процентах
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship('Booking', backref='tour', lazy='dynamic', cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='tour', lazy='dynamic', cascade='all, delete-orphan')

    # считаем средний рейтинг по всем отзывам
    @property
    def avg_rating(self):
        all_reviews = self.reviews.all()
        if not all_reviews:
            return 0
        return round(sum(r.rating for r in all_reviews) / len(all_reviews), 1)

    @property
    def reviews_count(self):
        return self.reviews.count()

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'country': self.country,
            'city': self.city,
            'price': self.price,
            'nights': self.nights,
            'is_hot': self.is_hot,
            'discount': self.discount,
            'avg_rating': self.avg_rating,
            'reviews_count': self.reviews_count,
            'category': self.category.name,
            'image_url': self.image_url,
        }

    @classmethod
    def create(cls, **kwargs):
        try:
            tour = cls(**kwargs)
            db.session.add(tour)
            db.session.commit()
            return tour
        except Exception as e:
            db.session.rollback()
            print(f'{cls} create error: {e}')

    def __repr__(self):
        return f'<Тур: {self.title}, страна: {self.country}, цена: {self.price}>'


class Booking(db.Model):
    __tablename__ = 'bookings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    tour_id = db.Column(db.Integer, db.ForeignKey('tours.id'), nullable=False)
    people_count = db.Column(db.Integer, nullable=False, default=1)
    total_price = db.Column(db.Integer, nullable=False)
    # pending - ожидает, confirmed - подтверждено, cancelled - отменено
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'tour_id': self.tour_id,
            'tour_title': self.tour.title,
            'people_count': self.people_count,
            'total_price': self.total_price,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
        }

    @classmethod
    def create(cls, **kwargs):
        try:
            booking = cls(**kwargs)
            db.session.add(booking)
            db.session.commit()
            return booking
        except Exception as e:
            db.session.rollback()
            print(f'{cls} create error: {e}')

    def __repr__(self):
        return f'<Бронирование id={self.id} пользователь={self.user_id} тур={self.tour_id} статус={self.status}>'


class Review(db.Model):
    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    tour_id = db.Column(db.Integer, db.ForeignKey('tours.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # от 1 до 5
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user': self.user.username,
            'text': self.text,
            'rating': self.rating,
            'created_at': self.created_at.isoformat(),
        }

    @classmethod
    def create(cls, **kwargs):
        try:
            review = cls(**kwargs)
            db.session.add(review)
            db.session.commit()
            return review
        except Exception as e:
            db.session.rollback()
            print(f'{cls} create error: {e}')

    def __repr__(self):
        return f'<Отзыв id={self.id} рейтинг={self.rating}>'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app import db
from app.models import Tour, Booking, Review, Category

api_bp = Blueprint('api', __name__)


# получить список всех туров, можно фильтровать по ?hot=1 или ?category=slug
@api_bp.route('/tours', methods=['GET'])
def get_tours():
    is_hot = request.args.get('hot', type=int)
    category = request.args.get('category')
    q = Tour.query
    if is_hot:
        q = q.filter_by(is_hot=True)
    if category:
        cat = Category.query.filter_by(slug=category).first()
        if cat:
            q = q.filter_by(category_id=cat.id)
    tours = q.order_by(Tour.created_at.desc()).all()
    return jsonify([t.to_dict() for t in tours])


# получить один тур по id
@api_bp.route('/tours/<int:tour_id>', methods=['GET'])
def get_tour(tour_id):
    tour = Tour.query.get_or_404(tour_id)
    data = tour.to_dict()
    data['description'] = tour.description
    return jsonify(data)


# создать тур - только для администратора
@api_bp.route('/tours', methods=['POST'])
@login_required
def create_tour():
    if not current_user.is_admin:
        return jsonify({'error': 'Нет доступа'}), 403
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Нужен JSON'}), 400
    # проверяем обязательные поля
    required = ['title', 'country', 'city', 'price', 'nights', 'category_id']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Не хватает поля: {field}'}), 400
    try:
        tour = Tour(
            title=str(data['title']),
            country=str(data['country']),
            city=str(data['city']),
            price=int(data['price']),
            nights=int(data['nights']),
            description=data.get('description', ''),
            is_hot=bool(data.get('is_hot', False)),
            discount=int(data.get('discount', 0)),
            category_id=int(data['category_id'])
        )
        db.session.add(tour)
        db.session.commit()
        return jsonify(tour.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


# обновить тур - только для администратора
@api_bp.route('/tours/<int:tour_id>', methods=['PUT'])
@login_required
def update_tour(tour_id):
    if not current_user.is_admin:
        return jsonify({'error': 'Нет доступа'}), 403
    tour = Tour.query.get_or_404(tour_id)
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Нужен JSON'}), 400
    fields = ['title', 'country', 'city', 'price', 'nights', 'description', 'is_hot', 'discount', 'image_url']
    for f in fields:
        if f in data:
            setattr(tour, f, data[f])
    db.session.commit()
    return jsonify(tour.to_dict())


# удалить тур - только для администратора
@api_bp.route('/tours/<int:tour_id>', methods=['DELETE'])
@login_required
def delete_tour(tour_id):
    if not current_user.is_admin:
        return jsonify({'error': 'Нет доступа'}), 403
    tour = Tour.query.get_or_404(tour_id)
    try:
        db.session.delete(tour)
        db.session.commit()
        return jsonify({'message': 'Тур удален'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# получить бронирования текущего пользователя
@api_bp.route('/bookings', methods=['GET'])
@login_required
def get_bookings():
    bookings = current_user.bookings.order_by(Booking.created_at.desc()).all()
    return jsonify([b.to_dict() for b in bookings])


# создать бронирование через API
@api_bp.route('/bookings', methods=['POST'])
@login_required
def create_booking():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Нужен JSON'}), 400
    if 'tour_id' not in data or 'people_count' not in data:
        return jsonify({'error': 'Нужны поля tour_id и people_count'}), 400
    tour = Tour.query.get(data['tour_id'])
    if not tour:
        return jsonify({'error': 'Тур не найден'}), 404
    try:
        people = int(data['people_count'])
    except Exception:
        return jsonify({'error': 'people_count должно быть числом'}), 400
    if not (1 <= people <= 20):
        return jsonify({'error': 'people_count от 1 до 20'}), 400
    booking = Booking(
        user_id=current_user.id,
        tour_id=tour.id,
        people_count=people,
        total_price=tour.price * people
    )
    db.session.add(booking)
    db.session.commit()
    return jsonify(booking.to_dict()), 201


# отзывы по туру
@api_bp.route('/reviews/<int:tour_id>', methods=['GET'])
def get_reviews(tour_id):
    tour = Tour.query.get_or_404(tour_id)
    reviews = tour.reviews.order_by(Review.created_at.desc()).all()
    return jsonify([r.to_dict() for r in reviews])


# список категорий
@api_bp.route('/categories', methods=['GET'])
def get_categories():
    cats = Category.query.all()
    return jsonify([{'id': c.id, 'name': c.name, 'slug': c.slug} for c in cats])

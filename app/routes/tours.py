from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Tour, Booking, Review, Category
from app.forms import booking_form, review_form

tours_bp = Blueprint('tours', __name__)


@tours_bp.route('/')
def list_tours():
    category_slug = request.args.get('category')
    q = Tour.query
    current_category = None
    if category_slug:
        current_category = Category.query.filter_by(slug=category_slug).first()
        if current_category:
            q = q.filter_by(category_id=current_category.id)
    tours = q.order_by(Tour.created_at.desc()).all()
    categories = Category.query.all()
    return render_template('tours/list.html', tours=tours, categories=categories,
                           current_category=current_category)


@tours_bp.route('/hot')
def hot():
    tours = Tour.query.filter_by(is_hot=True).order_by(Tour.created_at.desc()).all()
    return render_template('tours/hot.html', tours=tours)


@tours_bp.route('/<int:tour_id>')
def detail(tour_id):
    tour = Tour.query.get_or_404(tour_id)
    bform = booking_form()
    rform = review_form()
    reviews = tour.reviews.order_by(Review.created_at.desc()).all()
    already_reviewed = False
    is_favorite = False
    if current_user.is_authenticated:
        already_reviewed = Review.query.filter_by(
            user_id=current_user.id, tour_id=tour_id
        ).first() is not None
        is_favorite = tour in current_user.favorite_tours.all()
    return render_template('tours/detail.html',
                           tour=tour,
                           booking_form=bform,
                           review_form=rform,
                           reviews=reviews,
                           already_reviewed=already_reviewed,
                           is_favorite=is_favorite)


@tours_bp.route('/<int:tour_id>/book', methods=['POST'])
@login_required
def book(tour_id):
    tour = Tour.query.get_or_404(tour_id)
    form = booking_form()
    if form.validate_on_submit():
        total = tour.price * form.people_count.data
        b = Booking(
            user_id=current_user.id,
            tour_id=tour_id,
            people_count=form.people_count.data,
            total_price=total
        )
        db.session.add(b)
        db.session.commit()
        flash(f'Тур забронирован! Итого: {total:,} руб. Ожидайте подтверждения.', 'success')
        return redirect(url_for('auth.profile'))
    for field, errors in form.errors.items():
        for error in errors:
            flash(error, 'danger')
    return redirect(url_for('tours.detail', tour_id=tour_id))


@tours_bp.route('/<int:tour_id>/review', methods=['POST'])
@login_required
def add_review(tour_id):
    Tour.query.get_or_404(tour_id)
    form = review_form()
    if form.validate_on_submit():
        # проверяем что пользователь ещё не оставлял отзыв
        existing = Review.query.filter_by(user_id=current_user.id, tour_id=tour_id).first()
        if existing:
            flash('Вы уже оставили отзыв на этот тур', 'warning')
            return redirect(url_for('tours.detail', tour_id=tour_id))
        r = Review(
            user_id=current_user.id,
            tour_id=tour_id,
            text=form.text.data,
            rating=form.rating.data
        )
        db.session.add(r)
        db.session.commit()
        flash('Отзыв добавлен, спасибо!', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(error, 'danger')
    return redirect(url_for('tours.detail', tour_id=tour_id))


@tours_bp.route('/<int:tour_id>/favorite', methods=['POST'])
@login_required
def toggle_favorite(tour_id):
    tour = Tour.query.get_or_404(tour_id)
    if tour in current_user.favorite_tours.all():
        current_user.favorite_tours.remove(tour)
        flash('Удалено из избранного', 'info')
    else:
        current_user.favorite_tours.append(tour)
        flash('Добавлено в избранное!', 'success')
    db.session.commit()
    return redirect(url_for('tours.detail', tour_id=tour_id))

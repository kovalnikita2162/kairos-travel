from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import Tour, Category, Booking, User
from app.forms import tour_form

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    # только для администратора
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    tours_count = Tour.query.count()
    bookings_count = Booking.query.count()
    users_count = User.query.count()
    pending_count = Booking.query.filter_by(status='pending').count()
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(10).all()
    return render_template('admin/dashboard.html',
                           tours_count=tours_count,
                           bookings_count=bookings_count,
                           users_count=users_count,
                           pending_count=pending_count,
                           recent_bookings=recent_bookings)


@admin_bp.route('/tours')
@login_required
@admin_required
def tours():
    all_tours = Tour.query.order_by(Tour.created_at.desc()).all()
    return render_template('admin/tours.html', tours=all_tours)


@admin_bp.route('/tours/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_tour():
    form = tour_form()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    if form.validate_on_submit():
        tour = Tour(
            title=form.title.data,
            country=form.country.data,
            city=form.city.data,
            price=form.price.data,
            nights=form.nights.data,
            description=form.description.data,
            image_url=form.image_url.data or 'images/product-1-720x480.jpg',
            is_hot=form.is_hot.data,
            discount=form.discount.data,
            category_id=form.category_id.data
        )
        db.session.add(tour)
        db.session.commit()
        flash(f'Тур «{tour.title}» добавлен!', 'success')
        return redirect(url_for('admin.tours'))
    return render_template('admin/tour_form.html', form=form, title='Новый тур')


@admin_bp.route('/tours/<int:tour_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_tour(tour_id):
    tour = Tour.query.get_or_404(tour_id)
    form = tour_form(obj=tour)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    if form.validate_on_submit():
        form.populate_obj(tour)
        db.session.commit()
        flash(f'Тур «{tour.title}» обновлён!', 'success')
        return redirect(url_for('admin.tours'))
    return render_template('admin/tour_form.html', form=form, title='Редактировать тур', tour=tour)


@admin_bp.route('/tours/<int:tour_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_tour(tour_id):
    tour = Tour.query.get_or_404(tour_id)
    db.session.delete(tour)
    db.session.commit()
    flash('Тур удалён.', 'info')
    return redirect(url_for('admin.tours'))


@admin_bp.route('/bookings')
@login_required
@admin_required
def bookings():
    all_bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return render_template('admin/bookings.html', bookings=all_bookings)


@admin_bp.route('/bookings/<int:booking_id>/confirm', methods=['POST'])
@login_required
@admin_required
def confirm_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    booking.status = 'confirmed'
    db.session.commit()
    flash('Бронирование подтверждено.', 'success')
    return redirect(url_for('admin.bookings'))


@admin_bp.route('/bookings/<int:booking_id>/cancel', methods=['POST'])
@login_required
@admin_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    booking.status = 'cancelled'
    db.session.commit()
    flash('Бронирование отменено.', 'info')
    return redirect(url_for('admin.bookings'))

from flask import Blueprint, render_template, redirect, url_for, flash, request
from app.models import Tour, Review, Category

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    hot_tours = Tour.query.filter_by(is_hot=True).limit(6).all()
    latest_reviews = Review.query.order_by(Review.created_at.desc()).limit(3).all()
    tours_count = Tour.query.count()
    return render_template('index.html',
                           hot_tours=hot_tours,
                           reviews=latest_reviews,
                           tours_count=tours_count)


@main_bp.route('/about')
def about():
    return render_template('about.html')


@main_bp.route('/contacts')
def contacts():
    return render_template('contacts.html')


@main_bp.route('/faq')
def faq():
    return render_template('faq.html')


@main_bp.route('/reviews')
def reviews():
    all_reviews = Review.query.order_by(Review.created_at.desc()).all()
    return render_template('reviews.html', reviews=all_reviews)


@main_bp.route('/visa')
def visa():
    return render_template('visa.html')


@main_bp.route('/insurance')
def insurance():
    return render_template('insurance.html')


@main_bp.route('/corporate')
def corporate():
    return render_template('corporate.html')


@main_bp.route('/callback', methods=['POST'])
def callback():
    flash('Заявка принята! Менеджер свяжется с вами в течение 15 минут.', 'success')
    return redirect(url_for('main.index') + '#callback')

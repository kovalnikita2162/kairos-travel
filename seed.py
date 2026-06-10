# заполняем базу данных тестовыми данными, запуск: python seed.py
from app import create_app, db
from app.models import User, Category, Tour, Review, Booking

app = create_app()

with app.app_context():
    db.create_all()

    # Очистка (для повторного запуска)
    if Category.query.first():
        print("База данных уже заполнена. Пропускаем.")
    else:
        # --- Категории ---
        categories = [
            Category(name='Горящие туры', slug='hot', description='Лучшие предложения со скидками'),
            Category(name='Семейный отдых', slug='family', description='Туры с детьми'),
            Category(name='Отдых в России', slug='russia', description='Путешествия по России'),
            Category(name='Корпоративный', slug='corporate', description='Корпоративный отдых'),
        ]
        for cat in categories:
            db.session.add(cat)
        db.session.flush()

        hot_cat = Category.query.filter_by(slug='hot').first()
        family_cat = Category.query.filter_by(slug='family').first()
        russia_cat = Category.query.filter_by(slug='russia').first()
        corp_cat = Category.query.filter_by(slug='corporate').first()

        # --- Туры ---
        tours = [
            Tour(title='Кемер, 5★ Всё включено', country='Турция', city='Анталья',
                 price=42900, nights=7, is_hot=True, discount=40,
                 image_url='images/product-1-720x480.jpg', category_id=hot_cat.id,
                 description='Великолепный курорт Кемер на турецком побережье. Отель 5 звёзд с системой «всё включено», аквапарком и частным пляжем.'),
            Tour(title='Дубай — город мечты', country='ОАЭ', city='Дубай',
                 price=89900, nights=7, is_hot=True, discount=0,
                 image_url='images/product-2-720x480.jpg', category_id=hot_cat.id,
                 description='Откройте для себя самый современный город мира. Небоскрёбы, шопинг, пустыня и пляжи Персидского залива.'),
            Tour(title='Сочи — жемчужина России', country='Россия', city='Сочи',
                 price=28500, nights=7, is_hot=True, discount=20,
                 image_url='images/product-3-720x480.jpg', category_id=russia_cat.id,
                 description='Лучший курорт России. Море, горы, субтропический климат. Отличный выбор для семейного отдыха.'),
            Tour(title='Семейный Кипр', country='Кипр', city='Лимасол',
                 price=54000, nights=10, is_hot=False, discount=0,
                 image_url='images/product-4-720x480.jpg', category_id=family_cat.id,
                 description='Идеальное направление для отдыха с детьми. Безопасное море, развитая инфраструктура, исторические достопримечательности.'),
            Tour(title='Алания — синее море', country='Турция', city='Алания',
                 price=38700, nights=10, is_hot=False, discount=15,
                 image_url='images/product-5-720x480.jpg', category_id=hot_cat.id,
                 description='Алания — один из самых популярных турецких курортов. Средиземное море, старинная крепость и отличные отели.'),
            Tour(title='Карелия — природа севера', country='Россия', city='Петрозаводск',
                 price=22000, nights=5, is_hot=False, discount=0,
                 image_url='images/product-6-720x480.jpg', category_id=russia_cat.id,
                 description='Путешествие по живописной Карелии. Водопады, озёра, карельская кухня и уникальные деревянные церкви.'),
        ]
        for tour in tours:
            db.session.add(tour)
        db.session.flush()

        # --- Администратор ---
        admin = User(username='admin', email='admin@kairos.ru', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)

        # --- Тестовый пользователь ---
        user = User(username='tourist', email='tourist@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.flush()

        # --- Отзывы ---
        tour1 = Tour.query.filter_by(title='Кемер, 5★ Всё включено').first()
        tour3 = Tour.query.filter_by(title='Сочи — жемчужина России').first()
        reviews = [
            Review(user_id=user.id, tour_id=tour1.id, text='Отличный тур! Отель превзошёл все ожидания, персонал очень приветливый. Обязательно вернёмся!', rating=5),
            Review(user_id=user.id, tour_id=tour3.id, text='Сочи порадовал! Тёплое море, свежий воздух, хорошая кухня. Рекомендую для семейного отдыха.', rating=4),
        ]
        for r in reviews:
            db.session.add(r)

        # --- Бронирование ---
        booking = Booking(
            user_id=user.id,
            tour_id=tour1.id,
            people_count=2,
            total_price=tour1.price * 2,
            status='confirmed'
        )
        db.session.add(booking)

        db.session.commit()
        print("OK - База данных заполнена!")
        print("  Администратор: admin@kairos.ru / admin123")
        print("  Пользователь:  tourist@example.com / password123")

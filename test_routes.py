from app import create_app

app = create_app()
client = app.test_client()

routes = ['/', '/tours/', '/tours/hot', '/about', '/contacts', '/faq',
          '/auth/login', '/auth/register', '/tours/1',
          '/api/tours', '/api/categories', '/api/reviews/1']

for route in routes:
    r = client.get(route)
    ok = 'OK' if r.status_code == 200 else f'ERROR {r.status_code}'
    print(f'{route}: {ok}')

# 404
r = client.get('/nonexistent-page')
print(f'/nonexistent (404): {"OK" if r.status_code == 404 else r.status_code}')

# 403
r = client.get('/admin/')
print(f'/admin/ (403 redirect): {r.status_code}')

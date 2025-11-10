import pytest
from app import schemas

# Негативные payload'ы — примеры из OWASP cheat-sheet (сокращённый набор)
NEGATIVE_PAYLOADS = [
    "' OR '1'='1",
    "' OR 1=1 --",
    "Robert'); DROP TABLE users;--",
    "\" OR \"x\"=\"x",
    "'; EXEC xp_cmdshell('dir');--",
    "admin'--",
    "' OR 'a'='a' --",
]

def test_create_user_and_no_injection(client):
    # создаём нормального пользователя
    r = client.post('/users/', json={'username': 'alice', 'email': 'alice@example.com'})
    assert r.status_code == 200

    # Попытки инъекций при создании — должны валидироваться/не ломать БД
    for payload in NEGATIVE_PAYLOADS:
        # payload используется как username — Pydantic-валидатор с regex отфильтрует большинство
        r = client.post('/users/', json={'username': payload, 'email': f'test+{hash(payload)}@example.com'})
        # либо 422 (валидация) либо 400 если уже есть, но в любом случае не 500
        assert r.status_code in (422, 400)

    # Убедимся, что таблица users всё ещё существует и alice доступна
    r = client.get('/users/alice')
    assert r.status_code == 200
    data = r.json()
    assert data['username'] == 'alice'


def test_order_by_whitelist(client):
    # допустимые поля
    r = client.get('/users/', params={'order_by': 'username'})
    assert r.status_code == 200

    # недопустимый параметр вызывает 400
    r = client.get('/users/', params={'order_by': 'nonexistent_column'})
    assert r.status_code == 400
from app.models.snake import Snakes
from datetime import date

SNAKE_URL = '/snake'

SNAKE_ID = 'snake_id'
SNAKE_NAME = 'snake_name'
SNAKE_AGE = 'snake_age'
ADDED = 'added'

BODY = 'body'
PATH = 'path'

MISSING = 'missing'
INT_PARSING = 'int_parsing'
STRING_TYPE = 'string_type'


def test_get_snake_by_id(client, two_snakes_in_db):
    response = client.get(f'{SNAKE_URL}/{two_snakes_in_db[0].id}')
    assert response.status_code == 200
    data = response.json()
    assert data[SNAKE_ID] == two_snakes_in_db[0].id
    assert data[SNAKE_NAME] == two_snakes_in_db[0].name
    assert data[SNAKE_AGE] == two_snakes_in_db[0].age
    assert data[ADDED] == two_snakes_in_db[0].added.isoformat()


def test_get_snake_by_id_404(client):
    response = client.get(f'{SNAKE_URL}/-5')
    assert response.status_code == 404
    assert response.json()['detail'] == 'Змеи с ID -5 не существует.'


def test_get_snake_by_id_422(client):
    response = client.get(f'{SNAKE_URL}/abc')
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == INT_PARSING
    assert response.json()['detail'][0]['loc'] == [PATH, SNAKE_ID]


def test_get_all_snakes_empty(client):
    response = client.get(SNAKE_URL)
    assert response.status_code == 200
    assert response.json() == []


def test_get_all_snakes(client, two_snakes_in_db):
    response = client.get(SNAKE_URL)
    assert response.status_code == 200
    assert len(response.json()) == len(two_snakes_in_db)

    for got, expected in zip(response.json(), two_snakes_in_db):
        assert got[SNAKE_ID] == expected.id
        assert got[SNAKE_NAME] == expected.name
        assert got[SNAKE_AGE] == expected.age
        assert got[ADDED] == expected.added.isoformat()


def test_add_snake_valid(client, db_session):
    response = client.post(SNAKE_URL, json={SNAKE_NAME: 'Kaa', SNAKE_AGE: 5})
    assert response.status_code == 201
    assert isinstance(response.json()['id'], int)
    assert response.json()['message'] == 'Змея добавлена!'
    assert response.json()['name'] == 'Kaa'
    assert response.json()['age'] == 5
    assert response.json()['date added'] == date.today().isoformat()

    added_snake = db_session.get(Snakes, response.json()['id'])

    assert added_snake is not None
    assert added_snake.name == 'Kaa'
    assert added_snake.age == 5
    assert added_snake.added == date.today()


def test_add_snake_missing_name(client):
    response = client.post(SNAKE_URL, json={SNAKE_AGE: 5})
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == MISSING
    assert response.json()['detail'][0]['loc'] == [BODY, SNAKE_NAME]


def test_add_snake_missing_age(client):
    response = client.post(SNAKE_URL, json={SNAKE_NAME: 'Kaa'})
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == MISSING
    assert response.json()['detail'][0]['loc'] == [BODY, SNAKE_AGE]


def test_add_snake_missing_all(client):
    response = client.post(SNAKE_URL)
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == MISSING
    assert response.json()['detail'][0]['loc'] == [BODY]


def test_add_snake_invalid_name(client):
    response = client.post(SNAKE_URL, json={SNAKE_NAME: 1, SNAKE_AGE: 5})
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == STRING_TYPE
    assert response.json()['detail'][0]['loc'] == [BODY, SNAKE_NAME]


def test_add_snake_invalid_age(client):
    response = client.post(SNAKE_URL, json={SNAKE_NAME: 'Kaa', SNAKE_AGE: 'a'})
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == INT_PARSING
    assert response.json()['detail'][0]['loc'] == [BODY, SNAKE_AGE]


def test_add_snake_invalid_name_and_age(client):
    response = client.post(SNAKE_URL, json={SNAKE_NAME: 123, SNAKE_AGE: 'abc'})
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == STRING_TYPE
    assert response.json()['detail'][0]['loc'] == [BODY, SNAKE_NAME]
    assert response.json()['detail'][1]['type'] == INT_PARSING
    assert response.json()['detail'][1]['loc'] == [BODY, SNAKE_AGE]


def test_update_snake(client, two_snakes_in_db, db_session):
    old_name_second_snake = two_snakes_in_db[1].name
    old_age_second_snake = two_snakes_in_db[1].age

    response = client.patch(f'{SNAKE_URL}/{two_snakes_in_db[0].id}', json={SNAKE_NAME: 'Kaa', SNAKE_AGE: 5})
    assert response.status_code == 200
    assert response.json()['message'] == f'Змея с id {two_snakes_in_db[0].id} обновлена!'
    assert response.json()['updated_snake'][SNAKE_ID] == two_snakes_in_db[0].id
    assert response.json()['updated_snake'][SNAKE_NAME] == 'Kaa'
    assert response.json()['updated_snake'][SNAKE_AGE] == 5
    assert response.json()['updated_snake'][ADDED] == two_snakes_in_db[0].added.isoformat()

    first_snake_in_db = db_session.get(Snakes, two_snakes_in_db[0].id)
    assert first_snake_in_db is not None
    assert first_snake_in_db.name == 'Kaa'
    assert first_snake_in_db.age == 5

    second_snake_in_db = db_session.get(Snakes, two_snakes_in_db[1].id)
    assert second_snake_in_db is not None
    assert second_snake_in_db.name == old_name_second_snake
    assert second_snake_in_db.age == old_age_second_snake


def test_update_snake_name_only(client, two_snakes_in_db, db_session):
    old_age_first_snake = two_snakes_in_db[0].age
    old_name_second_snake = two_snakes_in_db[1].name
    old_age_second_snake = two_snakes_in_db[1].age
    
    response = client.patch(f'{SNAKE_URL}/{two_snakes_in_db[0].id}', json={SNAKE_NAME: 'Kaa'})

    assert response.status_code == 200
    assert response.json()['message'] == f'Змея с id {two_snakes_in_db[0].id} обновлена!'
    assert response.json()['updated_snake'][SNAKE_ID] == two_snakes_in_db[0].id
    assert response.json()['updated_snake'][SNAKE_NAME] == 'Kaa'
    assert response.json()['updated_snake'][SNAKE_AGE] == old_age_first_snake
    assert response.json()['updated_snake'][ADDED] == two_snakes_in_db[0].added.isoformat()

    first_snake_in_db = db_session.get(Snakes, two_snakes_in_db[0].id)
    second_snake_in_db = db_session.get(Snakes, two_snakes_in_db[1].id)

    assert first_snake_in_db is not None
    assert first_snake_in_db.name == 'Kaa'
    assert first_snake_in_db.age == old_age_first_snake

    assert second_snake_in_db is not None
    assert second_snake_in_db.name == old_name_second_snake
    assert second_snake_in_db.age == old_age_second_snake


def test_update_snake_age_only(client, two_snakes_in_db, db_session):
    old_name_first_snake = two_snakes_in_db[0].name
    old_name_second_snake = two_snakes_in_db[1].name
    old_age_second_snake = two_snakes_in_db[1].age
    
    response = client.patch(f'{SNAKE_URL}/{two_snakes_in_db[0].id}', json={SNAKE_AGE: 5})

    assert response.status_code == 200
    assert response.json()['message'] == f'Змея с id {two_snakes_in_db[0].id} обновлена!'
    assert response.json()['updated_snake'][SNAKE_ID] == two_snakes_in_db[0].id
    assert response.json()['updated_snake'][SNAKE_NAME] == old_name_first_snake
    assert response.json()['updated_snake'][SNAKE_AGE] == 5
    assert response.json()['updated_snake'][ADDED] == two_snakes_in_db[0].added.isoformat()

    first_snake_in_db = db_session.get(Snakes, two_snakes_in_db[0].id)
    second_snake_in_db = db_session.get(Snakes, two_snakes_in_db[1].id)

    assert first_snake_in_db is not None
    assert first_snake_in_db.name == old_name_first_snake
    assert first_snake_in_db.age == 5

    assert second_snake_in_db is not None
    assert second_snake_in_db.name == old_name_second_snake
    assert second_snake_in_db.age == old_age_second_snake


def test_update_snake_empty_body(client, two_snakes_in_db):
    response = client.patch(f'{SNAKE_URL}/{two_snakes_in_db[0].id}', json={})
    assert response.status_code == 200
    assert response.json()['updated_snake'][SNAKE_ID] == two_snakes_in_db[0].id
    assert response.json()['updated_snake'][SNAKE_NAME] == two_snakes_in_db[0].name
    assert response.json()['updated_snake'][SNAKE_AGE] == two_snakes_in_db[0].age


def test_update_snake_404(client):
    response = client.patch(f'{SNAKE_URL}/-5', json={SNAKE_NAME: 'Kaa'})
    assert response.status_code == 404
    assert response.json()['detail'] == 'Змеи с ID -5 не существует.'


def test_update_snake_422_id(client):
    response = client.patch(f'{SNAKE_URL}/abc', json={SNAKE_NAME: 'Kaa'})
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == INT_PARSING
    assert response.json()['detail'][0]['loc'] == [PATH, SNAKE_ID]


def test_update_snake_missing_body(client, two_snakes_in_db):
    response = client.patch(f'{SNAKE_URL}/{two_snakes_in_db[0].id}')
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == MISSING
    assert response.json()['detail'][0]['loc'] == [BODY]


def test_update_snake_invalid_name(client, two_snakes_in_db):
    response = client.patch(f'{SNAKE_URL}/{two_snakes_in_db[0].id}', json={SNAKE_NAME: 123})
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == STRING_TYPE
    assert response.json()['detail'][0]['loc'] == [BODY, SNAKE_NAME]


def test_update_snake_invalid_age(client, two_snakes_in_db):
    response = client.patch(f'{SNAKE_URL}/{two_snakes_in_db[0].id}', json={SNAKE_AGE: 'abc'})
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == INT_PARSING
    assert response.json()['detail'][0]['loc'] == [BODY, SNAKE_AGE]


def test_delete_snake(client, two_snakes_in_db, db_session):
    deleted_id = two_snakes_in_db[0].id
    remaining_id = two_snakes_in_db[1].id
    old_name_remaining_snake = two_snakes_in_db[1].name
    old_age_remaining_snake = two_snakes_in_db[1].age
    old_added_remaining_snake = two_snakes_in_db[1].added

    response = client.delete(f'{SNAKE_URL}/{deleted_id}')
    assert response.status_code == 200
    assert response.json()['message'] == f'Змея с ID {deleted_id} удалена.'

    deleted_snake_in_db = db_session.get(Snakes, deleted_id)
    assert deleted_snake_in_db is None

    remaining_snake_in_db = db_session.get(Snakes, remaining_id)
    assert remaining_snake_in_db is not None
    assert remaining_snake_in_db.name == old_name_remaining_snake
    assert remaining_snake_in_db.age == old_age_remaining_snake
    assert remaining_snake_in_db.added == old_added_remaining_snake


def test_delete_snake_404(client):
    response = client.delete(f'{SNAKE_URL}/-5')
    assert response.status_code == 404
    assert response.json()['detail'] == 'Змеи с ID -5 не существует.'


def test_delete_snake_422_id(client):
    response = client.delete(f'{SNAKE_URL}/abc')
    assert response.status_code == 422
    assert response.json()['detail'][0]['type'] == INT_PARSING
    assert response.json()['detail'][0]['loc'] == [PATH, SNAKE_ID]
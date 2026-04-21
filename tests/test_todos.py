from app.models import Todo, User


def test_list_requires_login(client):
    response = client.get("/todos/", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_create_todo(auth_client, user, db):
    response = auth_client.post(
        "/todos/",
        data={"title": "Write tests", "description": "cover the happy path"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    todos = Todo.query.filter_by(user_id=user.id).all()
    assert len(todos) == 1
    assert todos[0].title == "Write tests"


def test_toggle_todo(auth_client, user, db):
    todo = Todo(user_id=user.id, title="Toggle me")
    db.session.add(todo)
    db.session.commit()

    response = auth_client.post(f"/todos/{todo.id}/toggle", follow_redirects=False)
    assert response.status_code == 302

    refreshed = db.session.get(Todo, todo.id)
    assert refreshed.completed is True


def test_cannot_toggle_others_todo(auth_client, user, db):
    other = User(email="bob@example.com")
    other.set_password("password123")
    db.session.add(other)
    db.session.commit()

    other_todo = Todo(user_id=other.id, title="Not yours")
    db.session.add(other_todo)
    db.session.commit()

    response = auth_client.post(f"/todos/{other_todo.id}/toggle")
    assert response.status_code == 404

    refreshed = db.session.get(Todo, other_todo.id)
    assert refreshed.completed is False


def test_delete_todo(auth_client, user, db):
    todo = Todo(user_id=user.id, title="Delete me")
    db.session.add(todo)
    db.session.commit()
    todo_id = todo.id

    response = auth_client.post(f"/todos/{todo_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert db.session.get(Todo, todo_id) is None


def test_edit_todo(auth_client, user, db):
    todo = Todo(user_id=user.id, title="Old title")
    db.session.add(todo)
    db.session.commit()

    response = auth_client.post(
        f"/todos/{todo.id}/edit",
        data={"title": "New title", "description": "updated"},
        follow_redirects=True,
    )
    assert response.status_code == 200

    refreshed = db.session.get(Todo, todo.id)
    assert refreshed.title == "New title"
    assert refreshed.description == "updated"

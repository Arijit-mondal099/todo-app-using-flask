from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import Todo
from .forms import TodoForm

todos_bp = Blueprint("todos", __name__, template_folder="../templates/todos")


def _get_owned_todo_or_404(todo_id: int) -> Todo:
    todo = db.session.get(Todo, todo_id)
    if todo is None or todo.user_id != current_user.id:
        abort(404)
    return todo


@todos_bp.route("/", methods=["GET"])
@login_required
def list_todos():
    status = request.args.get("status", "all")
    query = current_user.todos.order_by(Todo.completed.asc(), Todo.created_at.desc())
    if status == "active":
        query = query.filter_by(completed=False)
    elif status == "completed":
        query = query.filter_by(completed=True)

    todos = query.all()
    return render_template(
        "todos/list.html",
        todos=todos,
        status=status,
        form=TodoForm(),
    )


@todos_bp.route("/", methods=["POST"])
@login_required
def create_todo():
    form = TodoForm()
    if not form.validate_on_submit():
        for errors in form.errors.values():
            for error in errors:
                flash(error, "error")
        return redirect(url_for("todos.list_todos"))

    todo = Todo(
        user_id=current_user.id,
        title=form.title.data.strip(),
        description=(form.description.data or "").strip() or None,
    )
    db.session.add(todo)
    db.session.commit()
    flash("Todo added.", "success")
    return redirect(url_for("todos.list_todos"))


@todos_bp.route("/<int:todo_id>/edit", methods=["GET", "POST"])
@login_required
def edit_todo(todo_id: int):
    todo = _get_owned_todo_or_404(todo_id)
    form = TodoForm(obj=todo)
    if form.validate_on_submit():
        todo.title = form.title.data.strip()
        todo.description = (form.description.data or "").strip() or None
        db.session.commit()
        flash("Todo updated.", "success")
        return redirect(url_for("todos.list_todos"))

    return render_template("todos/edit.html", form=form, todo=todo)


@todos_bp.route("/<int:todo_id>/toggle", methods=["POST"])
@login_required
def toggle_todo(todo_id: int):
    todo = _get_owned_todo_or_404(todo_id)
    todo.completed = not todo.completed
    db.session.commit()
    return redirect(request.referrer or url_for("todos.list_todos"))


@todos_bp.route("/<int:todo_id>/delete", methods=["POST"])
@login_required
def delete_todo(todo_id: int):
    todo = _get_owned_todo_or_404(todo_id)
    db.session.delete(todo)
    db.session.commit()
    flash("Todo deleted.", "info")
    return redirect(url_for("todos.list_todos"))

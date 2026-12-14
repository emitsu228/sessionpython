from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError

from database import db
from database.config import Config
from database.models import Ad, Category, User
from decorators import login_required

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)


with app.app_context():
    db.create_all()

    if Category.query.count() == 0:
        db.session.add(Category(name="Электроника"))
        db.session.add(Category(name="Одежда"))
        db.session.add(Category(name="Мебель"))
        db.session.add(Category(name="Другое"))

        db.session.commit()


@app.route("/")
def index():
    ads = Ad.query.all()

    return render_template("index.html", ads=ads)


@app.route("/ad/<int:id>")
def detail(id):
    ad = Ad.query.get_or_404(id)

    return render_template("detail.html", ad=ad)


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        login = request.form.get("login", "").strip()
        password = request.form.get("password", "")
        repeat_password = request.form.get("repeat_password", "")

        if not login:
            flash("Введите логин")
            return redirect(url_for("register"))

        if password != repeat_password:
            flash("Пароли не совпадают")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Пароль должен содержать минимум 6 символов")
            return redirect(url_for("register"))

        user = User(
            login=login,
            password=generate_password_hash(password)
        )

        try:
            db.session.add(user)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            flash("Такой логин уже занят")
            return redirect(url_for("register"))

        flash("Регистрация прошла успешно")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        login = request.form.get("login")
        password = request.form.get("password", "")

        user = User.query.filter_by(login=login).first()

        if user and check_password_hash(user.password, password):

            session["user_id"] = user.id
            session["login"] = user.login

            flash("Вы успешно вошли")
            return redirect(url_for("index"))

        flash("Неверный логин или пароль")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash("Вы вышли из аккаунта")

    return redirect(url_for("index"))


@app.route("/new", methods=["GET", "POST"])
@login_required
def new_ad():

    categories = Category.query.all()

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        price = request.form.get("price")
        category_id = request.form.get("category_id")

        if not title or not description:
            flash("Заполните все поля")
            return redirect(url_for("new_ad"))

        try:
            price = float(price)
        except (ValueError, TypeError):
            flash("Цена должна быть числом")
            return redirect(url_for("new_ad"))

        if not 0 <= price < float("inf"):
            flash("Укажите корректную цену")
            return redirect(url_for("new_ad"))

        category = Category.query.get(category_id)

        if category is None:
            flash("Выберите категорию")
            return redirect(url_for("new_ad"))

        ad = Ad(
            title=title,
            description=description,
            price=price,
            category_id=category.id,
            user_id=session["user_id"]
        )

        db.session.add(ad)
        db.session.commit()

        flash("Объявление опубликовано")

        return redirect(url_for("index"))

    return render_template("new.html", categories=categories)


@app.route("/ad/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_ad(id):

    ad = Ad.query.get_or_404(id)
    categories = Category.query.all()

    if request.method == "POST":

        title = request.form.get("title")
        description = request.form.get("description")
        price = request.form.get("price")
        category_id = request.form.get("category_id")

        if not title or not description:
            flash("Заполните все поля")
            return redirect(url_for("edit_ad", id=id))

        try:
            price = float(price)
        except (ValueError, TypeError):
            flash("Цена должна быть числом")
            return redirect(url_for("edit_ad", id=id))

        if not 0 <= price < float("inf"):
            flash("Укажите корректную цену")
            return redirect(url_for("edit_ad", id=id))

        category = Category.query.get(category_id)

        if category is None:
            flash("Выберите категорию")
            return redirect(url_for("edit_ad", id=id))

        ad.title = title
        ad.description = description
        ad.price = price
        ad.category_id = category.id

        db.session.commit()

        flash("Объявление изменено")

        return redirect(url_for("detail", id=id))

    return render_template(
        "edit.html",
        ad=ad,
        categories=categories
    )


@app.route("/ad/<int:id>/delete", methods=["POST"])
@login_required
def delete_ad(id):

    ad = Ad.query.get_or_404(id)

    db.session.delete(ad)
    db.session.commit()

    flash("Объявление удалено")

    return redirect(url_for("index"))


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404

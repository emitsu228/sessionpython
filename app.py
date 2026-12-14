from flask import Flask, render_template, request, redirect, url_for
from database import db
from database.config import Config
from database.models import Ad, Category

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


@app.route("/new", methods=["GET", "POST"])
def new_ad():
    categories = Category.query.all()

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        price = request.form.get("price")
        category_id = request.form.get("category_id")

        if not title or not description:
            return render_template(
                "new.html",
                categories=categories,
                error="Заполните все поля"
            )

        try:
            price = float(price)
        except (ValueError, TypeError):
            return render_template(
                "new.html",
                categories=categories,
                error="Цена должна быть числом"
            )

        if not 0 <= price < float("inf"):
            return render_template(
                "new.html",
                categories=categories,
                error="Укажите корректную цену"
            )

        category = Category.query.get(category_id)

        if category is None:
            return render_template(
                "new.html",
                categories=categories,
                error="Выберите категорию"
            )

        ad = Ad(
            title=title,
            description=description,
            price=price,
            category_id=category.id
        )

        db.session.add(ad)
        db.session.commit()

        return redirect(url_for("index"))

    return render_template("new.html", categories=categories)


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404
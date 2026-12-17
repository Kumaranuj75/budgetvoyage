import os
from datetime import date, datetime, timedelta
from functools import wraps
from flask import abort
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user,
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


# --- Models ---


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


    @property
    def is_admin(self):
        return self.username == ADMIN_USERNAME


class Destination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    starting_location = db.Column(db.String(100), nullable=False)
    cost = db.Column(db.Float, nullable=False)
    distance_km = db.Column(db.Integer, nullable=False)
    duration_days = db.Column(db.Integer, nullable=False)
    rating = db.Column(db.Float, default=4.5)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(255))



class Bookmark(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey("destination.id"), nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "destination_id"),)



class Facility(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    per_day = db.Column(db.Boolean, default=False)


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey("destination.id"), nullable=False)
    travel_date = db.Column(db.Date, nullable=False)
    travelers = db.Column(db.Integer, nullable=False)
    facilities = db.Column(db.Text, default="")
    total_cost = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="Confirmed")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)





@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


with app.app_context():
    db.create_all()
    if Destination.query.count() == 0:
        sample_trips = [
            Destination(
                name="Goa Beach Getaway",
                location="Goa, India",
                starting_location="Delhi",
                cost=15000,
                distance_km=600,
                duration_days=4,
                rating=4.8,
                description="Sun-kissed palm beaches, watersports, and vibrant coastal culture.",
                image_url="https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?q=80&w=800&auto=format&fit=crop",
            ),
            Destination(
                name="Manali Hill Retreat",
                location="Himachal Pradesh, India",
                starting_location="Delhi",
                cost=12000,
                distance_km=500,
                duration_days=5,
                rating=4.9,
                description="Scenic mountain valleys, snow peaks, and peaceful pine forest retreats.",
                image_url="https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?q=80&w=800&auto=format&fit=crop",
            ),
            Destination(
                name="Jaipur Cultural Tour",
                location="Rajasthan, India",
                starting_location="Delhi",
                cost=8000,
                distance_km=300,
                duration_days=3,
                rating=4.7,
                description="Explore majestic pink-city palaces, grand forts, and royal heritage.",
                image_url="https://images.unsplash.com/photo-1477587458883-47145ed94245?q=80&w=800&auto=format&fit=crop",
            ),
            Destination(
                name="Kerala Backwaters",
                location="Kerala, India",
                starting_location="Mumbai",
                cost=20000,
                distance_km=1200,
                duration_days=6,
                rating=4.9,
                description="Serene houseboat cruises along lush palm-lined tropical waterways.",
                image_url="https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?q=80&w=800&auto=format&fit=crop",
            ),
            Destination(
                name="Gokarna Beach Trek",
                location="Karnataka, India",
                starting_location="Goa",
                cost=6000,
                distance_km=140,
                duration_days=3,
                rating=4.8,
                description="Peaceful cliffside beaches, Om Beach sunset views, and coastal trails.",
                image_url="https://images.unsplash.com/photo-1590523277543-a94d2e4eb00b?q=80&w=800&auto=format&fit=crop",
            ),
            Destination(
                name="Darjeeling Tea & Hills",
                location="West Bengal, India",
                starting_location="Kolkata",
                cost=11000,
                distance_km=620,
                duration_days=4,
                rating=4.8,
                description="Mountain views, toy train ride, and cool hill-station mornings.",
                image_url="https://images.unsplash.com/photo-1544735716-392fe2489ffa?q=80&w=800&auto=format&fit=crop",
            ),
        ]
        db.session.add_all(sample_trips)
        db.session.commit()


EXTRA_TRIPS = [
    ("Lonavala Monsoon Escape", "Maharashtra, India", "Mumbai", 4000, 85, 2, 4.6, "Misty hills, waterfalls and chai at viewpoint stalls.", "lonavala"),
    ("Alibaug Beach Weekend", "Maharashtra, India", "Mumbai", 4500, 95, 2, 4.5, "Quiet beaches, a sea fort and fresh seafood close to the city.", "alibaug"),
    ("Mahabaleshwar Strawberry Trail", "Maharashtra, India", "Pune", 6000, 120, 2, 4.5, "Valley viewpoints, strawberry farms and cool weather.", "mahabaleshwar"),
    ("Rishikesh Adventure", "Uttarakhand, India", "Delhi", 7000, 240, 3, 4.8, "River rafting, yoga and the Ganga aarti by the ghats.", "rishikesh"),
    ("Agra Heritage Trip", "Uttar Pradesh, India", "Delhi", 5500, 230, 2, 4.6, "The Taj Mahal, Agra Fort and Mughal-era food.", "agra"),
    ("Mussoorie Hill Break", "Uttarakhand, India", "Delhi", 9000, 290, 3, 4.6, "Mall Road walks, waterfalls and Himalayan views.", "mussoorie"),
    ("Coorg Coffee Country", "Karnataka, India", "Bengaluru", 9000, 250, 3, 4.8, "Coffee estates, misty hills and Abbey Falls.", "coorg"),
    ("Mysuru Palace Tour", "Karnataka, India", "Bengaluru", 6000, 150, 2, 4.6, "The royal palace, markets and Chamundi Hill.", "mysuru"),
    ("Pondicherry French Quarter", "Puducherry, India", "Chennai", 7000, 150, 3, 4.7, "Colonial streets, cafes and calm beaches.", "pondicherry"),
    ("Hampi Ruins Explorer", "Karnataka, India", "Hyderabad", 8500, 350, 3, 4.7, "Ancient temples and boulder landscapes by the river.", "hampi"),
    ("Udaipur Lake City", "Rajasthan, India", "Ahmedabad", 8500, 260, 3, 4.8, "Lake palaces, sunset boat rides and old city lanes.", "udaipur"),
    ("Sundarbans Boat Safari", "West Bengal, India", "Kolkata", 6500, 100, 2, 4.5, "Mangrove forests, river creeks and wildlife spotting.", "sundarbans"),
    ("Varkala Cliff Beach", "Kerala, India", "Bengaluru", 12000, 600, 4, 4.7, "Cliffside cafes, quiet beaches and sunset walks.", "varkala"),
]
with app.app_context():
    for name, loc, start, cost, km, days, rating, desc, seed in EXTRA_TRIPS:
        if not Destination.query.filter_by(name=name).first():
            db.session.add(
                Destination(
                    name=name,
                    location=loc,
                    starting_location=start,
                    cost=cost,
                    distance_km=km,
                    duration_days=days,
                    rating=rating,
                    description=desc,
                    image_url=f"https://picsum.photos/seed/{seed}/800/500",
                )
            )
    db.session.commit()


def get_cities():
    rows = db.session.query(Destination.starting_location).distinct().order_by(Destination.starting_location).all()
    return [r[0] for r in rows]



DEFAULT_FACILITIES = [
    ("Hotel stay (3-star)", 1200, True),
    ("Meals (breakfast + dinner)", 600, True),
    ("Local transport / cab", 500, True),
    ("Local guide", 400, True),
    ("Adventure activities", 1500, False),
    ("Travel insurance", 300, False),
]

with app.app_context():
    if Facility.query.count() == 0:
        for name, price, per_day in DEFAULT_FACILITIES:
            db.session.add(Facility(name=name, price=price, per_day=per_day))
        db.session.commit()



# --- Main & Search Routes ---


@app.route("/")
def home():
    destinations = Destination.query.limit(12).all()
    return render_template("index.html", destinations=destinations, cities=get_cities())


@app.route("/search", methods=["GET"])
def search():
    starting_loc = request.args.get("starting_location", "").strip()
    dest_place = request.args.get("destination_place", "").strip()
    budget = request.args.get("budget", type=float)
    distance = request.args.get("distance", type=int)
    duration = request.args.get("duration", type=int)
    sort = request.args.get("sort", "nearest")

    query = Destination.query

    if starting_loc:
        query = query.filter(Destination.starting_location.ilike(f"%{starting_loc}%"))

    if dest_place:
        query = query.filter(
            db.or_(
                Destination.name.ilike(f"%{dest_place}%"),
                Destination.location.ilike(f"%{dest_place}%"),
            )
        )

    if budget is not None and budget > 0:
        query = query.filter(Destination.cost <= budget)

    if distance is not None and distance > 0:
        query = query.filter(Destination.distance_km <= distance)

    if duration is not None and duration > 0:
        query = query.filter(Destination.duration_days <= duration)

    orders = {
        "nearest": (Destination.distance_km.asc(), Destination.cost.asc()),
        "cheapest": (Destination.cost.asc(),),
        "rating": (Destination.rating.desc(),),
        "shortest": (Destination.duration_days.asc(), Destination.cost.asc()),
    }
    results = query.order_by(*orders.get(sort, orders["nearest"])).all()

    return render_template(
        "index.html",
        destinations=results,
        is_search=True,
        cities=get_cities(),
        user_query={
            "starting_location": starting_loc,
            "destination_place": dest_place,
            "budget": budget,
            "distance": distance,
            "duration": duration,
        },
    )


@app.route("/surprise")
def surprise():
    dest = Destination.query.order_by(db.func.random()).first()
    if not dest:
        flash("No trips available yet.")
        return redirect(url_for("home"))
    return redirect(url_for("destination_detail", dest_id=dest.id))





@app.route("/destination/<int:dest_id>")
def destination_detail(dest_id):
    dest = db.session.get(Destination, dest_id)
    if not dest:
        return "Destination not found", 404
    return render_template("detail.html", dest=dest)


# --- Auth Routes ---


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""


        if len(password) < 6:
            flash("Password must be at least 6 characters.")
            return redirect(url_for("register"))

        if not username or not password:
            flash("Please enter both a username and a password.")
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash("Username already exists.")
            return redirect(url_for("register"))

        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please log in.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.")

    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    saved = (
        Destination.query.join(Bookmark, Bookmark.destination_id == Destination.id)
        .filter(Bookmark.user_id == current_user.id)
        .all()
    )
    return render_template("dashboard.html", username=current_user.username, saved=saved)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for("login"))



@app.route("/bookmark/<int:dest_id>", methods=["POST"])
@login_required
def bookmark(dest_id):
    dest = db.session.get(Destination, dest_id)
    if not dest:
        return "Destination not found", 404

    existing = Bookmark.query.filter_by(
        user_id=current_user.id, destination_id=dest_id
    ).first()
    if existing:
        db.session.delete(existing)
        flash("Removed from saved trips.")
    else:
        db.session.add(Bookmark(user_id=current_user.id, destination_id=dest_id))
        flash("Trip saved!")
    db.session.commit()
    return redirect(request.referrer or url_for("home"))



# --- Booking ---


def calc_total(dest, chosen, travelers):
    per_person = dest.cost + sum(
        f.price * (dest.duration_days if f.per_day else 1) for f in chosen
    )
    return per_person * travelers


@app.route("/book/<int:dest_id>", methods=["GET", "POST"])
@login_required
def book(dest_id):
    dest = db.session.get(Destination, dest_id)
    if not dest:
        abort(404)

    if request.method == "POST":
        try:
            travel_date = datetime.strptime(request.form["travel_date"], "%Y-%m-%d").date()
            travelers = int(request.form["travelers"])
        except (KeyError, ValueError):
            flash("Please enter a valid date and number of travelers.")
            return redirect(url_for("book", dest_id=dest_id))

        if travel_date <= date.today():
            flash("Please choose a future travel date.")
            return redirect(url_for("book", dest_id=dest_id))
        if not 1 <= travelers <= 10:
            flash("Travelers must be between 1 and 10.")
            return redirect(url_for("book", dest_id=dest_id))

        chosen_ids = request.form.getlist("facilities", type=int)
        chosen = Facility.query.filter(Facility.id.in_(chosen_ids)).all() if chosen_ids else []

        booking = Booking(
            user_id=current_user.id,
            destination_id=dest.id,
            travel_date=travel_date,
            travelers=travelers,
            facilities=", ".join(f.name for f in chosen),
            total_cost=calc_total(dest, chosen, travelers),
        )
        db.session.add(booking)
        db.session.commit()
        flash("Booking confirmed!")
        return redirect(url_for("my_bookings"))

    return render_template(
        "book.html",
        dest=dest,
        facilities=Facility.query.all(),
        min_date=(date.today() + timedelta(days=1)).isoformat(),
    )


@app.route("/my-bookings")
@login_required
def my_bookings():
    rows = (
        db.session.query(Booking, Destination)
        .join(Destination, Destination.id == Booking.destination_id)
        .filter(Booking.user_id == current_user.id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    return render_template("my_bookings.html", rows=rows)


@app.route("/booking/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    booking = db.session.get(Booking, booking_id)
    if not booking or booking.user_id != current_user.id:
        abort(404)
    booking.status = "Cancelled"
    db.session.commit()
    flash("Booking cancelled.")
    return redirect(url_for("my_bookings"))




# --- Admin ---


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for("login"))
        if not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return wrapper


def save_destination(dest):
    f = request.form
    try:
        dest.name = f["name"].strip()
        dest.location = f["location"].strip()
        dest.starting_location = f["starting_location"].strip()
        dest.cost = float(f["cost"])
        dest.distance_km = int(f["distance_km"])
        dest.duration_days = int(f["duration_days"])
        dest.rating = float(f.get("rating") or 4.5)
    except (KeyError, ValueError):
        return False
    dest.description = f.get("description", "").strip()
    dest.image_url = f.get("image_url", "").strip()
    return bool(dest.name and dest.location and dest.starting_location)


@app.route("/admin")
@admin_required
def admin():
    return render_template(
        "admin.html",
        destinations=Destination.query.order_by(Destination.id.desc()).all(),
        user_count=User.query.count(),
        bookmark_count=Bookmark.query.count(),
    )


@app.route("/admin/add", methods=["GET", "POST"])
@admin_required
def admin_add():
    if request.method == "POST":
        dest = Destination()
        if save_destination(dest):
            db.session.add(dest)
            db.session.commit()
            flash("Destination added.")
            return redirect(url_for("admin"))
        flash("Please fill all fields correctly.")
    return render_template("admin_form.html", dest=None)


@app.route("/admin/edit/<int:dest_id>", methods=["GET", "POST"])
@admin_required
def admin_edit(dest_id):
    dest = db.session.get(Destination, dest_id)
    if not dest:
        abort(404)
    if request.method == "POST":
        if save_destination(dest):
            db.session.commit()
            flash("Destination updated.")
            return redirect(url_for("admin"))
        db.session.rollback()
        flash("Please fill all fields correctly.")
    return render_template("admin_form.html", dest=dest)


@app.route("/admin/delete/<int:dest_id>", methods=["POST"])
@admin_required
def admin_delete(dest_id):
    dest = db.session.get(Destination, dest_id)
    if dest and Booking.query.filter_by(destination_id=dest_id).first():
        flash("Cannot delete: this destination has bookings.")
        return redirect(url_for("admin"))
    if dest:
        Bookmark.query.filter_by(destination_id=dest_id).delete()
        db.session.delete(dest)
        db.session.commit()
        flash("Destination deleted.")
    return redirect(url_for("admin"))


@app.route("/admin/bookings")
@admin_required
def admin_bookings():
    rows = (
        db.session.query(Booking, Destination, User)
        .join(Destination, Destination.id == Booking.destination_id)
        .join(User, User.id == Booking.user_id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    confirmed = [b for b, d, u in rows if b.status == "Confirmed"]
    return render_template(
        "admin_bookings.html",
        rows=rows,
        confirmed_count=len(confirmed),
        confirmed_total=sum(b.total_cost for b in confirmed),
    )



if __name__ == "__main__":
    app.run(debug=True, port=5000)

    
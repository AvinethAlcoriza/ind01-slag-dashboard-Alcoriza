
import os
import sys
from pathlib import Path

from flask import (
    Flask, flash, redirect, render_template,
    request, url_for
)
from flask_login import (
    LoginManager, current_user, login_required,
    login_user, logout_user
)
from flask_wtf.csrf import CSRFProtect

BASE_DIR = Path(__file__).resolve().parent

# Add the Australian folder so Python can find pipeline/
sys.path.insert(0, str(BASE_DIR / "Australian"))

from pipeline.processor import (
    load_and_filter_mines,
    clean_throughput_records,
    calculate_residue_ratios,
    compute_statistical_summary,
    generate_static_charts,
    generate_playable_animations,
    export_analysis_outputs,
)

from models import User, db
from forms import LoginForm, RegistrationForm


TEMPLATE_DIR = BASE_DIR / "animations" / "templates"
STATIC_DIR = BASE_DIR / "Australian" / "static"

CHART_DIR = STATIC_DIR / "charts"
ANIMATION_DIR = STATIC_DIR / "animations"
OUTPUT_DIR = BASE_DIR / "outputs" / "tables"


app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR),
)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "dev-change-this-secret-key"
)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{BASE_DIR / 'users.db'}"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
csrf = CSRFProtect(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


with app.app_context():
    db.create_all()


def _load_research_data():
    csv_path = BASE_DIR / "data" / "waste.csv"

    if not csv_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {csv_path}"
        )

    raw_df = load_and_filter_mines(csv_path)

    df = clean_throughput_records(raw_df)

    df, kpis = calculate_residue_ratios(df)

    stats = compute_statistical_summary(df)

    # Generate required visualizations
    charts = generate_static_charts(df, CHART_DIR)

    animations = generate_playable_animations(
        df, ANIMATION_DIR
    )

    # Export research outputs
    exports = export_analysis_outputs(
        df, stats, OUTPUT_DIR
    )

    preview_rows = (
        df.head(12).to_dict(orient="records")
        if not df.empty else []
    )

    preview_cols = list(df.columns)

    return (
        df, kpis, stats,
        preview_rows, preview_cols,
        charts, animations, exports
    )


@app.route("/")
def index():
    _, kpis, stats, _, _, _, _, _ = _load_research_data()

    return render_template(
        "home.html",
        kpis=kpis,
        stats=stats
    )


@app.route("/dashboard")
def dashboard():
    _, kpis, stats, _, _, charts, animations, _ = (
        _load_research_data()
    )

    return render_template(
        "dashboard.html",
        kpis=kpis,
        stats=stats,
        charts=charts,
        animations=animations
    )


@app.route("/analysis")
def analysis():
    (
        df, kpis, stats,
        preview_rows, preview_cols,
        charts, animations, exports
    ) = _load_research_data()

    return render_template(
        "analysis.html",
        kpis=kpis,
        stats=stats,
        preview_rows=preview_rows,
        preview_cols=preview_cols,
        charts=charts,
        animations=animations,
        exports=exports
    )


@app.route("/methodology")
def methodology():
    return render_template("methodology.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = RegistrationForm()

    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower()
        )

        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash(
            "Account created successfully. Please sign in.",
            "success"
        )

        return redirect(url_for("login"))

    return render_template("signup.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(
            email=form.email.data.strip().lower()
        ).first()

        if user and user.check_password(form.password.data):
            login_user(user)

            next_page = request.args.get("next")

            return redirect(
                next_page or url_for("dashboard")
            )

        flash("Invalid email or password.", "danger")

    return render_template("login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()

    return render_template("logout.html")


if __name__ == "__main__":
    app.run(debug=True)

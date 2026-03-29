import os

from flask import Flask

from app.db import close_db, init_db
from app.routes.doctors import doctors_bp
from app.routes.treatments import treatments_bp
from app.routes.availability import availability_bp
from app.routes.bookings import bookings_bp

app = Flask(__name__)
app.teardown_appcontext(close_db)

app.register_blueprint(doctors_bp)
app.register_blueprint(treatments_bp)
app.register_blueprint(availability_bp)
app.register_blueprint(bookings_bp)

init_db()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

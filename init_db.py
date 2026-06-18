from app import app, db, Admin
from werkzeug.security import generate_password_hash

with app.app_context():
    db.create_all()
    if not Admin.query.first():
        db.session.add(Admin(
            email='admin@placement.com',
            password=generate_password_hash('admin123'),
            name='Super Admin'
        ))
        db.session.commit()
        print("Done! Admin: admin@placement.com / admin123")
    else:
        print("Already initialized.")
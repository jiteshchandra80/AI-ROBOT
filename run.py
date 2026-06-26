import os
from app import create_app, db
from seed import seed_database

app = create_app()

if __name__ == '__main__':
    # Automatically initialize and seed DB if not present
    db_path = os.path.join(app.root_path, '..', 'instance', 'interview_coach.db')
    if not os.path.exists(db_path):
        print("Database not detected. Running tables creation and seeding...")
        with app.app_context():
            db.create_all()
            seed_database()
            
    port = int(os.environ.get('PORT', 5001))
    print(f"Starting AI Interview Coach on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=True)

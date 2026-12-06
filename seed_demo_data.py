"""Seed demo data once with: python seed_demo_data.py."""

from datetime import date

from werkzeug.security import generate_password_hash

from app import (
    Directors,
    Professors,
    Projects,
    Students,
    Teams,
    app,
    db,
)


DEMO_PASSWORD = 'Test@1234'
DEMO_COLLEGE_ID = 'DEMO101'


def ensure_record(model, primary_key, values, match_fields=()):
    record = db.session.get(model, primary_key)
    if record is not None:
        if any(getattr(record, field) != values[field] for field in match_fields):
            print(f"Skipped conflicting {model.__name__} record {primary_key}; left unchanged.")
            return None
        return record

    email = values.get('email')
    if email and model.query.filter_by(email=email).first():
        print(f"Skipped {model.__name__} record {primary_key}; email {email} is already in use.")
        return None

    record = model(**values)
    db.session.add(record)
    db.session.flush()
    print(f"Created {model.__name__} record {primary_key}.")
    return record


def seed_demo_data():
    db.create_all()

    director = ensure_record(
        Directors,
        DEMO_COLLEGE_ID,
        {
            'clg_id': DEMO_COLLEGE_ID,
            'clg_name': 'Demo Institute of Technology',
            'director_name': 'Avery Morgan',
            'email': 'director@example.com',
            'password_hash': generate_password_hash(DEMO_PASSWORD),
        },
        match_fields=('email',),
    )
    if director is None:
        print('Skipped demo faculty, students, teams, and projects because the demo college conflicts.')
        return

    professor = ensure_record(
        Professors,
        'DEMO-PROF',
        {
            'prof_id': 'DEMO-PROF',
            'prof_name': 'Jordan Lee',
            'gender': 'other',
            'email': 'professor@example.com',
            'clg_id': DEMO_COLLEGE_ID,
            'dept': 'cse',
            'doj': date(2020, 7, 1),
            'role': 'professor',
            'password_hash': generate_password_hash(DEMO_PASSWORD),
        },
        match_fields=('email', 'clg_id', 'role'),
    )
    ensure_record(
        Professors,
        'DEMO-HOD',
        {
            'prof_id': 'DEMO-HOD',
            'prof_name': 'Casey Patel',
            'gender': 'other',
            'email': 'hod@example.com',
            'clg_id': DEMO_COLLEGE_ID,
            'dept': 'cse',
            'doj': date(2018, 6, 15),
            'role': 'hod',
            'password_hash': generate_password_hash(DEMO_PASSWORD),
        },
        match_fields=('email', 'clg_id', 'role'),
    )

    students = [
        ('DEMO-STUDENT', 'Taylor Kim', 'student@example.com'),
        ('DEMO-STUDENT-2', 'Riley Shah', 'student2@example.com'),
        ('DEMO-STUDENT-3', 'Morgan Chen', 'student3@example.com'),
        ('DEMO-STUDENT-4', 'Jamie Garcia', 'student4@example.com'),
        ('DEMO-STUDENT-5', 'Alex Rivera', 'student5@example.com'),
    ]
    student_records = {}
    for student_id, name, email in students:
        student_records[student_id] = ensure_record(
            Students,
            student_id,
            {
                'stu_id': student_id,
                'stu_name': name,
                'gender': 'other',
                'email': email,
                'clg_id': DEMO_COLLEGE_ID,
                'dept': 'cse',
                'year_of_study': '3',
                'password_hash': generate_password_hash(DEMO_PASSWORD),
            },
            match_fields=('email', 'clg_id'),
        )

    team_id = 'DEMO-TEAM-001'
    team_members = ('DEMO-STUDENT', 'DEMO-STUDENT-2', 'DEMO-STUDENT-3', 'DEMO-STUDENT-4', 'DEMO-STUDENT-5')
    if all(student_records[student_id] is not None for student_id in team_members):
        team = ensure_record(
            Teams,
            team_id,
            {
                'team_id': team_id,
                'team_lead_id': team_members[0],
                'member_1': team_members[1],
                'member_2': team_members[2],
                'member_3': team_members[3],
                'member_4': team_members[4],
            },
            match_fields=('team_lead_id', 'member_1', 'member_2', 'member_3', 'member_4'),
        )
    else:
        team = None
        print('Skipped demo team because one or more demo student IDs conflict.')

    if team is not None and professor is not None:
        ensure_record(
            Projects,
            'DEMO-PROJECT-001',
            {
                'project_id': 'DEMO-PROJECT-001',
                'project_title': 'Campus Sustainability Dashboard',
                'team_id': team_id,
                'prof_id': 'DEMO-PROF',
                'description': 'A dashboard for tracking campus energy use and sustainability initiatives.',
                'progress': 'inprogress',
                'is_submitted': False,
                'is_approved': False,
            },
            match_fields=('team_id', 'prof_id', 'project_title'),
        )


def main():
    with app.app_context():
        try:
            seed_demo_data()
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        print('\nDemo login credentials (select the matching login type):')
        credentials = [
            ('Student', Students, 'DEMO-STUDENT', 'student'),
            ('Professor / Guide', Professors, 'DEMO-PROF', 'professor'),
            ('HOD / Guide', Professors, 'DEMO-HOD', 'professor'),
            ('Director', Directors, DEMO_COLLEGE_ID, 'director'),
        ]
        for label, model, user_id, login_type in credentials:
            record = db.session.get(model, user_id)
            if record and record.verify_password(DEMO_PASSWORD):
                print(f'{label}: login type={login_type}, ID={user_id}, password={DEMO_PASSWORD}')


if __name__ == '__main__':
    main()

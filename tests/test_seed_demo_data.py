import unittest

from app import Directors, Professors, Projects, Students, Teams, app, db
from seed_demo_data import seed_demo_data


class DemoDataSeederTests(unittest.TestCase):
    def test_enabled_demos_seed_on_first_request_and_allow_login(self):
        app.config.update(
            TESTING=True,
            WTF_CSRF_ENABLED=False,
            SQLALCHEMY_DATABASE_URI='sqlite://',
            ENABLE_DEMO_ACCOUNTS=True,
        )
        app.extensions.pop('projectsphere_database_initialized', None)
        with app.app_context():
            db.drop_all()

        client = app.test_client()
        login_page = client.get('/login')
        self.assertEqual(login_page.status_code, 200)
        self.assertIn(b'Testing Credentials', login_page.data)

        response = client.post(
            '/login',
            data={
                'login_as': 'student',
                'id': 'DEMO-STUDENT',
                'password': 'Test@1234',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/')

        prediction = client.post(
            '/predict',
            data={
                'domain': 'Web Development',
                'difficulty': 'beginner',
                'skills': 'Python',
                'estimated_time': '10 hrs',
            },
        )
        self.assertEqual(prediction.status_code, 200)
        self.assertIn(b'Project Suggestion', prediction.data)

        invalid_prediction = client.post(
            '/predict',
            data={
                'domain': 'Web Development',
                'difficulty': 'beginner',
                'skills': 'Python',
                'estimated_time': 'ten hours',
            },
        )
        self.assertEqual(invalid_prediction.status_code, 200)
        self.assertIn(b'Enter a positive whole number of hours', invalid_prediction.data)

    def test_seed_is_idempotent_and_preserves_existing_records(self):
        app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI='sqlite://',
            ENABLE_DEMO_ACCOUNTS=True,
        )

        with app.app_context():
            db.drop_all()
            seed_demo_data()
            db.session.commit()
            self.assertLessEqual(
                len(db.session.get(Directors, 'DEMO101').password_hash),
                Directors.password_hash.property.columns[0].type.length,
            )

            initial_counts = (
                Directors.query.count(),
                Professors.query.count(),
                Students.query.count(),
                Teams.query.count(),
                Projects.query.count(),
            )
            director = db.session.get(Directors, 'DEMO101')
            director.director_name = 'Existing Director Name'
            db.session.commit()

            seed_demo_data()
            db.session.commit()

            project = db.session.get(Projects, 'DEMO-PROJECT-001')
            self.assertEqual(
                initial_counts,
                (
                    Directors.query.count(),
                    Professors.query.count(),
                    Students.query.count(),
                    Teams.query.count(),
                    Projects.query.count(),
                ),
            )
            self.assertEqual(director.director_name, 'Existing Director Name')
            self.assertEqual(project.team.team_lead.stu_id, 'DEMO-STUDENT')
            self.assertEqual(project.professor.prof_id, 'DEMO-PROF')
            self.assertEqual(project.team.member_4_student.stu_id, 'DEMO-STUDENT-5')
            self.assertEqual(Teams.query.filter_by(team_id='DEMO-TEAM-001').count(), 1)


if __name__ == '__main__':
    unittest.main()

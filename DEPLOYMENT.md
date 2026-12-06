# Vercel deployment

Set `SECRET_KEY` and `DATABASE_URL` (or `POSTGRES_URL`) in the Vercel project environment. Use a persistent PostgreSQL database.

After installing the project requirements, seed the configured database once:

```powershell
$env:DATABASE_URL = "<the PostgreSQL URL configured in Vercel>"
.\venv\Scripts\python.exe seed_demo_data.py
```

The script creates missing tables and demo records, preserves existing records, and can be run again safely.

Demo sign-ins use password `Test@1234`:

| Account | Login type | ID |
| --- | --- | --- |
| Student | Student | `DEMO-STUDENT` |
| Professor | Guide | `DEMO-PROF` |
| HOD | Guide | `DEMO-HOD` |
| Director | Director | `DEMO101` |

Five students, one team, and one project are seeded. Demo credentials are hidden on Vercel unless `ENABLE_DEMO_ACCOUNTS=true` is explicitly set.

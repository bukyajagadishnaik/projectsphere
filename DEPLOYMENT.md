# Vercel deployment

Set `SECRET_KEY` and `DATABASE_URL` (or `POSTGRES_URL`) in the Vercel project environment. Use a persistent PostgreSQL database.

After deploying, set `ENABLE_DEMO_ACCOUNTS=true` and redeploy. On the first request, the app creates missing tables and seeds missing demo records without replacing existing rows.

To seed manually instead, run:

```powershell
$env:DATABASE_URL = "<the PostgreSQL URL configured in Vercel>"
.\venv\Scripts\python.exe seed_demo_data.py
```

The script creates missing tables and demo records, preserves existing records, and can be run again safely. If you seed manually, use the same persistent database URL configured in Vercel.

Demo sign-ins use password `Test@1234`:

| Account | Login type | ID |
| --- | --- | --- |
| Student | Student | `DEMO-STUDENT` |
| Professor | Guide | `DEMO-PROF` |
| HOD | Guide | `DEMO-HOD` |
| Director | Director | `DEMO101` |

Five students, one team, and one project are seeded. Demo credentials are hidden on Vercel unless `ENABLE_DEMO_ACCOUNTS=true` is explicitly set.

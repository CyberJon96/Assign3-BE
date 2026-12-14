# Investments API

This Django API stores customer contact details, investments, and stocks. A
regular signed-in user can access records only for customers assigned to that
user. Superusers can review all records. New customers are always assigned to
the caller; an API request cannot choose a different agent or attach an
investment or stock to someone else's customer.

## Configuration

Set `DJANGO_SECRET_KEY` to a unique, long random value in the hosting
environment before starting Django. The old signing key was committed in this
public repository and must not be reused. Changing the key invalidates
existing sessions and signed tokens. Keep it outside Git, and review the host
for unexpected access if this project was ever deployed with real data.

For a fresh database, run `python manage.py migrate`. If an older deployment
already has the portfolio tables but no recorded portfolio migration, review
its schema and use Django's `migrate --fake-initial` only when it matches the
new initial migration. Do not drop existing tables to apply the migration.

Run the ownership tests with `python manage.py test portfolio` after installing
`requirements.txt` and setting `DJANGO_SECRET_KEY` in the environment. CORS
allows the assignment frontend and local development origins; it does not
replace API authentication.

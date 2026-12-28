# AI-Based Urban Expansion (Lahore): Sprint 1

Frontend: HTML, CSS, JavaScript, Leaflet 1.9.4, geotiff.js 2.1.3. Backend: Python, Django 5.2, SQLite.

## Run with the backend
Needs Python 3.10 or newer. Open a terminal in this folder:

```
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```

Log in at http://127.0.0.1:8000/admin/ first, then open http://127.0.0.1:8000/. Run the tests with `py manage.py test`.

Without the backend, `index.html` also opens directly in Chrome or Edge.

## Backend progress
| Story | API | Status |
|---|---|---|
| AM-03 Log out | `POST /api/logout/` | Done |
| AM-07 Profile | `GET` and `POST /api/profile/` | Done |
| IP-03 Years | `GET /api/years/`, `GET /api/years/check/` | Done |
| Other Sprint 1 stories | | Frontend only |

## Demo accounts
| Role | Email | Password |
|---|---|---|
| Standard user | user@demo.pk | Demo@1234 |
| Administrator | admin@demo.pk | Admin@1234 |

## Sprint 1 user stories
| Story | Where to see it |
|---|---|
| AM-01 Create account | Sign Up page |
| AM-02 Log in | Sign In page |
| AM-03 Log out | Logout in the menu |
| AM-04 Reset password | Forgot password on the Sign In page |
| AM-05 Role-based access | User Management opens for the admin only |
| AM-06 Manage users | User Management |
| AM-07 Profile | Profile page |
| AM-08 Dashboard | First page after login |
| IP-01 Select Lahore zone | New Analysis, Study area list |
| IP-02 Draw boundary | New Analysis, Draw custom boundary (saved as GeoJSON) |
| IP-03 Select years | New Analysis, First year and Second year |
| IP-04 Upload image | New Analysis, step 2. Try `test-image/Test_Image_Lahore.tif` |

## Files
- `js/app.js`: all screens. The story number is written above each part.
- `js/geo.js`: GeoJSON boundary and GeoTIFF reading
- `js/model.js`: Lahore zones and the background map
- `config/`: Django settings and addresses
- `accounts/`: AM stories (backend)
- `studies/`: IP stories (backend)
- `js/api.js`: connects the frontend to Django
- `js/store.js`: accounts and projects, kept in the browser
- `css/style.css`: design

## Not done yet
- Only the stories marked Done above use SQLite. The others still keep data in the browser.
- Until AM-02 is connected, log in through `/admin/` to use the backend.
- `hashDemo` in `store.js` is not secure. Django must handle passwords.
- The password reset email is not sent. The page shows the link instead.
- The background map and the test image are generated, not real satellite images.

# AI-Based Urban Expansion (Lahore): Sprint 1 frontend

HTML, CSS and JavaScript, with Leaflet 1.9.4 and geotiff.js 2.1.3 included. No installation needed.

## Run
Open `index.html` in Chrome or Edge.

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
- `js/store.js`: accounts and projects, kept in the browser
- `css/style.css`: design

## Not done yet
- There is no backend. Data stays in the browser, not in SQLite.
- `hashDemo` in `store.js` is not secure. Django must handle passwords.
- The password reset email is not sent. The page shows the link instead.
- The background map and the test image are generated, not real satellite images.

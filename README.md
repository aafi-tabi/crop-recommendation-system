# Crop Recommendation System

![Python](https://img.shields.io/badge/Python-3.12%2B-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-API-009688) ![SQL Server](https://img.shields.io/badge/MS%20SQL%20Server-database-red) ![scikit-learn](https://img.shields.io/badge/scikit--learn-Random%20Forest-orange) ![Accuracy](https://img.shields.io/badge/test%20accuracy-99.55%25-brightgreen)

A web application that suggests suitable crops from soil and weather values. A farmer enters nitrogen (N), phosphorus (P), potassium (K), soil pH, temperature, humidity and rainfall. A machine learning model returns the **three highest-ranked crops with scores**. Agriculture experts can review each recommendation and add advice, and admins manage users and crops.

## Key features

- **Top-3 crop recommendation** from a Random Forest trained on 22 crops (99.55% test accuracy on the dataset).
- **Three roles** (farmer, expert, admin) with role-based access control.
- **Secure login**: bcrypt password hashes and JWT tokens (60 minutes).
- **Clear input validation**: every problem with the seven values is reported together.
- **Safe saving**: soil data, recommendation and crops are saved in one transaction, so nothing is half-saved.
- **Privacy**: a farmer can only open their own history.
- **Layered architecture**: routes, services and data access are separate and easy to test or replace.

## Architecture

```
Client (Swagger for now; React frontend to be added)
   |
   v
routes/    receive the request, check the role, return JSON
   |
   v
services/  validation and business rules (no SQL)
   |            \
   v             v
db/         ml/predict.py + model.joblib
   |
   v
SQL Server (db_CropRecommendation, six tables)
```

Each layer talks only to the layer next to it. Errors travel upward: a service raises `ValueError` or `PermissionError`, and the route turns it into an HTTP status (400, 401, 403, 404 or 409).

## Roles

| Role | Can do |
|---|---|
| Farmer | Request recommendations, view own history and expert advice |
| Expert | View all recommendations and add advice |
| Admin | Manage users (list, change role, delete) and crops (add, update, delete) |

New registrations are always farmers. An admin promotes users.

## Project structure

```
backend/
  main.py                   FastAPI app (CORS and router setup)
  db/                       Data Access Layer (all database code)
    database.py             connection and session
    models.py               SQLAlchemy models for the six tables
    user_queries.py         user functions
    crop_queries.py         crop functions
    soil_recommendation_queries.py   soil data and recommendation functions
    advice_queries.py       advice functions
  services/                 Business Logic Layer (rules, no SQL)
    auth_service.py         password hashing, register, login
    token_service.py        JWT create and read
    role_service.py         role check against the database
    validation_service.py   validation of the seven values
    model_service.py        connects the ML model to the backend
    recommendation_service.py   validate, predict, save
    history_service.py      farmer history
    expert_service.py       expert review of recommendations
    advice_service.py       expert advice rules
    admin_service.py        user and crop management
  routes/                   JSON API
    dependencies.py         login and role guard (require_roles)
    auth_routes.py          register and login
    recommendation_routes.py   recommend and history
    expert_routes.py        expert endpoints
    admin_routes.py         admin endpoints
  tests/                    pytest tests (temporary database)
DB/Schema.sql               database script (tables, rules, crops, sample users)
frontend/                   React frontend (to be added)
ml/
  Crop_recommendation.csv   dataset
  explore.py                checks the dataset
  train.py                  trains, compares and saves the model
  predict.py                validates input and returns the top 3 crops
  ranges.py                 allowed input ranges (defined once)
  model.joblib              saved model (created by train.py)
docs/                       diagrams and project documentation
```

## Status

| Part | Status |
|---|---|
| Documentation and diagrams | Done |
| Machine learning model | Done |
| Database (MS SQL Server) | Done |
| Data Access Layer | Done |
| Business Logic Layer (services) | Done |
| API routes (15 endpoints) | Done |
| API testing (Swagger, manual) | In progress |
| React frontend | Not started yet (the API is used through Swagger at `/docs`) |
| Automated tests | Started (user and crop management) |
| Deployment | To be added |

## Quick start

Requirements: Python 3.12 or newer, MS SQL Server, and ODBC Driver 18 for SQL Server.

1. **Create the database.** In SSMS create an empty database named `db_CropRecommendation`, then run `DB/Schema.sql`. Expect 22 crops and 3 sample users.
2. **Install the packages.**
   ```
   pip install fastapi uvicorn sqlalchemy pyodbc pandas scikit-learn joblib bcrypt pyjwt
   ```
3. **Set a secret key** (PowerShell, current terminal only):
   ```
   $env:SECRET_KEY = "put-a-long-random-text-here"
   ```
4. **Train the model** (only if `ml/model.joblib` is missing): `python ml/train.py`
5. **Start the server from the project root:**
   ```
   uvicorn main:app --app-dir backend --reload
   ```
6. Open `http://127.0.0.1:8000/docs`, call `POST /auth/login`, copy the `access_token`, click **Authorize** and paste it.

`DB/Schema.sql` also creates three sample users (admin, expert and farmer). Their emails and passwords are written in the comment above the user inserts in that script. Change or delete them before final submission.

## Machine learning model

### Dataset

- File: `ml/Crop_recommendation.csv`
- Source: "Crop Recommendation Dataset" by Atharva Ingle on Kaggle: https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset
- License: Apache License 2.0. The dataset is used here unchanged for an educational project, and credit is given to its author.
- The dataset was built by combining rainfall, climate and fertilizer data available for India, so it reflects Indian conditions.
- 2,200 rows, 7 input columns and 1 label column, 22 crops.

| Column | Meaning | Min | Max |
|---|---|---|---|
| N | Nitrogen | 0 | 140 |
| P | Phosphorus | 5 | 145 |
| K | Potassium | 5 | 205 |
| temperature | Temperature (°C) | 8.83 | 43.68 |
| humidity | Relative humidity (%) | 14.26 | 99.98 |
| ph | Soil pH | 3.50 | 9.94 |
| rainfall | Rainfall (mm) | 20.21 | 298.56 |
| label | Crop name | | |

Checks made with `explore.py`:

- Missing values: none (all 2,200 rows complete).
- Duplicate rows: 0.
- Class balance: every crop has exactly 100 rows, so the classes are balanced.

The 22 crops: rice, maize, chickpea, kidneybeans, pigeonpeas, mothbeans, mungbean, blackgram, lentil, pomegranate, banana, mango, grapes, watermelon, muskmelon, apple, orange, papaya, coconut, cotton, jute, coffee.

### Method

1. The data is split into 80% training (1,760 rows) and 20% testing (440 rows). The split is stratified, so each crop has 80 training rows and 20 test rows. `random_state=42` makes the result repeatable.
2. A Decision Tree and a Random Forest are compared with 5-fold cross-validation on the training data only.
3. The model with the higher cross-validation score is trained on the full training set and evaluated once on the test set.
4. The chosen model is saved with `joblib` as `ml/model.joblib`.

### Results

Cross-validation (training data, 5 folds):

| Model | Mean accuracy | Std |
|---|---|---|
| Decision Tree | 0.9852 | 0.0075 |
| Random Forest | 0.9932 | 0.0043 |

The Random Forest (100 trees) was chosen. Its results on the 440 test rows:

| Metric | Value |
|---|---|
| Accuracy | 0.9955 (438 of 440 correct) |
| Precision (macro average) | 0.9957 |
| Recall (macro average) | 0.9955 |

Only 2 test rows were wrong:

- One blackgram was predicted as maize.
- One rice was predicted as jute.

All other 20 crops were classified perfectly. The full classification report and confusion matrix are printed by `train.py`.

### How a recommendation is made

`predict_top3(values)` in `ml/predict.py`:

1. Calls `validate()`. It rejects a missing value, a non-numeric value or a value outside the allowed range, and returns the error messages. Nothing is predicted for invalid input.
2. If the input is valid, asks the model for the probability of every crop and returns the three highest.

Allowed input ranges:

| Value | Range |
|---|---|
| N, P | 0 to 200 |
| K | 0 to 250 |
| temperature | 0 to 50 |
| humidity | 0 to 100 |
| ph | 0 to 14 |
| rainfall | 0 to 400 |

Example outputs from `predict.py`:

```
Input: N=90, P=42, K=43, temperature=20.9, humidity=82, ph=6.5, rainfall=202.9
{'ok': True, 'recommendations': [{'crop': 'rice', 'score': 0.9},
                                 {'crop': 'jute', 'score': 0.1},
                                 {'crop': 'pomegranate', 'score': 0.0}]}

Input with rainfall missing
{'ok': False, 'errors': ['rainfall is missing.']}

Input with pH 15
{'ok': False, 'errors': ['ph must be a between 0 and 14.']}
```

### How to run

Run all commands from the project root (the scripts use paths such as `ml/model.joblib`).

```
pip install pandas scikit-learn joblib
python ml/explore.py     # check the dataset
python ml/train.py       # train, compare and save ml/model.joblib
python ml/predict.py     # run three example predictions
```

`train.py` needs Python 3.12 or newer, because it uses the same quote type inside an f-string.

### Limits

- This is an educational prototype. The recommendation is initial advice only and does not replace an agriculture expert.
- The model learned from one public dataset of 2,200 rows. It can only recommend the 22 crops in that dataset.
- The score is the share of trees in the Random Forest that voted for a crop. It shows how sure the model is. It is not a chance of a good harvest or a yield.
- The test accuracy of 99.55% is very high because the crops in this dataset have clearly separated value ranges. Results on real farm data, other regions or other seasons may be lower. Test accuracy on the same dataset should not be taken as real-world accuracy.
- The model does not use soil type, season, location, market price or crop history.
- The values must be entered by the user. Nothing is read from sensors or weather services.
- The input ranges in `ranges.py` are set by the developers. They are wider than the dataset's own ranges, so a value inside the allowed range can still be unlike anything the model saw during training.

## Tests

The tests cover user and crop management. They use a temporary SQLite database in memory, so your SQL Server data is not changed. Install the project packages first, then run from the project root:

```
pip install pytest
python -m pytest backend/tests -v
```

SQLite does not enforce every SQL Server rule, so these tests check the service rules, not the database constraints.

## Database

- Database: MS SQL Server, database name `db_CropRecommendation`.
- Script: `DB/Schema.sql` (run it in SSMS; it recreates the six tables, adds the 22 crops and three sample users).
- Six tables: `tbl_Users`, `tbl_SoilData`, `tbl_Recommendations`, `tbl_Crops`, `tbl_RecommendationCrops`, `tbl_Advice`.
- Rules in the database: primary keys, foreign keys, UNIQUE rules (user email, crop name, one recommendation per soil record, one row per crop in a recommendation), and CHECK rules (role, pH 0 to 14, humidity 0 to 100, score 0 to 1).
- Deleting a recommendation also deletes its advice and saved crops. A user or crop that is already in use cannot be deleted.
- The crop rows in `tbl_Crops` must match the model's crop labels exactly.

## Backend

### Technology

| Part | Choice |
|---|---|
| Language | Python |
| Web framework | FastAPI, run with Uvicorn |
| Database access | SQLAlchemy with pyodbc (ODBC Driver 18) |
| Passwords | bcrypt (stored only as hashes) |
| Login tokens | JWT (PyJWT), valid for 60 minutes |
| ML | scikit-learn model loaded with joblib |

### Data Access Layer (`backend/db`)

This is the only place that contains database code.

- `database.py` connects to `db_CropRecommendation` with Windows authentication. `get_db()` gives one session per request and always closes it afterwards.
- `models.py` has one class for each table, using the same table and column names as the database.
- `user_queries.py`: create user, find by email, find by id, list, change role, delete, check whether a user has saved data.
- `crop_queries.py`: add, update, delete, list, find by name, check whether a crop is in use.
- `soil_recommendation_queries.py`: save a recommendation, list recommendations (by farmer or all), get one recommendation with its crops and scores. Saving uses one transaction.
- `advice_queries.py`: save advice, list advice of one recommendation.

### Business Logic Layer (`backend/services`)

These files contain the rules. They never write SQL.

| File | What it does |
|---|---|
| `auth_service.py` | Hashes passwords. Register always creates a farmer and refuses a used email. Login gives the same error for a wrong email or a wrong password. |
| `token_service.py` | Creates and reads the JWT. The secret key comes from the `SECRET_KEY` environment variable. |
| `role_service.py` | Reads the token and allows only the roles listed for a feature. A wrong role gets 403. |
| `validation_service.py` | Checks that the seven values are present, numeric, finite and in range, and lists every problem at once. |
| `model_service.py` | Uses the saved model to return the top three crops with scores. |
| `recommendation_service.py` | Validates, predicts, looks up the crop ids, saves everything in one transaction and returns the result. |
| `history_service.py` | Returns a farmer's own recommendations, and one entry with its crops and expert advice. |
| `expert_service.py` | Lists all recommendations and returns one with its advice for review. |
| `advice_service.py` | Accepts advice only if it is not empty, is at most 2000 characters, and the recommendation exists. |
| `admin_service.py` | Lists users, changes roles, deletes users, and adds, updates and deletes crops. Refuses to delete a user or crop that is in use. |

## API reference

Protected endpoints need the header `Authorization: Bearer <token>`.

| Method | URL | Role | What it does |
|---|---|---|---|
| POST | `/auth/register` | public | Creates a farmer account |
| POST | `/auth/login` | public | Returns an access token and the role |
| POST | `/recommend` | farmer | Validates the seven values and returns the top 3 crops |
| GET | `/history` | farmer | Lists own recommendations, newest first |
| GET | `/history/{id}` | farmer | One own recommendation with crops and advice |
| GET | `/expert/recommendations` | expert | Lists all recommendations |
| GET | `/expert/recommendations/{id}` | expert | One recommendation with crops and advice |
| POST | `/expert/recommendations/{id}/advice` | expert | Adds advice |
| GET | `/admin/users` | admin | Lists users (no passwords) |
| PUT | `/admin/users/{id}/role` | admin | Changes a role |
| DELETE | `/admin/users/{id}` | admin | Deletes a user who has no data |
| GET | `/admin/crops` | admin | Lists crops |
| POST | `/admin/crops` | admin | Adds a crop |
| PUT | `/admin/crops/{id}` | admin | Updates a crop |
| DELETE | `/admin/crops/{id}` | admin | Deletes an unused crop |

Example request for `POST /recommend`:

```json
{"n": 90, "p": 42, "k": 43, "ph": 6.5, "temperature": 20.9, "humidity": 82, "rainfall": 202.9}
```

Status codes: 200 success, 400 invalid input, 401 not logged in or invalid token, 403 wrong role, 404 not found, 409 item in use.

## Security

- Passwords are stored only as bcrypt hashes.
- A token holds the user id, the role and an expiry.
- The user id always comes from the token, never from the request body.
- Login gives the same message for a wrong email and a wrong password.
- Set `SECRET_KEY` before deployment. If it is missing, a development default is used.
- Remove the sample users or change their passwords before submitting or deploying.
- No `.env` file is committed. Keep secrets in environment variables.

## Backend notes and limits

- Start the server from the project root, because the model is loaded from the path `ml/model.joblib`.
- The model is loaded once, when the server starts (about 6 seconds). Each prediction then takes about 0.02 to 0.08 seconds.
- Crop names in `tbl_Crops` must match the model's labels exactly. If an admin renames a crop, recommendations for that crop will fail.
- The Python models do not repeat every database rule. SQL Server enforces them, so create the tables with `DB/Schema.sql`, not from the Python models.
- The database connection uses Windows authentication on `localhost`. Change `backend/db/database.py` for another server.
- The input ranges are defined once, in `ml/ranges.py`.

## Still to do

- React frontend (login, soil form, results, history, expert and admin pages).
- More automated tests (recommendation, history, advice and API routes).
- Deployment.

## Credits

Dataset: "Crop Recommendation Dataset" by Atharva Ingle (Kaggle, Apache License 2.0). This is an educational project. Recommendations are initial advice only and do not replace an agriculture expert.

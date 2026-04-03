# 🍳 RecipeCraft — Flask Recipe Sharing Website

A full-featured recipe sharing web app built with Python Flask, SQLite, and Bootstrap 5.

---

## ✅ Tech Stack

| Layer       | Tech                              |
|-------------|-----------------------------------|
| Backend     | Python Flask                      |
| Database    | SQLite + SQLAlchemy ORM           |
| Auth        | Flask-Login + Werkzeug hashing    |
| Forms       | Flask-WTF + WTForms               |
| Frontend    | HTML, CSS, Bootstrap 5, DM Sans   |

---

## 📁 Project Structure

```
recipe_sharing_flask/
├── app.py                  ← Main Flask app & routes
├── config.py               ← App configuration
├── models.py               ← SQLAlchemy models
├── forms.py                ← WTForms form classes
├── requirements.txt        ← Python dependencies
├── README.md
├── static/
│   ├── css/
│   │   └── style.css       ← Custom stylesheet
│   └── uploads/
│       └── images/         ← Uploaded recipe images
└── templates/
    ├── base.html           ← Base layout + navbar + footer
    ├── index.html          ← Home page with search
    ├── register.html       ← Registration form
    ├── login.html          ← Login form
    ├── add_recipe.html     ← Add new recipe form
    ├── edit_recipe.html    ← Edit existing recipe
    ├── recipe_detail.html  ← Full recipe view
    ├── profile.html        ← User profile + their recipes
    ├── category.html       ← Recipes filtered by category
    └── error.html          ← 403 / 404 error pages
```

---

## 🚀 Setup Instructions (Step by Step)

### Step 1 — Clone / Download the project

```bash
# If you have git:
git clone <repo-url>
cd recipe_sharing_flask

# Or just unzip the folder and enter it:
cd recipe_sharing_flask
```

---

### Step 2 — Create a Python virtual environment

```bash
# macOS / Linux:
python3 -m venv venv
source venv/bin/activate

# Windows (Command Prompt):
python -m venv venv
venv\Scripts\activate
```

You'll see `(venv)` in your terminal when active.

---

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

---

### Step 4 — Create the uploads directory

```bash
mkdir -p static/uploads/images
```

On Windows:
```cmd
mkdir static\uploads\images
```

---

### Step 5 — Initialize the database

```bash
flask --app app db-init
```

Or simply run the app once — tables are created automatically on first run:

```bash
python app.py
```

---

### Step 6 — Seed sample data (optional but recommended)

This creates a demo user + 6 sample recipes:

```bash
flask --app app seed
```

---

### Step 7 — Run the app

```bash
python app.py
```

Or with Flask CLI:
```bash
flask --app app run --debug
```

Open your browser at: **http://127.0.0.1:5000**

---

## 🔑 Demo Login Credentials

After running `flask --app app seed`:

| Field    | Value               |
|----------|---------------------|
| Email    | demo@recipes.com    |
| Password | demo1234            |

---

## ✨ Features

- 🏠 **Home Page** — Latest recipes, search by title or ingredient
- 🔐 **Auth** — Register, login, logout with flash messages
- 🍽️ **CRUD** — Add, view, edit, delete recipes (owner only)
- 🗂️ **Categories** — Breakfast, Lunch, Dinner, Desserts, Snacks, Drinks
- 👤 **Profile** — See your own recipes + manage them
- 📸 **Image Upload** — Upload recipe photos (jpg, png, gif, webp)
- 📱 **Responsive** — Mobile-friendly Bootstrap 5 layout

---

## 🛠️ Common Issues

**ModuleNotFoundError** → Make sure your virtualenv is activated and you ran `pip install -r requirements.txt`

**Permission denied on uploads/** → Run `chmod 777 static/uploads/images` (Linux/Mac)

**Port already in use** → Run `flask run --port 5001`

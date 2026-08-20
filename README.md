# 🍳 Recipe Book App -- https://recipe-book-app-two-iota.vercel.app/

A full-featured Django recipe sharing platform with user authentication, CRUD operations, image uploads, search, filtering, likes, and favorites.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔐 **Authentication** | Register, Login, Logout |
| 📝 **CRUD Recipes** | Create, Read, Update, Delete |
| 🖼️ **Image Upload** | Upload a photo for each recipe |
| 🔍 **Search** | Search by title, description, or ingredients |
| 🏷️ **Categories** | Breakfast, Lunch, Dinner, Dessert, and more |
| ❤️ **Likes** | Like recipes (AJAX, no page reload) |
| 🔖 **Favorites** | Save recipes to your collection |
| 📄 **Pagination** | 9 recipes per page |
| 🎨 **Responsive UI** | Mobile-first Bootstrap 5 design |
| 🔥 **Featured Recipes** | Most-liked recipes section on homepage |

---

## 🚀 Quick Setup

### 1. Prerequisites
- Python 3.9+
- pip

### 2. Clone / Extract the project
```bash
cd recipebook
```

### 3. Create a virtual environment
```bash
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Run database migrations
```bash
python manage.py migrate
```

### 6. Seed sample data (optional but recommended)
```bash
python manage.py seed_data
```
This creates:
- 8 recipe categories
- 1 demo user (`demo` / `demo1234`)
- 6 sample recipes

### 7. Create a superuser (for admin panel)
```bash
python manage.py createsuperuser
```

### 8. Run the development server
```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## 🗂️ Project Structure

```
recipebook/
├── manage.py
├── requirements.txt
├── db.sqlite3                  ← auto-created after migrate
├── media/                      ← uploaded images
│   └── recipe_images/
│
├── recipebook/                 ← Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── recipes/                    ← Main app
    ├── models.py               ← Recipe, Category, Like, Favorite
    ├── views.py                ← All view logic
    ├── forms.py                ← RecipeForm, RegisterForm, SearchForm
    ├── urls.py                 ← URL routing
    ├── admin.py                ← Admin panel config
    ├── migrations/
    │   └── 0001_initial.py
    ├── management/
    │   └── commands/
    │       └── seed_data.py    ← Demo data seeder
    ├── static/
    │   └── recipes/
    │       └── css/
    │           └── style.css   ← Custom styles
    └── templates/
        └── recipes/
            ├── base.html
            ├── home.html
            ├── recipe_detail.html
            ├── recipe_form.html
            ├── recipe_confirm_delete.html
            ├── login.html
            ├── register.html
            ├── my_recipes.html
            ├── favorites.html
            └── partials/
                └── recipe_card.html
```

---

## 📡 URL Routes

| URL | View | Description |
|---|---|---|
| `/` | `home` | Homepage with recipe grid, search, filter |
| `/recipe/<id>/` | `recipe_detail` | Full recipe view |
| `/recipe/create/` | `recipe_create` | Create new recipe |
| `/recipe/<id>/edit/` | `recipe_edit` | Edit recipe |
| `/recipe/<id>/delete/` | `recipe_delete` | Delete recipe |
| `/recipe/<id>/like/` | `toggle_like` | AJAX like/unlike |
| `/recipe/<id>/favorite/` | `toggle_favorite` | AJAX save/unsave |
| `/my-recipes/` | `my_recipes` | User's own recipes |
| `/favorites/` | `favorites` | Saved recipes |
| `/register/` | `register_view` | Registration page |
| `/login/` | `login_view` | Login page |
| `/logout/` | `logout_view` | Logout |
| `/admin/` | Django Admin | Admin panel |

---

## 🗃️ Data Models

### `Category`
- `name` – Category name
- `icon` – Emoji icon

### `Recipe`
- `title`, `description`, `ingredients`, `instructions`
- `image` – ImageField (optional)
- `category` – FK to Category
- `author` – FK to User
- `prep_time`, `cook_time`, `servings`
- `created_at`, `updated_at` – auto timestamps

### `Like`
- `recipe` × `user` (unique together)

### `Favorite`
- `recipe` × `user` (unique together)

---

## 🔧 Configuration

Key settings in `recipebook/settings.py`:

```python
RECIPES_PER_PAGE = 9       # Recipes shown per page
MEDIA_ROOT = BASE_DIR / 'media'   # Upload location
```

For **production**, remember to:
1. Set `DEBUG = False`
2. Set a strong `SECRET_KEY`
3. Configure `ALLOWED_HOSTS`
4. Use a proper media file server (e.g., AWS S3)
5. Run `python manage.py collectstatic`

---

## 🎨 Design

Built with a warm, earthy editorial aesthetic:
- **Fonts**: Playfair Display (headings) + Lato (body)
- **Palette**: Cream, Terracotta, Sage, Warm Brown
- **UI**: Bootstrap 5 + custom CSS
- **Icons**: Bootstrap Icons

---

## 📸 Demo Credentials

After running `python manage.py seed_data`:

| Field | Value |
|---|---|
| Username | `demo` |
| Password | `demo1234` |

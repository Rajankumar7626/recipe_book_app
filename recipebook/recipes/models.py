from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='🍽️')

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


DEFAULT_CATEGORIES = [
    ('Breakfast', '🌅'),
    ('Lunch', '☀️'),
    ('Dinner', '🌙'),
    ('Dessert', '🍰'),
    ('Snacks', '🥨'),
    ('Drinks', '🥤'),
    ('Vegetarian', '🥗'),
    ('Quick & Easy', '⚡'),
]


def ensure_default_categories():
    """Populate default categories if none exist yet."""
    if not Category.objects.exists():
        Category.objects.bulk_create(
            [Category(name=name, icon=icon) for name, icon in DEFAULT_CATEGORIES]
        )


class Recipe(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    ingredients = models.TextField(help_text="Enter each ingredient on a new line")
    instructions = models.TextField(help_text="Enter each step on a new line")
    image = models.ImageField(upload_to='recipe_images/', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='recipes')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recipes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    prep_time = models.PositiveIntegerField(default=0, help_text="Prep time in minutes")
    cook_time = models.PositiveIntegerField(default=0, help_text="Cook time in minutes")
    servings = models.PositiveIntegerField(default=4)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('recipe_detail', kwargs={'pk': self.pk})

    @property
    def total_time(self):
        return self.prep_time + self.cook_time

    @property
    def ingredients_list(self):
        return [i.strip() for i in self.ingredients.split('\n') if i.strip()]

    @property
    def instructions_list(self):
        return [s.strip() for s in self.instructions.split('\n') if s.strip()]

    @property
    def likes_count(self):
        return self.likes.count()

    def is_liked_by(self, user):
        if user.is_authenticated:
            return self.likes.filter(user=user).exists()
        return False

    def is_favorited_by(self, user):
        if user.is_authenticated:
            return self.favorites.filter(user=user).exists()
        return False


class Like(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='liked_recipes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('recipe', 'user')

    def __str__(self):
        return f"{self.user.username} likes {self.recipe.title}"


class Favorite(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='favorites')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_recipes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('recipe', 'user')

    def __str__(self):
        return f"{self.user.username} favorited {self.recipe.title}"

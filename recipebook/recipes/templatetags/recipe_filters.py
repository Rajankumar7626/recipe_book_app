from django import template
from django.templatetags.static import static

register = template.Library()

CATEGORY_IMAGE_MAP = {
    'breakfast': 'recipes/images/breakfast.jpg',
    'lunch': 'recipes/images/lunch.jpg',
    'dinner': 'recipes/images/dinner.jpg',
    'dessert': 'recipes/images/dessert.jpg',
    'snacks': 'recipes/images/snacks.jpg',
    'drinks': 'recipes/images/drinks.jpg',
    'vegetarian': 'recipes/images/vegetarian.jpg',
    'quick & easy': 'recipes/images/quick_easy.jpg',
}


@register.filter
def is_liked_by(recipe, user):
    """Check if a recipe is liked by the given user."""
    return recipe.is_liked_by(user)


@register.filter
def is_favorited_by(recipe, user):
    """Check if a recipe is favorited by the given user."""
    return recipe.is_favorited_by(user)


@register.filter
def recipe_image_url(recipe):
    """Return uploaded recipe image URL or a static category fallback URL."""
    if getattr(recipe, 'image', None):
        return recipe.image.url
    cat_name = recipe.category.name.lower() if getattr(recipe, 'category', None) else ''
    return static(CATEGORY_IMAGE_MAP.get(cat_name, 'recipes/images/default.jpg'))

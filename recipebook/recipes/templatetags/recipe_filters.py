from django import template

register = template.Library()


@register.filter
def is_liked_by(recipe, user):
    """Check if a recipe is liked by the given user."""
    return recipe.is_liked_by(user)


@register.filter
def is_favorited_by(recipe, user):
    """Check if a recipe is favorited by the given user."""
    return recipe.is_favorited_by(user)

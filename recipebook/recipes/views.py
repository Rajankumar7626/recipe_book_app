from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse
from django.conf import settings
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .models import Recipe, Category, Like, Favorite, ensure_default_categories
from .forms import RecipeForm, RegisterForm, SearchForm


def home(request):
    recipes = Recipe.objects.select_related('author', 'category').annotate(
        like_count=Count('likes')
    )
    search_form = SearchForm(request.GET)

    query = request.GET.get('query', '')
    category_id = request.GET.get('category', '')

    if query:
        recipes = recipes.filter(
            Q(title__icontains=query) | Q(ingredients__icontains=query) |
            Q(description__icontains=query)
        )
    if category_id and category_id.isdigit():
        recipes = recipes.filter(category_id=int(category_id))

    # Order recipes to avoid pagination warning
    recipes = recipes.order_by('-created_at')

    paginator = Paginator(recipes, getattr(settings, 'RECIPES_PER_PAGE', 9))
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.annotate(recipe_count=Count('recipes')).filter(recipe_count__gt=0)
    featured = Recipe.objects.annotate(like_count=Count('likes')).order_by('-like_count')[:3]

    # liked recipe ids for the current user (used by templates to avoid calling methods)
    if request.user.is_authenticated:
        liked_ids = list(Like.objects.filter(user=request.user).values_list('recipe_id', flat=True))
    else:
        liked_ids = []

    return render(request, 'recipes/home.html', {
        'page_obj': page_obj,
        'search_form': search_form,
        'categories': categories,
        'featured': featured,
        'query': query,
        'selected_category': category_id,
        'total_recipes': Recipe.objects.count(),
        'liked_ids': liked_ids,
    })


def recipe_detail(request, pk):
    recipe = get_object_or_404(
        Recipe.objects.select_related('author', 'category').annotate(like_count=Count('likes')),
        pk=pk
    )
    related = Recipe.objects.filter(category=recipe.category).exclude(pk=pk)[:4]
    is_liked = recipe.is_liked_by(request.user)
    is_favorited = recipe.is_favorited_by(request.user)

    return render(request, 'recipes/recipe_detail.html', {
        'recipe': recipe,
        'related': related,
        'is_liked': is_liked,
        'is_favorited': is_favorited,
    })


def _save_recipe_safely(request, recipe):
    """Save a recipe, falling back without image if storage is read-only."""
    try:
        recipe.save()
    except OSError:
        recipe.image = None
        recipe.save()
        messages.warning(
            request,
            'Recipe saved, but image upload is not supported on this read-only host—a default photo is shown instead.',
        )


@login_required
def recipe_create(request):
    ensure_default_categories()
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            _save_recipe_safely(request, recipe)
            messages.success(request, f'🎉 "{recipe.title}" has been published!')
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm()
    return render(request, 'recipes/recipe_form.html', {'form': form, 'action': 'Create'})


@login_required
def recipe_edit(request, pk):
    ensure_default_categories()
    recipe = get_object_or_404(Recipe, pk=pk)
    if recipe.author != request.user:
        messages.error(request, 'You can only edit your own recipes.')
        return redirect('recipe_detail', pk=pk)

    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            edited_recipe = form.save(commit=False)
            _save_recipe_safely(request, edited_recipe)
            messages.success(request, f'✅ "{edited_recipe.title}" has been updated!')
            return redirect('recipe_detail', pk=edited_recipe.pk)
    else:
        form = RecipeForm(instance=recipe)
    return render(request, 'recipes/recipe_form.html', {'form': form, 'action': 'Edit', 'recipe': recipe})


@login_required
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if recipe.author != request.user:
        messages.error(request, 'You can only delete your own recipes.')
        return redirect('recipe_detail', pk=pk)
    if request.method == 'POST':
        title = recipe.title
        recipe.delete()
        messages.success(request, f'🗑️ "{title}" has been deleted.')
        return redirect('home')
    return render(request, 'recipes/recipe_confirm_delete.html', {'recipe': recipe})


@login_required
def my_recipes(request):
    recipes = Recipe.objects.filter(author=request.user).annotate(like_count=Count('likes'))
    liked_ids = list(Like.objects.filter(user=request.user).values_list('recipe_id', flat=True))
    return render(request, 'recipes/my_recipes.html', {'recipes': recipes, 'liked_ids': liked_ids})


@login_required
def favorites(request):
    favorite_recipes = Recipe.objects.filter(
        favorites__user=request.user
    ).annotate(like_count=Count('likes'))
    liked_ids = list(Like.objects.filter(user=request.user).values_list('recipe_id', flat=True))
    return render(request, 'recipes/favorites.html', {'recipes': favorite_recipes, 'liked_ids': liked_ids})


@require_POST
@login_required
def toggle_like(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    like, created = Like.objects.get_or_create(recipe=recipe, user=request.user)
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
    return JsonResponse({'liked': liked, 'count': recipe.likes.count()})


@require_POST
@login_required
def toggle_favorite(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    fav, created = Favorite.objects.get_or_create(recipe=recipe, user=request.user)
    if not created:
        fav.delete()
        favorited = False
    else:
        favorited = True
    return JsonResponse({'favorited': favorited})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to Recipe Book, {user.username}! 🍳')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'recipes/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}! 👋')
            next_url = request.GET.get('next', '')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'recipes/login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out. See you soon!')
    return redirect('home')

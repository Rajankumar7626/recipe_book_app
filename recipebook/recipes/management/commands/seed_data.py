"""
Management command to seed the database with sample data.
Run: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from recipes.models import Category, Recipe


CATEGORIES = [
    ('Breakfast', '🌅'),
    ('Lunch', '☀️'),
    ('Dinner', '🌙'),
    ('Dessert', '🍰'),
    ('Snacks', '🥨'),
    ('Drinks', '🥤'),
    ('Vegetarian', '🥗'),
    ('Quick & Easy', '⚡'),
]

SAMPLE_RECIPES = [
    {
        'title': 'Classic Fluffy Pancakes',
        'description': 'Light and fluffy American-style pancakes perfect for a lazy Sunday morning. Serve with maple syrup and fresh berries.',
        'ingredients': '2 cups all-purpose flour\n2 tablespoons sugar\n2 teaspoons baking powder\n1/2 teaspoon salt\n2 large eggs\n1 3/4 cups milk\n3 tablespoons melted butter\n1 teaspoon vanilla extract',
        'instructions': 'Mix dry ingredients (flour, sugar, baking powder, salt) in a large bowl.\nIn another bowl, whisk together eggs, milk, melted butter and vanilla.\nPour wet ingredients into dry and stir until just combined (some lumps are fine).\nHeat a griddle or pan over medium heat and lightly grease.\nPour 1/4 cup batter per pancake onto the griddle.\nCook until bubbles form on surface (about 2-3 minutes), then flip.\nCook other side 1-2 minutes until golden.\nServe immediately with maple syrup.',
        'prep_time': 10, 'cook_time': 20, 'servings': 4, 'category': 'Breakfast',
    },
    {
        'title': 'Creamy Tomato Pasta',
        'description': 'A rich and comforting pasta dish made with a velvety tomato cream sauce. Ready in under 30 minutes!',
        'ingredients': '400g pasta (penne or rigatoni)\n2 cans crushed tomatoes\n1 cup heavy cream\n1 onion, diced\n4 garlic cloves, minced\n2 tablespoons olive oil\n1 teaspoon dried oregano\nSalt and pepper to taste\nFresh basil leaves\nParmesan cheese',
        'instructions': 'Cook pasta according to package directions. Reserve 1 cup pasta water.\nHeat olive oil in a large pan over medium heat.\nSauté onion until softened, about 5 minutes.\nAdd garlic and cook for 1 minute more.\nAdd crushed tomatoes and oregano. Simmer 10 minutes.\nStir in heavy cream and simmer 5 more minutes.\nSeason with salt and pepper.\nToss with cooked pasta, adding pasta water to adjust consistency.\nServe topped with fresh basil and Parmesan.',
        'prep_time': 5, 'cook_time': 25, 'servings': 4, 'category': 'Dinner',
    },
    {
        'title': 'Avocado Toast with Poached Egg',
        'description': 'A nutritious and Instagram-worthy breakfast. Creamy avocado on crunchy toast topped with a perfectly poached egg.',
        'ingredients': '2 slices sourdough bread\n1 ripe avocado\n2 large eggs\n1 tablespoon white vinegar\nRed pepper flakes\nSalt and pepper\nLemon juice\nMicrogreens (optional)',
        'instructions': 'Toast the sourdough slices until golden and crispy.\nMash the avocado with lemon juice, salt and pepper.\nBring a pot of water to a gentle simmer. Add vinegar.\nCreate a gentle whirlpool and carefully crack each egg in.\nPoach for 3-4 minutes until whites are set but yolk is still runny.\nSpread mashed avocado generously on toast.\nTop each slice with a poached egg.\nSprinkle with red pepper flakes and microgreens.',
        'prep_time': 5, 'cook_time': 10, 'servings': 2, 'category': 'Breakfast',
    },
    {
        'title': 'Chocolate Lava Cake',
        'description': 'Decadent individual chocolate cakes with a molten gooey center. The ultimate chocolate lover dessert.',
        'ingredients': '200g dark chocolate\n100g butter\n4 eggs\n4 egg yolks\n200g powdered sugar\n60g all-purpose flour\nCocoa powder for dusting\nVanilla ice cream to serve',
        'instructions': 'Preheat oven to 220°C (425°F). Butter and dust 6 ramekins with cocoa powder.\nMelt chocolate and butter together in a double boiler.\nWhisk eggs, egg yolks, and powdered sugar until thick and creamy.\nFold chocolate mixture into egg mixture.\nFold in flour until just combined.\nFill ramekins 3/4 full.\nBake for 12-14 minutes until edges are firm but center wobbles slightly.\nLet cool 1 minute, then invert onto plates.\nServe immediately with vanilla ice cream.',
        'prep_time': 20, 'cook_time': 14, 'servings': 6, 'category': 'Dessert',
    },
    {
        'title': 'Greek Salad',
        'description': 'A refreshing Mediterranean salad bursting with fresh vegetables, olives, and creamy feta cheese.',
        'ingredients': '3 ripe tomatoes, chunked\n1 cucumber, chunked\n1 red onion, thinly sliced\n200g feta cheese\n100g Kalamata olives\n2 tablespoons olive oil\n1 tablespoon red wine vinegar\n1 teaspoon dried oregano\nSalt and pepper',
        'instructions': 'Combine tomatoes, cucumber, and red onion in a large bowl.\nAdd Kalamata olives.\nWhisk together olive oil, red wine vinegar, oregano, salt and pepper.\nPour dressing over salad and toss gently.\nTop with feta cheese (crumbled or as a block).\nFinish with an extra drizzle of olive oil and pinch of oregano.\nServe immediately or chill for 20 minutes.',
        'prep_time': 15, 'cook_time': 0, 'servings': 4, 'category': 'Lunch',
    },
    {
        'title': 'Mango Lassi',
        'description': 'A cooling and creamy Indian yogurt drink with ripe mango. Perfect for hot summer days or alongside spicy food.',
        'ingredients': '2 ripe mangoes, peeled and chopped\n2 cups plain yogurt\n1/2 cup milk\n2 tablespoons sugar (adjust to taste)\n1/4 teaspoon cardamom powder\nPinch of saffron (optional)\nIce cubes',
        'instructions': 'Place mango chunks in a blender.\nAdd yogurt, milk, and sugar.\nAdd cardamom powder and saffron if using.\nBlend until completely smooth and creamy.\nTaste and adjust sweetness if needed.\nAdd ice cubes and blend briefly.\nPour into tall glasses and serve immediately.\nGarnish with a pinch of cardamom or saffron strands.',
        'prep_time': 10, 'cook_time': 0, 'servings': 3, 'category': 'Drinks',
    },
]


class Command(BaseCommand):
    help = 'Seed the database with sample categories and recipes'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Seeding database...')

        # Create categories
        for name, icon in CATEGORIES:
            cat, created = Category.objects.get_or_create(name=name, defaults={'icon': icon})
            if created:
                self.stdout.write(f'  ✓ Created category: {icon} {name}')

        # Create demo user
        user, created = User.objects.get_or_create(
            username='demo',
            defaults={
                'email': 'demo@recipebook.com',
                'first_name': 'Demo',
                'last_name': 'Chef',
                'is_active': True,
            }
        )
        if created:
            user.set_password('demo1234')
            user.save()
            self.stdout.write(f'  ✓ Created demo user (username: demo, password: demo1234)')

        # Create sample recipes
        for data in SAMPLE_RECIPES:
            category_name = data.pop('category')
            category = Category.objects.get(name=category_name)
            recipe, created = Recipe.objects.get_or_create(
                title=data['title'],
                author=user,
                defaults={**data, 'category': category}
            )
            if created:
                self.stdout.write(f'  ✓ Created recipe: {recipe.title}')

        self.stdout.write(self.style.SUCCESS('\n✅ Database seeded successfully!'))
        self.stdout.write('\nYou can now:')
        self.stdout.write('  • Visit http://127.0.0.1:8000 to browse recipes')
        self.stdout.write('  • Log in with: demo / demo1234')
        self.stdout.write('  • Visit http://127.0.0.1:8000/admin (create superuser first)')

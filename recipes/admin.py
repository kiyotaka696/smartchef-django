from django.contrib import admin
from .models import Category, Product, SavedRecipe

admin.site.register([Category, Product, SavedRecipe])

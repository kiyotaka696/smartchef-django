from django.db import models


class SavedRecipe(models.Model):
    title = models.CharField("Атауы", max_length=200)
    ingredients = models.TextField("Өнімдер", help_text="әр жолға бір өнім")
    steps = models.TextField("Қадамдар", help_text="әр жолға бір қадам")
    minutes = models.PositiveIntegerField("Уақыт (мин)", default=30)
    tip = models.CharField("Кеңес", max_length=300, blank=True)
    previous = models.TextField("Алдыңғы нұсқа (JSON)", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    @property
    def ingredient_list(self):
        return [x for x in self.ingredients.splitlines() if x.strip()]

    @property
    def step_list(self):
        return [x for x in self.steps.splitlines() if x.strip()]


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    emoji = models.CharField(max_length=4, default="🥣")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=80)

    class Meta:
        ordering = ["name"]
        unique_together = ("category", "name")

    def __str__(self):
        return self.name

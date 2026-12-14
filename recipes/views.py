import json

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import ai
from .models import Category, Product, SavedRecipe


def _selected(request):
    return request.session.setdefault("picked", [])


def index(request):
    """Басты бет: өнімдерді жазу -> Gemini рецепті."""
    recipe, raw = None, request.POST.get("products", "") if request.method == "POST" else ""
    if request.method == "POST":
        items = [p.strip() for p in raw.replace("\n", ",").split(",") if p.strip()]
        if not items:
            messages.error(request, "Кемінде бір өнім жазыңыз.")
        else:
            try:
                recipe = ai.make_recipe(items)
                request.session["draft"] = recipe
            except ai.AIError as exc:
                messages.error(request, str(exc))
    elif request.GET.get("from") == "picked":
        raw = ", ".join(_selected(request))
    return render(request, "recipes/index.html", {"recipe": recipe, "raw": raw})


@require_POST
def save(request):
    draft = request.session.get("draft")
    if not draft:
        messages.error(request, "Сақтайтын рецепт жоқ — алдымен жасаңыз.")
        return redirect("index")
    obj = SavedRecipe.objects.create(
        title=draft["title"],
        ingredients="\n".join(draft["ingredients"]),
        steps="\n".join(draft["steps"]),
        minutes=draft.get("minutes") or 30,
        tip=draft.get("tip", ""),
    )
    request.session.pop("draft", None)
    messages.success(request, f"«{obj.title}» сақталды.")
    return redirect("saved")


def saved(request):
    return render(request, "recipes/saved.html", {"recipes": SavedRecipe.objects.all()})


def products(request):
    q = request.GET.get("q", "").strip()
    cats = Category.objects.prefetch_related("products")
    data = []
    for c in cats:
        items = c.products.filter(name__icontains=q) if q else c.products.all()
        if items:
            data.append((c, items))
    return render(request, "recipes/products.html", {"groups": data, "q": q, "picked": _selected(request)})


@require_POST
def toggle(request):
    name = request.POST.get("name", "")
    picked = _selected(request)
    if name in picked:
        picked.remove(name)
    elif name:
        picked.append(name)
    request.session.modified = True
    return redirect(request.POST.get("next") or "products")


@require_POST
def clear_picked(request):
    request.session["picked"] = []
    return redirect("products")


def cook(request, pk):
    r = get_object_or_404(SavedRecipe, pk=pk)
    return render(request, "recipes/cook.html", {"r": r})


@require_POST
def modify(request, pk):
    r = get_object_or_404(SavedRecipe, pk=pk)
    wish = request.POST.get("wish", "").strip()
    if not wish:
        messages.error(request, "Өтінішті жазыңыз.")
        return redirect("saved")
    cur = {"title": r.title, "minutes": r.minutes, "ingredients": r.ingredient_list,
           "steps": r.step_list, "tip": r.tip}
    try:
        new = ai.modify_recipe(cur, wish)
    except ai.AIError as exc:
        messages.error(request, str(exc))
        return redirect("saved")
    r.previous = json.dumps(cur, ensure_ascii=False)  # бір деңгей undo
    r.title, r.minutes, r.tip = new["title"], new["minutes"] or r.minutes, new.get("tip", "")
    r.ingredients, r.steps = "\n".join(new["ingredients"]), "\n".join(new["steps"])
    r.save()
    messages.success(request, "Рецепт өзгертілді. Ұнамаса — «Қайтару».")
    return redirect("saved")


@require_POST
def undo(request, pk):
    r = get_object_or_404(SavedRecipe, pk=pk)
    if not r.previous:
        messages.error(request, "Қайтаратын нұсқа жоқ.")
        return redirect("saved")
    old = json.loads(r.previous)
    r.title, r.minutes, r.tip = old["title"], old["minutes"], old["tip"]
    r.ingredients, r.steps, r.previous = "\n".join(old["ingredients"]), "\n".join(old["steps"]), ""
    r.save()
    messages.success(request, "Алдыңғы нұсқа қайтарылды.")
    return redirect("saved")

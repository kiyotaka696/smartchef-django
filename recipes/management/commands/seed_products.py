from django.core.management.base import BaseCommand
from recipes.models import Category, Product

DATA = {
    ("🥩", "Ет және құс"): ["тауық еті", "сиыр еті", "қой еті", "қуырылған фарш", "сосиска", "ветчина"],
    ("🥚", "Сүт және жұмыртқа"): ["жұмыртқа", "сүт", "ірімшік", "сары май", "қаймақ", "айран", "творог"],
    ("🥕", "Көкөніс"): ["қызанақ", "қияр", "картоп", "сәбіз", "пияз", "сарымсақ", "болгар бұрышы", "орамжапырақ"],
    ("🍎", "Жеміс"): ["алма", "банан", "лимон", "апельсин", "қара өрік", "құрма"],
    ("🍚", "Жарма және нан"): ["күріш", "кеспе", "ұн", "гречка", "нан", "сұлы"],
    ("🧂", "Дәмдеуіштер"): ["тұз", "қара бұрыш", "зире", "кинза", "укроп", "қызыл бұрыш"],
}


class Command(BaseCommand):
    help = "Өнімдер анықтамалығын толтырады"

    def handle(self, *a, **kw):
        n = 0
        for (emoji, name), items in DATA.items():
            c, _ = Category.objects.get_or_create(name=name, defaults={"emoji": emoji})
            for it in items:
                n += Product.objects.get_or_create(category=c, name=it)[1]
        self.stdout.write(f"Қосылды: {n}")

"""Желісіз тесттер: Gemini шақырылмайды (ai.modify_recipe алмастырылған)."""
from unittest import mock

from django.test import TestCase
from django.urls import reverse

from . import ai
from .models import SavedRecipe

NEW = {
    "title": "Жеңіл омлет",
    "minutes": 10,
    "ingredients": ["2 жұмыртқа", "тұз"],
    "steps": ["Жұмыртқаны шайқа", "Қуыр"],
    "tip": "Аз май қолдан",
}


class ModifyUndoTests(TestCase):
    def setUp(self):
        self.r = SavedRecipe.objects.create(
            title="Бастапқы омлет", ingredients="3 жұмыртқа\nірімшік", steps="Шайқа\nҚуыр\nСерві",
            minutes=15, tip="Ыстық бер",
        )

    def _state(self):
        r = SavedRecipe.objects.get(pk=self.r.pk)
        return (r.title, r.ingredients, r.steps, r.minutes, r.tip)

    def test_propose_accept_updates_recipe(self):
        with mock.patch.object(ai, "modify_recipe", return_value=NEW):
            self.client.post(reverse("modify", args=[self.r.pk]), {"wish": "жеңілірек"})
        self.assertEqual(self._state()[0], "Жеңіл омлет")
        self.assertTrue(SavedRecipe.objects.get(pk=self.r.pk).previous)

    def test_undo_restores_exact_original(self):
        before = self._state()
        with mock.patch.object(ai, "modify_recipe", return_value=NEW):
            self.client.post(reverse("modify", args=[self.r.pk]), {"wish": "жеңілірек"})
        self.client.post(reverse("undo", args=[self.r.pk]))
        self.assertEqual(self._state(), before)
        self.assertEqual(SavedRecipe.objects.get(pk=self.r.pk).previous, "")

    def test_undo_is_single_level(self):
        before = self._state()
        self.client.post(reverse("undo", args=[self.r.pk]))  # қайтаратыны жоқ
        self.assertEqual(self._state(), before)

    def test_ai_error_keeps_original(self):
        before = self._state()
        with mock.patch.object(ai, "modify_recipe", side_effect=ai.AIError("503")):
            self.client.post(reverse("modify", args=[self.r.pk]), {"wish": "жеңілірек"})
        self.assertEqual(self._state(), before)
        self.assertEqual(SavedRecipe.objects.get(pk=self.r.pk).previous, "")

    def test_empty_wish_does_not_call_ai(self):
        with mock.patch.object(ai, "modify_recipe") as m:
            self.client.post(reverse("modify", args=[self.r.pk]), {"wish": "   "})
        m.assert_not_called()

    def test_saved_list_and_cooking_mode_open(self):
        self.assertEqual(self.client.get(reverse("saved")).status_code, 200)
        self.assertEqual(self.client.get(reverse("cook", args=[self.r.pk])).status_code, 200)

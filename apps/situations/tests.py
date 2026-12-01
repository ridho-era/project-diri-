from django.test import TestCase
from django.urls import reverse

from apps.emotions.models import Emotion
from apps.situations.models import SituationCard, SituationEmotion


class PublicSituationTests(TestCase):
    def make_situation(self, *, title, slug, published):
        return SituationCard.objects.create(
            title=title,
            slug=slug,
            description=f"Deskripsi {title}.",
            is_published=published,
        )

    def test_situation_list_only_shows_published_cards(self):
        self.make_situation(title="Presentasi Uji", slug="presentasi-uji", published=True)
        self.make_situation(title="Draf Situasi", slug="draf-situasi", published=False)

        response = self.client.get(reverse("situations:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Presentasi Uji")
        self.assertNotContains(response, "Draf Situasi")

    def test_unpublished_situation_detail_returns_404(self):
        situation = self.make_situation(title="Situasi Privat", slug="situasi-privat", published=False)
        response = self.client.get(reverse("situations:detail", args=[situation.pk]))
        self.assertEqual(response.status_code, 404)

    def test_published_situation_shows_only_published_emotion_choices(self):
        situation = self.make_situation(title="Salah Paham Uji", slug="salah-paham-uji", published=True)
        published = Emotion.objects.create(
            name="Bingung Uji", slug="bingung-uji", description="Deskripsi.", is_published=True
        )
        draft = Emotion.objects.create(
            name="Emosi Draf Uji", slug="emosi-draf-uji", description="Deskripsi.", is_published=False
        )
        SituationEmotion.objects.create(situation=situation, emotion=published)
        SituationEmotion.objects.create(situation=situation, emotion=draft)

        response = self.client.get(reverse("situations:detail", args=[situation.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, published.name)
        self.assertNotContains(response, draft.name)

    def test_emotion_choices_are_browser_controls_not_a_submission_form(self):
        situation = self.make_situation(title="Kartu Interaksi", slug="kartu-interaksi", published=True)
        emotion = Emotion.objects.create(
            name="Takut Uji", slug="takut-uji", description="Deskripsi.", is_published=True
        )
        SituationEmotion.objects.create(situation=situation, emotion=emotion)

        response = self.client.get(reverse("situations:detail", args=[situation.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-emotion-choice")
        self.assertNotContains(response, 'name="emotion"')
        self.assertNotContains(response, 'name="emotion_choice"')
        self.assertContains(response, "Pilihanmu hanya digunakan sementara")

from django.test import TestCase
from django.urls import reverse

from apps.emotions.models import Emotion, EmotionStrategy
from apps.reflection.models import Strategy


class PublicEmotionTests(TestCase):
    def make_emotion(self, *, name, slug, published):
        return Emotion.objects.create(
            name=name,
            slug=slug,
            description=f"Materi edukasi {name}.",
            is_published=published,
        )

    def test_emotion_list_only_shows_published_content(self):
        self.make_emotion(name="Senang Uji", slug="senang-uji", published=True)
        self.make_emotion(name="Draf Uji", slug="draf-uji", published=False)

        response = self.client.get(reverse("emotions:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Senang Uji")
        self.assertNotContains(response, "Draf Uji")

    def test_unpublished_emotion_detail_returns_404(self):
        self.make_emotion(name="Emosi Draf", slug="emosi-draf", published=False)
        response = self.client.get(reverse("emotions:detail", args=["emosi-draf"]))
        self.assertEqual(response.status_code, 404)

    def test_published_emotion_detail_shows_educational_context(self):
        emotion = self.make_emotion(name="Cemas Ringan Uji", slug="cemas-ringan-uji", published=True)
        response = self.client.get(reverse("emotions:detail", args=[emotion.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, emotion.description)
        self.assertContains(response, "Setiap orang dapat merasakan hal berbeda")

    def test_related_unpublished_strategy_is_not_exposed(self):
        emotion = self.make_emotion(name="Kecewa Uji", slug="kecewa-uji", published=True)
        strategy = Strategy.objects.create(
            name="Strategi Draf Uji",
            slug="strategi-draf-uji",
            kind=Strategy.TYPE_PAUSE,
            summary="Ringkasan strategi.",
            is_published=False,
        )
        EmotionStrategy.objects.create(emotion=emotion, strategy=strategy)

        response = self.client.get(reverse("emotions:detail", args=[emotion.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, strategy.display_title)

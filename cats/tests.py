from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Cat, Tag


User = get_user_model()


class CatAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="owner", password="pass")
        self.tag = Tag.objects.create(name="Добрый", slug="kind")
        self.client.force_authenticate(self.user)

    def test_create_cat_with_tags(self):
        response = self.client.post(
            "/api/cats/",
            {
                "name": "Барсик",
                "age_months": 24,
                "sex": Cat.SEX_MALE,
                "breed": "Дворовый",
                "tag_ids": [self.tag.id],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Cat.objects.get().tags.count(), 1)

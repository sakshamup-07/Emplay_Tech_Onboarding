import json
from django.contrib.auth.models import User
from django.test import TestCase
from .models import Order


class OrderAPITest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123",
        )

    def test_unauthenticated_request_returns_401(self):
        response = self.client.get("/api/orders/")
        self.assertEqual(response.status_code, 401)

    def test_create_list_filter_update_and_delete_order(self):
        self.client.login(username="testuser", password="testpassword123")

        # 1. Create order (POST -> 201)
        create_res = self.client.post(
            "/api/orders/",
            data=json.dumps({
                "item_name": "Notebook",
                "quantity": 2,
                "unit_price": "15.00",
            }),
            content_type="application/json",
        )
        self.assertEqual(create_res.status_code, 201)
        order_id = create_res.json()["id"]

        # 2. List orders (GET -> 200)
        list_res = self.client.get("/api/orders/")
        self.assertEqual(list_res.status_code, 200)
        self.assertEqual(len(list_res.json()["orders"]), 1)

        # 3. Update status (PATCH -> 200)
        patch_res = self.client.patch(
            f"/api/orders/{order_id}/",
            data=json.dumps({"status": "paid"}),
            content_type="application/json",
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.json()["status"], "paid")

        # 4. Filter by status (GET ?status=paid -> 200)
        filter_res = self.client.get("/api/orders/?status=paid")
        self.assertEqual(filter_res.status_code, 200)
        self.assertEqual(len(filter_res.json()["orders"]), 1)

        # 5. Delete order (DELETE -> 200)
        delete_res = self.client.delete(f"/api/orders/{order_id}/")
        self.assertEqual(delete_res.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Order


@csrf_exempt
def orders_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    if request.method == "GET":
        orders = Order.objects.filter(user=request.user)

        status = request.GET.get("status")
        if status:
            orders = orders.filter(status=status)

        data = list(orders.values("id", "item_name", "quantity", "unit_price", "status"))
        return JsonResponse({"orders": data})

    if request.method == "POST":
        data = json.loads(request.body)
        order = Order.objects.create(
            user=request.user,
            item_name=data["item_name"],
            quantity=data.get("quantity", 1),
            unit_price=data["unit_price"],
        )
        return JsonResponse(
            {
                "id": order.id,
                "item_name": order.item_name,
                "quantity": order.quantity,
                "unit_price": str(order.unit_price),
                "status": order.status,
            },
            status=201,
        )


@csrf_exempt
def order_detail_view(request, order_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    try:
        order = Order.objects.get(id=order_id, user=request.user)
    except Order.DoesNotExist:
        return JsonResponse({"error": "Order not found"}, status=404)

    if request.method == "GET":
        return JsonResponse(
            {
                "id": order.id,
                "item_name": order.item_name,
                "quantity": order.quantity,
                "unit_price": str(order.unit_price),
                "status": order.status,
            }
        )

    if request.method == "PATCH":
        data = json.loads(request.body)
        if "status" in data:
            order.status = data["status"]
        if "quantity" in data:
            order.quantity = data["quantity"]
        order.save()
        return JsonResponse(
            {
                "id": order.id,
                "item_name": order.item_name,
                "quantity": order.quantity,
                "unit_price": str(order.unit_price),
                "status": order.status,
            }
        )

    if request.method == "DELETE":
        order.delete()
        return JsonResponse({"deleted": True, "id": order_id}, status=200)
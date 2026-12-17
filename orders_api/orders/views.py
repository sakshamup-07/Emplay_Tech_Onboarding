import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Order
from django.views.decorators.http import require_POST
from django.contrib.auth import authenticate, login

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
        try:
            data = json.loads(request.body)
            item_name = data["item_name"]
            unit_price = data["unit_price"]
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        except KeyError:    
            return JsonResponse({"error": "item_name and unit_price are required"}, status=400)

        order = Order.objects.create(
            user=request.user,
            item_name=item_name,
            quantity=data.get("quantity", 1),
            unit_price=unit_price,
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
    valid_statuses = {code for code, _ in Order._meta.get_field("status").choices}
    
    if request.method == "PATCH":
        data = json.loads(request.body)
        if "status" in data:
            new_status = data["status"]
            if new_status not in valid_statuses:
                return JsonResponse({"error": f"Invalid status. Valid statuses are: {', '.join(valid_statuses)}"}, status=400)
            order.status = new_status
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

@csrf_exempt
@require_POST
def api_login(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return JsonResponse({"error": "username and password are required"}, status=400)

    user = authenticate(request, username=username, password=password)
    if user is None:
        return JsonResponse({"error": "Invalid credentials"}, status=401)

    login(request, user)
    return JsonResponse({"message": "Logged in", "username": user.username}, status=200)
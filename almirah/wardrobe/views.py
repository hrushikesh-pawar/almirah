"""Wardrobe views.

Security rule: every query goes through `.for_user(request.user)` or
`get_object_or_404(..., owner=request.user)`. Another user's row is a 404, so the app
never confirms that it exists.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ItemForm
from .models import Category, Item


@login_required
def closet(request):
    items = Item.objects.for_user(request.user)
    show_retired = request.GET.get("show") == "retired"
    items = items.filter(retired=show_retired)

    category = request.GET.get("category", "")
    if category in Category.values:
        items = items.filter(category=category)
    else:
        category = ""

    return render(
        request,
        "wardrobe/closet.html",
        {
            "items": items,
            "categories": Category.choices,
            "active_category": category,
            "show_retired": show_retired,
            "nav": "closet",
        },
    )


@login_required
def item_create(request):
    form = ItemForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.owner = request.user
        item.save()
        messages.success(request, f"Added “{item.name}” to your closet.")
        if "add_another" in request.POST:
            return redirect("wardrobe:item_create")
        return redirect(item)
    return render(
        request, "wardrobe/item_form.html", {"form": form, "is_new": True, "nav": "closet"}
    )


@login_required
def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    return render(request, "wardrobe/item_detail.html", {"item": item, "nav": "closet"})


@login_required
def item_edit(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    form = ItemForm(request.POST or None, request.FILES or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Saved.")
        return redirect(item)
    return render(
        request,
        "wardrobe/item_form.html",
        {"form": form, "item": item, "is_new": False, "nav": "closet"},
    )


@login_required
@require_POST
def item_retire(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    item.retired = not item.retired
    item.save(update_fields=["retired", "updated_at"])
    messages.success(
        request,
        f"“{item.name}” retired." if item.retired else f"“{item.name}” is back in your closet.",
    )
    return redirect(item)


@login_required
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    if request.method == "POST":
        name = item.name
        item.delete()
        messages.success(request, f"Deleted “{name}”.")
        return redirect("wardrobe:closet")
    return render(request, "wardrobe/item_confirm_delete.html", {"item": item, "nav": "closet"})

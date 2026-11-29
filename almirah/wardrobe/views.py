"""Wardrobe views.

Security rule: every query goes through `.for_user(request.user)` or
`get_object_or_404(..., owner=request.user)`. Another user's row is a 404, so the app
never confirms that it exists.
"""

from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import F, Max
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .forms import ItemForm, OutfitLogForm
from .models import Category, Item, OutfitLog
from .services import logging_streak


@login_required
def closet(request):
    items = Item.objects.for_user(request.user)
    show_retired = request.GET.get("show") == "retired"
    items = items.filter(retired=show_retired).in_outfit_order()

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
    outfits = item.outfits.all()
    context = {
        "item": item,
        "times_worn": outfits.count(),
        "last_worn": outfits.aggregate(last=Max("date"))["last"],
        "nav": "closet",
    }
    return render(request, "wardrobe/item_detail.html", context)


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


# ---------- Daily outfit log ----------


def _streak(user) -> int:
    today = timezone.localdate()
    dates = (
        OutfitLog.objects.for_user(user)
        .filter(date__gte=today - timedelta(days=400))
        .values_list("date", flat=True)
    )
    return logging_streak(dates, today)


@login_required
def today(request):
    day = timezone.localdate()
    logs = OutfitLog.objects.for_user(request.user).prefetch_related("items")
    context = {
        "today": day,
        "todays_logs": logs.filter(date=day),
        "recent_logs": logs.filter(date__lt=day, date__gte=day - timedelta(days=6)),
        "item_count": Item.objects.for_user(request.user).filter(retired=False).count(),
        "streak": _streak(request.user),
        "nav": "today",
    }
    return render(request, "wardrobe/today.html", context)


def _picker_groups(form, selected_ids):
    """Items grouped by category, most recently worn first, for the tap-to-pick grid."""
    # Re-select by pk so the "last worn" aggregate isn't skewed by joins in the form's queryset.
    choice_ids = form.fields["items"].queryset.values("pk")
    items = (
        Item.objects.filter(pk__in=choice_ids)
        .annotate(last_worn=Max("outfits__date"))
        .order_by(F("last_worn").desc(nulls_last=True), "name")
    )
    groups = {value: [] for value in Category.values}
    for item in items:
        item.is_selected = str(item.pk) in selected_ids
        groups[item.category].append(item)
    labels = dict(Category.choices)
    return [(labels[cat], group) for cat, group in groups.items() if group]


def _render_log_form(request, form, log=None):
    selected_ids = {str(v) for v in (form["items"].value() or [])}
    context = {
        "form": form,
        "log": log,
        "groups": _picker_groups(form, selected_ids),
        "selected_count": len(selected_ids),
        "nav": "log",
    }
    return render(request, "wardrobe/log_form.html", context)


@login_required
def log_create(request):
    initial = {}
    try:
        requested = parse_date(request.GET.get("date", ""))
    except ValueError:  # well-formed but impossible, e.g. 2026-13-45
        requested = None
    if requested:
        initial["date"] = requested
    last = OutfitLog.objects.for_user(request.user).first()
    if last:
        initial["occasion"] = last.occasion  # most people repeat yesterday's occasion

    form = OutfitLogForm(request.POST or None, user=request.user, initial=initial)
    if request.method == "POST" and form.is_valid():
        log = form.save(commit=False)
        log.owner = request.user
        log.save()
        form.save_m2m()
        streak = _streak(request.user)
        suffix = f" {streak}-day streak!" if streak > 1 else ""
        messages.success(request, f"Outfit logged.{suffix}")
        return redirect("wardrobe:today")
    return _render_log_form(request, form)


@login_required
def log_edit(request, pk):
    log = get_object_or_404(OutfitLog, pk=pk, owner=request.user)
    form = OutfitLogForm(request.POST or None, instance=log, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Outfit updated.")
        return redirect("wardrobe:history")
    return _render_log_form(request, form, log)


@login_required
def log_delete(request, pk):
    log = get_object_or_404(OutfitLog, pk=pk, owner=request.user)
    if request.method == "POST":
        log.delete()
        messages.success(request, "Outfit log deleted.")
        return redirect("wardrobe:history")
    return render(request, "wardrobe/log_confirm_delete.html", {"log": log, "nav": "history"})


@login_required
def history(request):
    logs = OutfitLog.objects.for_user(request.user).prefetch_related("items")
    page = Paginator(logs, 20).get_page(request.GET.get("page"))
    return render(request, "wardrobe/history.html", {"page": page, "nav": "history"})

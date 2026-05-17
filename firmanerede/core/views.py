import html
import textwrap

from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render

from .models import Business, Category, District


def index(request):
    categories = Category.objects.annotate(business_count=Count("businesses"))
    latest_businesses = Business.objects.select_related("category", "district")[:6]

    return render(
        request,
        "index.html",
        {
            "categories": categories,
            "latest_businesses": latest_businesses,
        },
    )


def business_list(request, category_slug=None, district_slug=None):
    businesses = Business.objects.select_related("category", "district")
    categories = Category.objects.annotate(business_count=Count("businesses"))
    districts = District.objects.all()
    selected_category = None
    selected_district = None
    query = request.GET.get("q", "").strip()

    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        businesses = businesses.filter(category=selected_category)

    if district_slug:
        selected_district = get_object_or_404(District, slug=district_slug)
        businesses = businesses.filter(district=selected_district)

    if query:
        businesses = businesses.filter(
            Q(name__icontains=query)
            | Q(address__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
            | Q(district__name__icontains=query)
        )

    return render(
        request,
        "core/business_list.html",
        {
            "businesses": businesses,
            "categories": categories,
            "districts": districts,
            "selected_category": selected_category,
            "selected_district": selected_district,
            "query": query,
        },
    )


def business_detail(request, slug):
    business = get_object_or_404(
        Business.objects.select_related("category", "district"),
        slug=slug,
    )

    return render(
        request,
        "core/business_detail.html",
        {
            "business": business,
            "map_latitude": str(business.latitude),
            "map_longitude": str(business.longitude),
        },
    )


def business_cover(request, slug):
    business = get_object_or_404(
        Business.objects.select_related("category", "district"),
        slug=slug,
    )
    title_lines = _wrap_svg_text(business.name, width=22, max_lines=3)
    category = html.escape(business.category.name)
    district = html.escape(business.district.name)

    title_spans = []
    start_y = 118 if len(title_lines) == 1 else 96
    for index, line in enumerate(title_lines):
        title_spans.append(
            f'<text x="48" y="{start_y + index * 46}" class="title">{html.escape(line)}</text>'
        )

    initials = "".join(part[0] for part in business.name.split()[:2]).upper() or "FN"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" role="img" aria-label="{html.escape(business.name)} görseli">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0369a1"/>
      <stop offset="0.52" stop-color="#0f766e"/>
      <stop offset="1" stop-color="#ca8a04"/>
    </linearGradient>
    <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#020617" stop-opacity="0.24"/>
    </linearGradient>
  </defs>
  <rect width="640" height="360" fill="url(#bg)"/>
  <rect width="640" height="360" fill="url(#shade)"/>
  <circle cx="548" cy="74" r="92" fill="#ffffff" opacity="0.11"/>
  <circle cx="92" cy="306" r="128" fill="#ffffff" opacity="0.08"/>
  <rect x="40" y="36" width="104" height="104" rx="18" fill="#ffffff" opacity="0.18"/>
  <text x="92" y="100" text-anchor="middle" class="initials">{html.escape(initials[:3])}</text>
  <text x="48" y="230" class="meta">{category} · {district}</text>
  {"".join(title_spans)}
  <text x="48" y="312" class="source">Firma Nerede işletme kapağı</text>
  <style>
    .title {{ fill: #fff; font-family: Arial, sans-serif; font-size: 38px; font-weight: 800; letter-spacing: 0; }}
    .meta {{ fill: #e0f2fe; font-family: Arial, sans-serif; font-size: 20px; font-weight: 700; letter-spacing: 0; }}
    .source {{ fill: #f8fafc; font-family: Arial, sans-serif; font-size: 16px; font-weight: 700; opacity: 0.78; letter-spacing: 0; }}
    .initials {{ fill: #fff; font-family: Arial, sans-serif; font-size: 38px; font-weight: 900; letter-spacing: 0; }}
  </style>
</svg>"""
    return HttpResponse(svg, content_type="image/svg+xml")


def _wrap_svg_text(text, width, max_lines):
    lines = textwrap.wrap(text, width=width, break_long_words=False)[:max_lines]
    if not lines:
        return ["Firma Nerede"]
    if len(lines) == max_lines and len(" ".join(lines)) < len(text):
        lines[-1] = f"{lines[-1].rstrip('.')}..."
    return lines

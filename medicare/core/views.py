from xml.sax.saxutils import escape
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.db.utils import OperationalError, ProgrammingError
from core.models import Specialist, Hospital
from doctors.models import Doctor


def get_current_hospital(request):
    selected_slug = request.GET.get("hospital")
    hospital_id = request.session.get("hospital_id")
    hospital = None

    try:
        if selected_slug:
            hospital = Hospital.objects.filter(slug=selected_slug, is_active=True).first()
        elif hospital_id:
            hospital = Hospital.objects.filter(id=hospital_id, is_active=True).first()

        if not hospital:
            hospital = Hospital.objects.filter(is_active=True).order_by("name").first()

        if hospital:
            request.session["hospital_id"] = hospital.id
    except (OperationalError, ProgrammingError):
        return None

    return hospital


def home(request):
    current_hospital = get_current_hospital(request)

    try:
        specialists_qs = Specialist.objects.all()

        if current_hospital:
            # Only show departments/specialists of the selected hospital
            specialists_qs = specialists_qs.filter(hospital=current_hospital)

        specialists = list(specialists_qs)
        hospitals = list(Hospital.objects.filter(is_active=True).order_by("name"))
    except (OperationalError, ProgrammingError):
        specialists = []
        hospitals = []
        current_hospital = None

    return render(request, "core/home.html", {
        "specialists": specialists,
        "hospitals": hospitals,
        "current_hospital": current_hospital,
    })


def select_hospital(request, slug):
    """Patient selects a hospital — saves in session, redirects to home."""
    try:
        hospital = get_object_or_404(Hospital, slug=slug, is_active=True)
        request.session["hospital_id"] = hospital.id
    except Exception:
        pass
    return redirect("home")


def hospital_detail(request, slug):
    """Public page for a single hospital — shows info, doctors, specialists."""
    hospital = get_object_or_404(Hospital, slug=slug, is_active=True)
    doctors = Doctor.objects.filter(hospital=hospital).select_related('specialist').order_by('specialist__name', 'name')
    specialists = Specialist.objects.filter(hospital=hospital).order_by('name')
    hospitals = list(Hospital.objects.filter(is_active=True).order_by("name"))

    return render(request, "core/hospital_detail.html", {
        "hospital": hospital,
        "doctors": doctors,
        "specialists": specialists,
        "hospitals": hospitals,
        "current_hospital": hospital,
    })


def about(request):
    return render(request, "core/about.html")


def contact(request):
    if request.method == "POST":
        from django.contrib import messages
        messages.success(request, "Message sent successfully")
    return render(request, "core/contact.html")


def _absolute_seo_url(request, path):
    host = request.get_host()
    scheme = "https" if (request.is_secure() or "medixocare.in" in host or "onrender.com" in host) else request.scheme
    return f"{scheme}://{host}{path}"


def robots_txt(request):
    sitemap_url = _absolute_seo_url(request, reverse("sitemap_xml"))
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /superadmin/",
        "Disallow: /admin/",
        "Disallow: /patient_dashboard/",
        "Disallow: /doctor_dashboard/",
        "Disallow: /patient/",
        "Disallow: /ehr/",
        "Disallow: /doctor/",
        "Disallow: /payment/",
        "Disallow: /successfull/",
        "Disallow: /failed/",
        "Disallow: /booked_slots/",
        "Disallow: /check-media/",
        "Disallow: /login/",
        "Disallow: /register/",
        "Disallow: /verify-otp/",
        "Disallow: /complete-registration/",
        "Disallow: /complete-profile/",
        "Disallow: /patient_profile/",
        "Disallow: /edit_appointment/",
        "Disallow: /cancel_appointment/",
        "Disallow: /select_hospital/",
        f"Sitemap: {sitemap_url}",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


def sitemap_xml(request):
    today = timezone.localdate().isoformat()
    entries = [
        {"loc": _absolute_seo_url(request, reverse("home")), "lastmod": today, "changefreq": "daily", "priority": "1.0"},
        {"loc": _absolute_seo_url(request, reverse("about")), "lastmod": today, "changefreq": "monthly", "priority": "0.7"},
        {"loc": _absolute_seo_url(request, reverse("contact")), "lastmod": today, "changefreq": "monthly", "priority": "0.7"},
    ]

    try:
        for hospital in Hospital.objects.filter(is_active=True).exclude(slug__isnull=True).exclude(slug=""):
            entries.append({
                "loc": _absolute_seo_url(request, reverse("hospital_detail", kwargs={"slug": hospital.slug})),
                "lastmod": today,
                "changefreq": "weekly",
                "priority": "0.9",
            })

        for specialist in Specialist.objects.all():
            entries.append({
                "loc": _absolute_seo_url(request, reverse("specialist_doctors", kwargs={"id": specialist.id})),
                "lastmod": today,
                "changefreq": "weekly",
                "priority": "0.8",
            })

        for doctor in Doctor.objects.exclude(slug__isnull=True).exclude(slug=""):
            entries.append({
                "loc": _absolute_seo_url(request, reverse("doctor_profile", kwargs={"slug": doctor.slug})),
                "lastmod": today,
                "changefreq": "weekly",
                "priority": "0.8",
            })
    except (OperationalError, ProgrammingError):
        pass

    xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for item in entries:
        xml_parts.append(
            "  <url>"
            f"<loc>{escape(item['loc'])}</loc>"
            f"<lastmod>{item['lastmod']}</lastmod>"
            f"<changefreq>{item['changefreq']}</changefreq>"
            f"<priority>{item['priority']}</priority>"
            "</url>"
        )
    xml_parts.append("</urlset>")
    return HttpResponse("\n".join(xml_parts), content_type="application/xml; charset=utf-8")


def favicon_ico(request):
    return redirect(static("images/favicon.ico"), permanent=True)


def google_site_verification(request):
    return HttpResponse(
        "google-site-verification: googleaf6e80428ae4c3fe.html",
        content_type="text/html; charset=utf-8",
    )

from django.urls import path
from core.views import (
    home,
    about,
    contact,
    hospital_detail,
    robots_txt,
    sitemap_xml,
    favicon_ico,
    google_site_verification,
)

urlpatterns = [
    path("", home, name="home"),
    path("about/", about, name="about"),
    path("contact/", contact, name="contact"),
    path("hospital/<slug:slug>/", hospital_detail, name="hospital_detail"),
    path("robots.txt", robots_txt, name="robots_txt"),
    path("sitemap.xml", sitemap_xml, name="sitemap_xml"),
    path("favicon.ico", favicon_ico, name="favicon_ico"),
    path("googleaf6e80428ae4c3fe.html", google_site_verification, name="google_site_verification"),
]

from django.urls import path

from core.legal_views import (
    legal_page,
    legal_directory
)

from core.legal_content import POLICIES


app_name = "legal"

urlpatterns = [

    path(
        "legal/",
        legal_directory,
        name="directory"
    )

]

for slug in POLICIES:

    urlpatterns.append(

        path(

            f"{slug}/",

            legal_page,

            {"slug": slug},

            name=slug

        )

    )


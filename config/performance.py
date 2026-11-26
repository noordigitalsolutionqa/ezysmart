
def configure_performance(settings):

    middleware = settings["MIDDLEWARE"]

    gzip = "django.middleware.gzip.GZipMiddleware"

    if gzip not in middleware:

        security = (
            "django.middleware.security."
            "SecurityMiddleware"
        )

        position = (
            middleware.index(security) + 1
            if security in middleware
            else 0
        )

        middleware.insert(
            position,
            gzip
        )

    settings["FILE_UPLOAD_MAX_MEMORY_SIZE"] = (
        2 * 1024 * 1024
    )

    settings["DATA_UPLOAD_MAX_MEMORY_SIZE"] = (
        2 * 1024 * 1024
    )

    # Do not enable full-page caching.
    # Customer accounts, carts and checkout
    # contain private or session-specific data.

    if not settings.get("DEBUG", True):

        storages = settings.setdefault(
            "STORAGES",
            {
                "default": {
                    "BACKEND":
                    "django.core.files.storage.FileSystemStorage"
                }
            }
        )

        current = storages.get(
            "staticfiles",
            {}
        )

        backend = current.get(
            "BACKEND",
            ""
        )

        if backend in (
            "",
            "django.contrib.staticfiles.storage.StaticFilesStorage",
        ):

            storages["staticfiles"] = {

                "BACKEND":
                "whitenoise.storage.CompressedStaticFilesStorage"

            }


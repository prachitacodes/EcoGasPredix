from . import send, get_user, load_data


def handle(handler, method, path, data):

    db = load_data()
    user = get_user(handler, db)

    if not user:
        return send(handler, 401, "Authentication required")

    if path not in ["/api/biogas", "/api/biogas/estimation"]:
        return send(handler, 404, "Biogas route not found")

    if method not in ["GET", "POST"]:
        return send(handler, 405, "Method not allowed")

    try:
        from ai_ml.biogas_estimation import estimate_biogas

        result = estimate_biogas(data)

        return send(
            handler,
            200 if result.get("success") else 400,
            (
                "Biogas estimation completed"
                if result.get("success")
                else "Estimation failed"
            ),
            result,
        )

    except ImportError:
        return send(handler, 503, "Biogas estimation module is not available")

    except Exception as error:
        return send(handler, 500, str(error))

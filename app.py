from backend.app import app


# Serve the website and API from one server for hosted deployments.
app.config["SERVE_FRONTEND"] = True


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

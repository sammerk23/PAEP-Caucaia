from flask import Flask, redirect


def create_app():
    app = Flask(
        __name__,
        template_folder="view/templates",
        static_folder="view/static",
    )
    from .api import api
    from .api.docs import docs

    app.register_blueprint(api)
    app.register_blueprint(docs)

    @app.get("/")
    def raiz():
        return redirect("/api/docs")

    return app

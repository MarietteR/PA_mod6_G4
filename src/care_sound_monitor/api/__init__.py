"""REST API (TDSP stage: deployment), with ports and adapters.

    ports.py     SoundPredictor: the port that the inference core implements
    schemas.py   request and response bodies
    app.py       FastAPI adapter and create_app(); ``app`` is the ASGI application

Importing this package does not import TensorFlow.
"""

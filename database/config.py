class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///board.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "board-secret-key"
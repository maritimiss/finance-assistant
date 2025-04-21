import psycopg2


class DB:
    def __init__(self, db_url):
        self.db_url = db_url
        self.connection = psycopg2.connect(self.db_url)

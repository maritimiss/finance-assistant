CREATE TABLE IF NOT EXISTS exchange_rate (
    id SERIAL PRIMARY KEY,
    currency_id INT NOT NULL,
    rate DECIMAL(15, 2) NOT NULL,
    current_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (currency_id) REFERENCES currency (id)
)
CREATE TABLE IF NOT EXISTS transaction (
    id SERIAL PRIMARY KEY,
    currency_id INT NOT NULL,
    amount DECIMAL(15, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    expense_purpose_id INT NOT NULL,
    FOREIGN KEY (currency_id) REFERENCES currency (id),
    FOREIGN KEY (expense_purpose_id) REFERENCES expense_purposes (id)
);
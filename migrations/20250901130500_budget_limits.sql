CREATE TABLE IF NOT EXISTS budget_limits (
    id SERIAL PRIMARY KEY,
    expense_purpose_id INT NOT NULL,
    amount DECIMAL(15, 2) NOT NULL,
    currency_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT date_trunc('month', CURRENT_TIMESTAMP),
    expired_at TIMESTAMP GENERATED ALWAYS AS (date_trunc('month', created_at) + interval '1 month - 1 day') STORED,
    FOREIGN KEY (expense_purpose_id) REFERENCES expense_purposes (id),
    FOREIGN KEY (currency_id) REFERENCES currency (id),
    CONSTRAINT budget_limits_unique UNIQUE (expense_purpose_id)
);
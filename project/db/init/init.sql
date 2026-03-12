CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);
 
INSERT INTO users (email, password)
VALUES ('admin@example.com', 'password123')
ON CONFLICT DO NOTHING;
SELECT id, email FROM users WHERE email = 'admin@example.com';

CREATE TABLE IF NOT EXISTS employees(
    id SERIAL PRIMARY KEY ,
    name VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    department VARCHAR(255) NOT NULL,
    salary NUMERIC CHECK(salary>0)
)

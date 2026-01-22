TRUNCATE users CASCADE;

INSERT INTO users (username, email, password_hash, role) VALUES 
('admin', 'admin@example.com', '$2b$12$TxD/RPL6tv1S8hVfjAVjve7CYZCSnD6XjBxUDkVqvP.Zuqi6mQN.G', 'ADMIN'),
('demo', 'demo@example.com', '$2b$12$xxZ3qTbAbPtrxW9POiX3IO9Z8UcX.23OIUz3Bjd2euksIHRNpgHYe', 'USER');

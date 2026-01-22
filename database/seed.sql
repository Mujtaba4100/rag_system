-- Seed data for testing
-- Run this after schema.sql

-- Note: Actual PDF data and embeddings will be created through the API
-- This file is for reference and testing purposes

-- You can use this query to check the database status:
-- SELECT 
--     (SELECT COUNT(*) FROM users) as user_count,
--     (SELECT COUNT(*) FROM pdfs) as pdf_count,
--     (SELECT COUNT(*) FROM embeddings) as embedding_count,
--     (SELECT COUNT(*) FROM chat_history) as chat_count;

-- Useful queries for debugging:

-- Check users
-- SELECT id, username, email, role, created_at FROM users;

-- Check PDFs with owner info
-- SELECT p.id, p.original_filename, p.is_ingested, u.username 
-- FROM pdfs p 
-- JOIN users u ON p.user_id = u.id;

-- Check embedding counts per PDF
-- SELECT p.original_filename, COUNT(e.id) as chunk_count 
-- FROM pdfs p 
-- LEFT JOIN embeddings e ON p.id = e.pdf_id 
-- GROUP BY p.id, p.original_filename;

-- Check recent chat history
-- SELECT u.username, ch.message, ch.created_at 
-- FROM chat_history ch 
-- JOIN users u ON ch.user_id = u.id 
-- ORDER BY ch.created_at DESC 
-- LIMIT 10;

import bcrypt

# Generate hashes
admin_hash = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode('utf-8')
demo_hash = bcrypt.hashpw(b"demo123", bcrypt.gensalt()).decode('utf-8')

print(f"Admin hash: {admin_hash}")
print(f"Demo hash: {demo_hash}")
print()
print("SQL INSERT:")
print(f"INSERT INTO users (username, email, password_hash, role) VALUES ")
print(f"('admin', 'admin@example.com', '{admin_hash}', 'ADMIN'),")
print(f"('demo', 'demo@example.com', '{demo_hash}', 'USER');")

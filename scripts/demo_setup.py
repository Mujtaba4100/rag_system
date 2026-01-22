"""
Demo Setup Script
Creates demo users and uploads sample PDFs for demonstration

Usage:
    python demo_setup.py --url https://your-backend-url.run.app
"""

import asyncio
import aiohttp
import argparse
import os


# Sample PDF content (base64 encoded minimal PDF)
# In production, use actual PDF files
SAMPLE_PDF_CONTENT = b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 612 792]\n/Contents 4 0 R\n>>\nendobj\n4 0 obj\n<<\n/Length 44\n>>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(Sample PDF) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000206 00000 n \ntrailer\n<<\n/Size 5\n/Root 1 0 R\n>>\nstartxref\n299\n%%EOF"


async def setup_demo(url: str):
    """Set up demo environment"""
    url = url.rstrip('/')
    
    print(f"\n{'='*60}")
    print("RAG Chatbot Demo Setup")
    print(f"{'='*60}")
    print(f"Target: {url}\n")
    
    async with aiohttp.ClientSession() as session:
        # 1. Create demo users
        print("Step 1: Creating demo users...")
        
        demo_users = [
            {"username": "admin", "email": "admin@demo.com", "password": "admin123", "role": "admin"},
            {"username": "demo", "email": "demo@demo.com", "password": "demo123", "role": "user"},
            {"username": "testuser", "email": "test@demo.com", "password": "test123", "role": "user"},
        ]
        
        for user in demo_users:
            try:
                async with session.post(
                    f"{url}/auth/register",
                    json={
                        "username": user["username"],
                        "email": user["email"],
                        "password": user["password"],
                        "role": user.get("role", "user")
                    }
                ) as response:
                    if response.status == 200:
                        print(f"  ✓ Created user: {user['username']}")
                    elif response.status == 400:
                        print(f"  ⊘ User exists: {user['username']}")
                    else:
                        print(f"  ✗ Failed to create: {user['username']}")
            except Exception as e:
                print(f"  ✗ Error creating {user['username']}: {e}")
        
        # 2. Login as admin
        print("\nStep 2: Authenticating as admin...")
        
        try:
            data = aiohttp.FormData()
            data.add_field('username', 'admin')
            data.add_field('password', 'admin123')
            
            async with session.post(f"{url}/auth/login", data=data) as response:
                if response.status == 200:
                    result = await response.json()
                    token = result['access_token']
                    print(f"  ✓ Logged in as admin")
                else:
                    print(f"  ✗ Login failed")
                    return
        except Exception as e:
            print(f"  ✗ Login error: {e}")
            return
        
        headers = {"Authorization": f"Bearer {token}"}
        
        # 3. Check for sample PDFs
        print("\nStep 3: Checking existing PDFs...")
        
        try:
            async with session.get(f"{url}/pdf/list", headers=headers) as response:
                if response.status == 200:
                    result = await response.json()
                    print(f"  Found {result['total']} existing PDFs")
                    for pdf in result.get('pdfs', []):
                        print(f"    - {pdf['original_filename']} (ingested: {pdf['is_ingested']})")
        except Exception as e:
            print(f"  ✗ Error checking PDFs: {e}")
        
        # 4. Display demo info
        print(f"\n{'='*60}")
        print("Demo Setup Complete!")
        print(f"{'='*60}")
        
        print("\nDemo Credentials:")
        print("-" * 40)
        print("Admin:    admin / admin123")
        print("User:     demo / demo123")
        print("User:     testuser / test123")
        
        print("\nNext Steps:")
        print("-" * 40)
        print("1. Open the frontend in your browser")
        print("2. Login with demo credentials")
        print("3. Upload a sample PDF (any PDF file)")
        print("4. Click 'Ingest' to process the PDF")
        print("5. Start chatting to query the document!")
        
        print("\nAPI Endpoints:")
        print("-" * 40)
        print(f"  Docs:     {url}/docs")
        print(f"  Health:   {url}/health")
        print(f"  Login:    {url}/auth/login")
        print(f"  Upload:   {url}/pdf/upload")
        print(f"  Chat:     {url}/chat/ask")


async def main():
    parser = argparse.ArgumentParser(description="RAG Chatbot Demo Setup")
    parser.add_argument("--url", required=True, help="Backend API URL")
    
    args = parser.parse_args()
    await setup_demo(args.url)


if __name__ == "__main__":
    asyncio.run(main())

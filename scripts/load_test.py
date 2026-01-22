"""
Load Testing Script for RAG Chatbot
Simulates multiple users sending concurrent chat queries

Usage:
    python load_test.py --url https://your-backend-url.run.app --users 10 --requests 50
"""

import asyncio
import aiohttp
import argparse
import time
import random
from dataclasses import dataclass
from typing import List
import json


@dataclass
class TestResult:
    user_id: int
    request_id: int
    status_code: int
    response_time: float
    success: bool
    error: str = None


# Sample questions for load testing
SAMPLE_QUESTIONS = [
    "What is the main topic of this document?",
    "Can you summarize the key points?",
    "What are the important findings mentioned?",
    "Explain the methodology described in the document.",
    "What conclusions are drawn in this text?",
    "Are there any recommendations provided?",
    "What data or statistics are mentioned?",
    "Who are the main stakeholders mentioned?",
    "What are the limitations discussed?",
    "Can you explain the background context?",
]


class LoadTester:
    def __init__(self, base_url: str, admin_username: str = "admin", admin_password: str = "admin123"):
        self.base_url = base_url.rstrip('/')
        self.admin_username = admin_username
        self.admin_password = admin_password
        self.results: List[TestResult] = []
        self.tokens = {}  # Store tokens for each test user
        
    async def login(self, session: aiohttp.ClientSession, username: str, password: str) -> str:
        """Login and get access token"""
        try:
            data = aiohttp.FormData()
            data.add_field('username', username)
            data.add_field('password', password)
            
            async with session.post(f"{self.base_url}/auth/login", data=data) as response:
                if response.status == 200:
                    result = await response.json()
                    return result['access_token']
                else:
                    print(f"Login failed for {username}: {response.status}")
                    return None
        except Exception as e:
            print(f"Login error for {username}: {e}")
            return None
    
    async def create_test_user(self, session: aiohttp.ClientSession, user_id: int) -> tuple:
        """Create a test user for load testing"""
        username = f"loadtest_user_{user_id}"
        email = f"loadtest{user_id}@test.com"
        password = "testpass123"
        
        try:
            async with session.post(
                f"{self.base_url}/auth/register",
                json={
                    "username": username,
                    "email": email,
                    "password": password
                }
            ) as response:
                if response.status in [200, 400]:  # 400 = user already exists
                    return username, password
        except Exception as e:
            print(f"Error creating user {user_id}: {e}")
        
        return username, password
    
    async def send_chat_request(
        self, 
        session: aiohttp.ClientSession, 
        user_id: int, 
        request_id: int,
        token: str
    ) -> TestResult:
        """Send a single chat request"""
        question = random.choice(SAMPLE_QUESTIONS)
        start_time = time.time()
        
        try:
            headers = {"Authorization": f"Bearer {token}"}
            async with session.post(
                f"{self.base_url}/chat/ask",
                json={"message": question},
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                response_time = time.time() - start_time
                
                return TestResult(
                    user_id=user_id,
                    request_id=request_id,
                    status_code=response.status,
                    response_time=response_time,
                    success=response.status == 200
                )
        except asyncio.TimeoutError:
            return TestResult(
                user_id=user_id,
                request_id=request_id,
                status_code=0,
                response_time=time.time() - start_time,
                success=False,
                error="Timeout"
            )
        except Exception as e:
            return TestResult(
                user_id=user_id,
                request_id=request_id,
                status_code=0,
                response_time=time.time() - start_time,
                success=False,
                error=str(e)
            )
    
    async def simulate_user(
        self, 
        session: aiohttp.ClientSession, 
        user_id: int, 
        num_requests: int
    ):
        """Simulate a single user making multiple requests"""
        # Create user and get token
        username, password = await self.create_test_user(session, user_id)
        token = await self.login(session, username, password)
        
        if not token:
            print(f"User {user_id} could not authenticate")
            return
        
        print(f"User {user_id} authenticated, starting {num_requests} requests...")
        
        for req_id in range(num_requests):
            result = await self.send_chat_request(session, user_id, req_id, token)
            self.results.append(result)
            
            # Random delay between requests (0.5-2 seconds)
            await asyncio.sleep(random.uniform(0.5, 2.0))
    
    async def run_load_test(self, num_users: int, requests_per_user: int):
        """Run the full load test"""
        print(f"\n{'='*60}")
        print(f"Starting Load Test")
        print(f"{'='*60}")
        print(f"Target URL: {self.base_url}")
        print(f"Number of users: {num_users}")
        print(f"Requests per user: {requests_per_user}")
        print(f"Total requests: {num_users * requests_per_user}")
        print(f"{'='*60}\n")
        
        start_time = time.time()
        
        async with aiohttp.ClientSession() as session:
            # Run all users concurrently
            tasks = [
                self.simulate_user(session, user_id, requests_per_user)
                for user_id in range(num_users)
            ]
            await asyncio.gather(*tasks)
        
        total_time = time.time() - start_time
        
        # Generate report
        self.generate_report(total_time)
    
    def generate_report(self, total_time: float):
        """Generate test results report"""
        print(f"\n{'='*60}")
        print(f"Load Test Results")
        print(f"{'='*60}")
        
        if not self.results:
            print("No results collected!")
            return
        
        # Calculate statistics
        successful = [r for r in self.results if r.success]
        failed = [r for r in self.results if not r.success]
        response_times = [r.response_time for r in successful]
        
        print(f"\nSummary:")
        print(f"  Total requests: {len(self.results)}")
        print(f"  Successful: {len(successful)} ({100*len(successful)/len(self.results):.1f}%)")
        print(f"  Failed: {len(failed)} ({100*len(failed)/len(self.results):.1f}%)")
        print(f"  Total time: {total_time:.2f}s")
        print(f"  Requests/second: {len(self.results)/total_time:.2f}")
        
        if response_times:
            print(f"\nResponse Times:")
            print(f"  Min: {min(response_times):.3f}s")
            print(f"  Max: {max(response_times):.3f}s")
            print(f"  Avg: {sum(response_times)/len(response_times):.3f}s")
            
            # Percentiles
            sorted_times = sorted(response_times)
            p50 = sorted_times[int(len(sorted_times) * 0.5)]
            p90 = sorted_times[int(len(sorted_times) * 0.9)]
            p99 = sorted_times[min(int(len(sorted_times) * 0.99), len(sorted_times)-1)]
            print(f"  P50: {p50:.3f}s")
            print(f"  P90: {p90:.3f}s")
            print(f"  P99: {p99:.3f}s")
        
        if failed:
            print(f"\nError Summary:")
            error_counts = {}
            for r in failed:
                error = r.error or f"Status {r.status_code}"
                error_counts[error] = error_counts.get(error, 0) + 1
            for error, count in error_counts.items():
                print(f"  {error}: {count}")
        
        print(f"\n{'='*60}\n")
        
        # Save detailed results to file
        results_data = {
            "summary": {
                "total_requests": len(self.results),
                "successful": len(successful),
                "failed": len(failed),
                "total_time": total_time,
                "requests_per_second": len(self.results) / total_time,
            },
            "response_times": {
                "min": min(response_times) if response_times else 0,
                "max": max(response_times) if response_times else 0,
                "avg": sum(response_times)/len(response_times) if response_times else 0,
            },
            "results": [
                {
                    "user_id": r.user_id,
                    "request_id": r.request_id,
                    "status_code": r.status_code,
                    "response_time": r.response_time,
                    "success": r.success,
                    "error": r.error
                }
                for r in self.results
            ]
        }
        
        with open("load_test_results.json", "w") as f:
            json.dump(results_data, f, indent=2)
        print("Detailed results saved to load_test_results.json")


async def main():
    parser = argparse.ArgumentParser(description="RAG Chatbot Load Tester")
    parser.add_argument("--url", required=True, help="Backend API URL")
    parser.add_argument("--users", type=int, default=5, help="Number of concurrent users")
    parser.add_argument("--requests", type=int, default=10, help="Requests per user")
    parser.add_argument("--admin-user", default="admin", help="Admin username")
    parser.add_argument("--admin-pass", default="admin123", help="Admin password")
    
    args = parser.parse_args()
    
    tester = LoadTester(
        base_url=args.url,
        admin_username=args.admin_user,
        admin_password=args.admin_pass
    )
    
    await tester.run_load_test(args.users, args.requests)


if __name__ == "__main__":
    asyncio.run(main())

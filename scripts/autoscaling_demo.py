"""
Autoscaling Demo Script
Demonstrates Cloud Run scaling from 0 to multiple instances

Usage:
    python autoscaling_demo.py --url https://your-backend-url.run.app
"""

import asyncio
import aiohttp
import argparse
import time
from datetime import datetime


async def check_health(session: aiohttp.ClientSession, url: str) -> tuple:
    """Check health endpoint and return response time"""
    start = time.time()
    try:
        async with session.get(f"{url}/health", timeout=aiohttp.ClientTimeout(total=30)) as response:
            elapsed = time.time() - start
            return response.status == 200, elapsed
    except Exception as e:
        return False, time.time() - start


async def send_burst_requests(session: aiohttp.ClientSession, url: str, count: int, token: str):
    """Send burst of requests to trigger scaling"""
    tasks = []
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    
    for i in range(count):
        async def make_request(req_id):
            start = time.time()
            try:
                async with session.get(f"{url}/health/db", headers=headers) as response:
                    return req_id, response.status, time.time() - start
            except Exception as e:
                return req_id, 0, time.time() - start
        
        tasks.append(make_request(i))
    
    return await asyncio.gather(*tasks)


async def login(session: aiohttp.ClientSession, url: str) -> str:
    """Login to get token"""
    try:
        data = aiohttp.FormData()
        data.add_field('username', 'admin')
        data.add_field('password', 'admin123')
        
        async with session.post(f"{url}/auth/login", data=data) as response:
            if response.status == 200:
                result = await response.json()
                return result['access_token']
    except Exception:
        pass
    return None


async def run_autoscaling_demo(url: str):
    """Run the autoscaling demonstration"""
    url = url.rstrip('/')
    
    print(f"\n{'='*70}")
    print(f"  Cloud Run Autoscaling Demo")
    print(f"  Target: {url}")
    print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}\n")
    
    async with aiohttp.ClientSession() as session:
        # Phase 1: Cold Start
        print("Phase 1: Cold Start Test (0 → 1 instance)")
        print("-" * 50)
        
        print("Sending initial request (may trigger cold start)...")
        start = time.time()
        success, elapsed = await check_health(session, url)
        
        if success:
            print(f"✓ Service responded in {elapsed:.2f}s")
            if elapsed > 5:
                print(f"  → Cold start detected (response > 5s)")
            else:
                print(f"  → Service was already warm")
        else:
            print(f"✗ Service failed to respond")
            return
        
        # Login for authenticated requests
        print("\nAuthenticating...")
        token = await login(session, url)
        if token:
            print("✓ Authenticated successfully")
        else:
            print("⚠ Could not authenticate, continuing without auth")
        
        # Phase 2: Warm requests
        print("\nPhase 2: Warm Request Baseline")
        print("-" * 50)
        
        warm_times = []
        for i in range(5):
            success, elapsed = await check_health(session, url)
            warm_times.append(elapsed)
            print(f"  Request {i+1}: {elapsed:.3f}s")
            await asyncio.sleep(0.5)
        
        avg_warm = sum(warm_times) / len(warm_times)
        print(f"\n  Average warm response: {avg_warm:.3f}s")
        
        # Phase 3: Burst to trigger scaling
        print("\nPhase 3: Burst Load (triggering 0 → 2 instances)")
        print("-" * 50)
        
        burst_sizes = [10, 20, 30]
        
        for burst_size in burst_sizes:
            print(f"\nSending burst of {burst_size} concurrent requests...")
            start = time.time()
            results = await send_burst_requests(session, url, burst_size, token)
            total_time = time.time() - start
            
            successful = sum(1 for r in results if r[1] == 200)
            response_times = [r[2] for r in results if r[1] == 200]
            
            print(f"  Completed: {successful}/{burst_size} successful")
            print(f"  Total time: {total_time:.2f}s")
            if response_times:
                print(f"  Avg response: {sum(response_times)/len(response_times):.3f}s")
                print(f"  Max response: {max(response_times):.3f}s")
            
            # Wait a bit before next burst
            await asyncio.sleep(2)
        
        # Phase 4: Sustained load
        print("\nPhase 4: Sustained Load (30 seconds)")
        print("-" * 50)
        
        sustained_results = []
        duration = 30
        start = time.time()
        request_count = 0
        
        while time.time() - start < duration:
            tasks = [check_health(session, url) for _ in range(5)]
            results = await asyncio.gather(*tasks)
            sustained_results.extend(results)
            request_count += 5
            
            elapsed = time.time() - start
            successful = sum(1 for r in results if r[0])
            print(f"  [{elapsed:.0f}s] Batch of 5: {successful}/5 successful", end="\r")
            
            await asyncio.sleep(1)
        
        print(f"\n\n  Total requests: {request_count}")
        successful_sustained = sum(1 for r in sustained_results if r[0])
        print(f"  Successful: {successful_sustained}/{len(sustained_results)}")
        
        response_times = [r[1] for r in sustained_results if r[0]]
        if response_times:
            print(f"  Avg response: {sum(response_times)/len(response_times):.3f}s")
        
        # Phase 5: Cool down
        print("\nPhase 5: Cool Down (scale down observation)")
        print("-" * 50)
        print("Waiting 60 seconds to observe scale-down...")
        
        for i in range(6):
            await asyncio.sleep(10)
            success, elapsed = await check_health(session, url)
            status = "✓" if success else "✗"
            print(f"  [{(i+1)*10}s] Health check: {status} ({elapsed:.3f}s)")
        
        print(f"\n{'='*70}")
        print("  Demo Complete!")
        print(f"{'='*70}")
        print("\nNext steps:")
        print("1. Check Cloud Run console to see instance count changes")
        print("2. View Cloud Monitoring for detailed metrics")
        print("3. Review logs in Cloud Logging for request traces")


async def main():
    parser = argparse.ArgumentParser(description="Cloud Run Autoscaling Demo")
    parser.add_argument("--url", required=True, help="Backend API URL")
    
    args = parser.parse_args()
    await run_autoscaling_demo(args.url)


if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""
Example usage of the CORS bypass proxy server.
This script demonstrates how to use the proxy server to make requests to APIs
that normally would be blocked by CORS policies.
"""

import requests
import json


# Example: Using the proxy to access a target API
def test_proxy():
    # Proxy server URL (assuming it's running on localhost:5000)
    proxy_url = "http://localhost:5000"

    # Example API endpoints to test through the proxy
    test_endpoints = ["/users", "/posts/1", "/comments?postId=1"]

    print("Testing CORS Bypass Proxy Server")
    print("=" * 40)

    for endpoint in test_endpoints:
        try:
            print(f"\nTesting: {endpoint}")
            response = requests.get(f"{proxy_url}{endpoint}")

            print(f"Status Code: {response.status_code}")
            print(f"Content Type: {response.headers.get('content-type', 'N/A')}")
            print(f"Response Length: {len(response.content)} bytes")

            # Try to parse as JSON if possible
            try:
                data = response.json()
                print(f"JSON Response: {json.dumps(data, indent=2)[:200]}...")
            except:
                print(f"Text Response: {response.text[:200]}...")

        except requests.RequestException as e:
            print(f"Error: {e}")

    print("\n" + "=" * 40)
    print("Test completed!")


if __name__ == "__main__":
    print("CORS Bypass Proxy - Example Usage")
    print("\nTo use this example:")
    print("1. Start the proxy server: python app.py")
    print("2. Set TARGET_BASE_URL environment variable to your target API")
    print("3. Run this example: python example.py")
    print("\nExample with JSONPlaceholder API:")
    print("export TARGET_BASE_URL=https://jsonplaceholder.typicode.com")
    print("python app.py")

    # Uncomment the line below to run the test
    # test_proxy()

"""Test script for Gitee AI client."""

import asyncio
import os

# Set up environment for testing
os.environ["SPRITE_GITEE_AI_API_KEY"] = "XJW48O0AQJWX0OUYJG85M4QMKYWKSQJIOFWKAE10"

from sprite.services.gitee_image_client import GiteeImageClient


async def test_submit_and_poll():
    """Test submitting a task and polling for completion."""
    client = GiteeImageClient(
        poll_interval=2.0,
        max_poll_time=120.0,
    )

    # Test prompt based on user's example
    prompt = "Pixel art, sprite sheet, 4x4 grid walking animation: Female Innkeeper, curly red hair, white apron over a brown dress with brown clogs, transparent background."

    print(f"Submitting task with prompt: {prompt}")
    print(f"Model: {client.model}")
    print(f"Base URL: {client.base_url}")
    print(f"Task API URL: {client.task_api_url}")

    try:
        # Generate sprite sheet
        result = await client.generate_sprite_sheet(
            prompt=prompt,
            reference_image=None,
            num_inference_steps=50,
            guidance_scale=1.0,
        )

        print(f"Success! Generated {len(result)} bytes")
        print(f"First 100 bytes: {result[:100]}")

        # Save to file for verification
        with open("/tmp/test_sprite_sheet.png", "wb") as f:
            f.write(result)

        print("Saved to /tmp/test_sprite_sheet.png")

    except Exception as e:
        print(f"Error: {e}")
        raise


async def test_health_check():
    """Test the health check endpoint."""
    client = GiteeImageClient()

    print("Running health check...")
    result = await client.health_check()
    print(f"Health check result: {result}")


async def main():
    """Run all tests."""
    print("=" * 60)
    print("Gitee AI Client Tests")
    print("=" * 60)

    print("\n1. Testing health check...")
    await test_health_check()

    print("\n2. Testing sprite sheet generation...")
    await test_submit_and_poll()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

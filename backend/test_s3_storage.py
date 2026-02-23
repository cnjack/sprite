#!/usr/bin/env python3
"""
Test script for S3-compatible storage (RustFS, MinIO, AWS S3, etc.)

Usage:
    # Set environment variables first
    export SPRITE_STORAGE_TYPE=s3
    export SPRITE_S3_ENDPOINT_URL=http://localhost:9000  # RustFS/MinIO endpoint
    export SPRITE_S3_ACCESS_KEY=your_access_key
    export SPRITE_S3_SECRET_KEY=your_secret_key
    export SPRITE_S3_BUCKET=sprite-sheets
    export SPRITE_S3_PUBLIC_URL=http://localhost:9000

    # Run test
    uv run python test_s3_storage.py
"""

import asyncio
import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from sprite.services.file_storage import S3Storage, LocalStorage, get_file_storage


async def test_s3_storage():
    """Test S3 storage operations."""
    print("=" * 50)
    print("Testing S3 Storage")
    print("=" * 50)

    # Get storage instance from config
    storage = get_file_storage()

    if not isinstance(storage, S3Storage):
        print(f"ERROR: Storage type is {type(storage).__name__}, expected S3Storage")
        print("Please set SPRITE_STORAGE_TYPE=s3 and configure S3 settings")
        return False

    print(f"Endpoint: {storage.endpoint_url}")
    print(f"Bucket: {storage.bucket}")
    print(f"Region: {storage.region}")

    # Test data
    test_key = "test/sprite_test.png"
    test_data = b"\x89PNG\r\n\x1a\n" + b"test image data" * 100

    try:
        # Test 1: Save file
        print("\n[Test 1] Saving file...")
        await storage.save(test_key, test_data, content_type="image/png")
        print(f"  ✓ Saved: {test_key}")

        # Test 2: Check exists
        print("\n[Test 2] Checking file exists...")
        exists = await storage.exists(test_key)
        assert exists, "File should exist"
        print(f"  ✓ File exists: {exists}")

        # Test 3: Read file
        print("\n[Test 3] Reading file...")
        read_data = await storage.read(test_key)
        assert read_data == test_data, "Data should match"
        print(f"  ✓ Read {len(read_data)} bytes")

        # Test 4: Get URL
        print("\n[Test 4] Getting URL...")
        url = storage.get_url(test_key)
        print(f"  ✓ URL: {url}")

        # Test 5: Delete file
        print("\n[Test 5] Deleting file...")
        deleted = await storage.delete(test_key)
        assert deleted, "File should be deleted"
        print(f"  ✓ Deleted: {deleted}")

        # Test 6: Verify deletion
        print("\n[Test 6] Verifying deletion...")
        exists = await storage.exists(test_key)
        assert not exists, "File should not exist after deletion"
        print(f"  ✓ File no longer exists: {not exists}")

        print("\n" + "=" * 50)
        print("All S3 storage tests passed! ✓")
        print("=" * 50)
        return True

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_local_storage():
    """Test local storage operations."""
    print("=" * 50)
    print("Testing Local Storage")
    print("=" * 50)

    storage = LocalStorage(base_path="./data/test_storage")

    # Test data
    test_key = "test/sprite_test.png"
    test_data = b"\x89PNG\r\n\x1a\n" + b"test image data" * 100

    try:
        # Test 1: Save file
        print("\n[Test 1] Saving file...")
        await storage.save(test_key, test_data, content_type="image/png")
        print(f"  ✓ Saved: {test_key}")

        # Test 2: Check exists
        print("\n[Test 2] Checking file exists...")
        exists = await storage.exists(test_key)
        assert exists, "File should exist"
        print(f"  ✓ File exists: {exists}")

        # Test 3: Read file
        print("\n[Test 3] Reading file...")
        read_data = await storage.read(test_key)
        assert read_data == test_data, "Data should match"
        print(f"  ✓ Read {len(read_data)} bytes")

        # Test 4: Get URL (without request)
        print("\n[Test 4] Getting URL...")
        url = storage.get_url(test_key)
        print(f"  ✓ URL: {url}")

        # Test 5: Delete file
        print("\n[Test 5] Deleting file...")
        deleted = await storage.delete(test_key)
        assert deleted, "File should be deleted"
        print(f"  ✓ Deleted: {deleted}")

        print("\n" + "=" * 50)
        print("All local storage tests passed! ✓")
        print("=" * 50)
        return True

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def print_config():
    """Print current S3 configuration."""
    print("\nCurrent S3 Configuration:")
    print("-" * 30)
    print(f"  SPRITE_STORAGE_TYPE: {os.getenv('SPRITE_STORAGE_TYPE', 'local')}")
    print(f"  SPRITE_S3_ENDPOINT_URL: {os.getenv('SPRITE_S3_ENDPOINT_URL', '(not set)')}")
    print(f"  SPRITE_S3_ACCESS_KEY: {os.getenv('SPRITE_S3_ACCESS_KEY', '(not set)')[:8]}..." if os.getenv('SPRITE_S3_ACCESS_KEY') else "  SPRITE_S3_ACCESS_KEY: (not set)")
    print(f"  SPRITE_S3_SECRET_KEY: {'*' * 8}" if os.getenv('SPRITE_S3_SECRET_KEY') else "  SPRITE_S3_SECRET_KEY: (not set)")
    print(f"  SPRITE_S3_BUCKET: {os.getenv('SPRITE_S3_BUCKET', '(not set)')}")
    print(f"  SPRITE_S3_PUBLIC_URL: {os.getenv('SPRITE_S3_PUBLIC_URL', '(not set)')}")
    print("-" * 30)


async def main():
    """Main test function."""
    print_config()

    storage_type = os.getenv("SPRITE_STORAGE_TYPE", "local").lower()

    if storage_type == "s3":
        success = await test_s3_storage()
    else:
        print("SPRITE_STORAGE_TYPE is not 's3', testing local storage...")
        success = await test_local_storage()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())

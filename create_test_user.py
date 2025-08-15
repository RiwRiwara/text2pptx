#!/usr/bin/env python3
"""
Create a test user account for GenClip web interface
"""
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from genclip.web.database import AsyncSessionLocal, User
from genclip.web.routes.auth import get_password_hash


async def create_test_user():
    """Create a test user account"""
    async with AsyncSessionLocal() as db:
        # Check if test user already exists
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.email == "test@genclip.com"))
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            print("✅ Test user already exists:")
            print(f"   Email: test@genclip.com")
            print(f"   Username: testuser")
            print(f"   Password: testpass123")
            return
        
        # Create test user
        test_user = User(
            username="testuser",
            email="test@genclip.com",
            password_hash=get_password_hash("testpass123")
        )
        
        db.add(test_user)
        await db.commit()
        await db.refresh(test_user)
        
        print("🎉 Test user created successfully!")
        print(f"   Email: test@genclip.com")
        print(f"   Username: testuser")
        print(f"   Password: testpass123")
        print(f"   User ID: {test_user.id}")


if __name__ == "__main__":
    asyncio.run(create_test_user())

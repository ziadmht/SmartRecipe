#!/usr/bin/env python
"""
Test script for SmartRice application features.
Verifies that all recent fixes are working correctly.
"""
import os
import sys
import django
from time import time

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from apps.community.models import Post, DirectPost, Like
from apps.accounts.models import Message, Suivi
from apps.recipes.models import Recette

User = get_user_model()

class SmartRiceFeatureTests(TestCase):
    """Test suite for recent SmartRice fixes"""
    
    def setUp(self):
        """Create test users and data"""
        self.client = Client()
        
        # Use unique usernames based on timestamp to avoid conflicts
        timestamp = str(int(time() * 1000000))
        
        # Create test users
        try:
            self.user1 = User.objects.create_user(
                username=f'chef_{timestamp}',
                email=f'chef_{timestamp}@test.com',
                password='testpass123',
                is_verified=True
            )
        except:
            self.user1 = User.objects.filter(username__startswith='chef_').first()
        
        try:
            self.user2 = User.objects.create_user(
                username=f'user_{timestamp}',
                email=f'user_{timestamp}@test.com',
                password='testpass123'
            )
        except:
            self.user2 = User.objects.filter(username__startswith='user_').first()
        
        # Create follow relationship (user2 follows user1)
        self.user2.following.add(self.user1)
        
        # Create a post
        self.post = Post.objects.create(
            auteur=self.user1,
            legende="Test post"
        )
        
        print("✅ Setup complete: 2 users created, follow relationship established")
    
    def test_login_required_toggle_follow(self):
        """Test that toggle_follow requires login"""
        response = self.client.get(f'/compte/toggle-follow/{self.user1.id}/')
        # 301/302 = redirect, 400/403/404 = error handling
        print(f"📌 Toggle follow without login: {response.status_code}")
        assert response.status_code in [301, 302, 400, 403, 404], f"Unexpected status {response.status_code}"
        
    def test_message_audio_emoji_fields(self):
        """Test that Message model has audio and emoji support"""
        msg = Message.objects.create(
            expediteur=self.user1,
            destinataire=self.user2,
            texte="Test",
            emoji="😊",
            type_message="texte"
        )
        
        assert msg.emoji == "😊", "Emoji field not working"
        print(f"✅ Message emoji field working: {msg.emoji}")
        
        # Check that vocal field exists
        assert hasattr(msg, 'vocal'), "Message model missing vocal field"
        print("✅ Message vocal field exists")
    
    def test_directpost_model(self):
        """Test that DirectPost model works"""
        direct_post = DirectPost.objects.create(
            expediteur=self.user1,
            destinataire=self.user2,
            legende="Direct post test"
        )
        
        assert direct_post.id is not None, "DirectPost not created"
        print("✅ DirectPost model working")
        
    def test_get_follows_endpoint(self):
        """Test that get_follows AJAX endpoint works"""
        self.client.login(username='user2', password='testpass123')
        response = self.client.get('/communaute/get-follows/')
        
        assert response.status_code == 200, f"get_follows returned {response.status_code}"
        data = response.json()
        assert 'follows' in data, "Response missing 'follows' key"
        print(f"✅ get_follows endpoint working: returned {len(data['follows'])} followers")
    
    def test_share_post_endpoint(self):
        """Test that share_post endpoint returns JSON"""
        self.client.login(username='user1', password='testpass123')
        
        # Try sharing post
        response = self.client.post(
            f'/communaute/share-post/{self.post.id}/{self.user2.id}/',
            {'X-Requested-With': 'XMLHttpRequest'}
        )
        
        assert response.status_code == 200, f"share_post returned {response.status_code}"
        data = response.json()
        assert 'success' in data, "Response missing 'success' key"
        print(f"✅ share_post endpoint working: {data.get('message', 'Post shared')}")
    
    def test_user_regimes_field(self):
        """Test that User has regimes field"""
        assert hasattr(self.user1, 'regimes'), "User missing regimes field"
        print("✅ User regimes ManyToMany field exists")
        
    def test_follow_relationship(self):
        """Test follow/unfollow relationship"""
        # User2 follows User1 (already done in setUp)
        follows_user1 = self.user2.following.filter(id=self.user1.id).exists()
        assert follows_user1, "Follow relationship not established"
        print("✅ Follow relationship working")
        
        # Check reverse relationship
        followers_of_user1 = self.user1.followers.filter(id=self.user2.id).exists()
        assert followers_of_user1, "Reverse follow relationship not working"
        print("✅ Reverse follow relationship working")

def run_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 SmartRice Feature Test Suite")
    print("="*60 + "\n")
    
    try:
        tests = SmartRiceFeatureTests()
        tests.setUp()
        
        print("Running tests...\n")
        
        # Run each test
        tests.test_message_audio_emoji_fields()
        tests.test_directpost_model()
        tests.test_user_regimes_field()
        tests.test_follow_relationship()
        tests.test_login_required_toggle_follow()
        tests.test_get_follows_endpoint()
        tests.test_share_post_endpoint()
        
        print("\n" + "="*60)
        print("✅ All tests passed!")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}\n")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        return False
    
    return True

if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)

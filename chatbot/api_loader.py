# api_loader.py
import requests

import requests
import os

class SupabaseAPILoader:
    def __init__(self, api_key=None):
        # Get from parameter or environment variable
        self.api_key = api_key or os.getenv('SUPABASE_API_KEY')
        
        if not self.api_key:
            raise ValueError("API key is required. Set SUPABASE_API_KEY environment variable.")
        
        self.base_url = "https://jrkqcbmjknzgpbtrupxh.supabase.co/rest/v1"
        self.headers = {
            "apikey": self.api_key,
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def fetch(self, endpoint):
        """Fetch data dari Supabase API"""
        try:
            print(f"🔄 Fetching {endpoint}...")
            response = requests.get(
                f"{self.base_url}/{endpoint}",
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Successfully fetched {len(data)} records from {endpoint}")
                return data
            else:
                print(f"❌ Failed to fetch {endpoint}: HTTP {response.status_code}")
                return []
        
        except Exception as e:
            print(f"❌ Error fetching {endpoint}: {str(e)}")
            return []
    
    def get_learning_paths(self):
        """Get all learning paths"""
        return self.fetch('learning_paths')
    
    def get_courses(self):
        """Get all courses"""
        return self.fetch('courses')
    
    def get_course_levels(self):
        """Get course level definitions"""
        return self.fetch('course_levels')
    
    def get_tutorials(self):
        """Get all tutorials"""
        return self.fetch('tutorials')
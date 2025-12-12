# roadmap_loader.py
from api_loader import SupabaseAPILoader

class RoadmapDataLoader:
    def __init__(self, api_key=None):
        self.api = SupabaseAPILoader(api_key)
        
        # Load all data saat init
        print("\n" + "="*60)
        print("📡 Loading data from Supabase API...")
        print("="*60 + "\n")
        
        self.learning_paths = self.api.get_learning_paths()
        self.courses = self.api.get_courses()
        self.course_levels = self.api.get_course_levels()
        self.tutorials = self.api.get_tutorials()
        
        print("\n" + "="*60)
        print("📊 Data Summary:")
        print(f"   - Learning Paths: {len(self.learning_paths)}")
        print(f"   - Courses: {len(self.courses)}")
        print(f"   - Course Levels: {len(self.course_levels)}")
        print(f"   - Tutorials: {len(self.tutorials)}")
        print("="*60 + "\n")
        
        # Build roadmap structure
        self.roadmaps = self._build_roadmaps()
    
    def _build_roadmaps(self):
        """Build roadmap structure dari data API"""
        if not self.learning_paths or not self.courses:
            print("⚠️  No data available to build roadmaps")
            return {}
        
        # Create level lookup
        level_lookup = {
            level['id']: level['course_level'] 
            for level in self.course_levels
        }
        
        roadmaps = {}
        
        for lp in self.learning_paths:
            lp_id = lp['learning_path_id']
            lp_name = lp['learning_path_name']
            
            # Get courses for this learning path
            lp_courses = [c for c in self.courses if c.get('learning_path_id') == lp_id]
            
            # Sort by level (Dasar -> Profesional)
            lp_courses.sort(key=lambda x: x.get('course_level_str', 999))
            
            courses_list = []
            for course in lp_courses:
                course_id = course.get('course_id')
                course_name = course.get('course_name')
                level_id = course.get('course_level_str')
                
                # Count tutorials untuk course ini
                course_tutorials = [
                    t for t in self.tutorials 
                    if t.get('course_id') == course_id
                ]
                
                courses_list.append({
                    'course_id': course_id,
                    'course_name': course_name,
                    'level_id': level_id,
                    'level_name': level_lookup.get(level_id, 'Unknown'),
                    'tutorial_count': len(course_tutorials)
                })
            
            roadmaps[lp_name] = {
                'learning_path_id': lp_id,
                'learning_path_name': lp_name,
                'total_courses': len(courses_list),
                'courses': courses_list
            }
        
        print(f"✅ Built roadmaps for {len(roadmaps)} learning paths\n")
        return roadmaps
    
    def get_roadmap(self, learning_path_name):
        """Get roadmap untuk specific learning path"""
        return self.roadmaps.get(learning_path_name)
    
    def get_all_learning_paths(self):
        """Get list semua learning paths"""
        return list(self.roadmaps.keys())
    
    def find_course_in_learning_path(self, course_name):
        """Find learning path yang contain course ini"""
        for lp_name, roadmap in self.roadmaps.items():
            for course in roadmap['courses']:
                if course['course_name'].lower() == course_name.lower():
                    return lp_name
        return None
    
    def get_course_details(self, course_name):
        """Get detailed info tentang course"""
        for lp_name, roadmap in self.roadmaps.items():
            for course in roadmap['courses']:
                if course['course_name'].lower() == course_name.lower():
                    return {
                        **course,
                        'learning_path': lp_name
                    }
        return None
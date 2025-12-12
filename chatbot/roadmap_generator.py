# roadmap_generator.py

class RoadmapGenerator:
    def __init__(self, loader):
        self.loader = loader
    
    def determine_user_position(self, learning_path_name, completed_courses, current_course=None):
        """Tentukan posisi user dalam roadmap"""
        roadmap = self.loader.get_roadmap(learning_path_name)
        
        if not roadmap:
            return None
        
        total_courses = roadmap['total_courses']
        completed_count = len(completed_courses)
        current_step = 0
        
        # Find current step
        for idx, course_info in enumerate(roadmap['courses'], 1):
            if current_course and course_info['course_name'] == current_course:
                current_step = idx
                break
        
        # If no current course, set to next step
        if current_step == 0:
            current_step = completed_count + 1 if completed_count < total_courses else total_courses
        
        progress_percentage = (completed_count / total_courses * 100) if total_courses > 0 else 0
        
        return {
            'learning_path': learning_path_name,
            'total_courses': total_courses,
            'completed_count': completed_count,
            'current_step': current_step,
            'progress_percentage': round(progress_percentage, 1),
            'roadmap': roadmap
        }
    
    def generate_roadmap_visual(self, position_data, current_course_progress=None):
        """Generate visual roadmap dengan emoji"""
        roadmap = position_data['roadmap']
        current_step = position_data['current_step']
        completed = position_data['completed_count']
        
        visual = f"📍 Roadmap: {position_data['learning_path']}\n"
        visual += f"Progress: {position_data['progress_percentage']:.0f}% ({completed}/{position_data['total_courses']} courses)\n\n"
        
        for idx, course_info in enumerate(roadmap['courses'], 1):
            course_name = course_info['course_name']
            level = course_info['level_name']
            tutorial_count = course_info['tutorial_count']
            
            # Determine icon
            if idx < current_step:
                icon = "✅"
            elif idx == current_step:
                icon = "📍"
            else:
                icon = "⏭️"
            
            visual += f"{icon} Step {idx}: {course_name}\n"
            visual += f"   Level: {level}"
            
            if tutorial_count > 0:
                visual += f" | {tutorial_count} tutorials"
            
            # Show progress jika ini course yang sedang dikerjakan
            if idx == current_step and current_course_progress:
                completed_tut = current_course_progress['completed']
                total_tut = current_course_progress['total']
                pct = (completed_tut / total_tut * 100) if total_tut > 0 else 0
                visual += f"\n   Progress: {completed_tut}/{total_tut} tutorials ({pct:.1f}%)"
            
            visual += "\n\n"
        
        visual += f"🏆 GOAL: Complete {position_data['learning_path']} Path"
        
        return visual
    
    def get_next_course_recommendation(self, learning_path_name, completed_courses):
        """Dapatkan course berikutnya yang harus dikerjakan"""
        roadmap = self.loader.get_roadmap(learning_path_name)
        
        if not roadmap:
            return None
        
        # Find first course yang belum completed
        for course_info in roadmap['courses']:
            if course_info['course_name'] not in completed_courses:
                return course_info
        
        # Semua sudah completed
        return None
    
    def recommend_by_level(self, learning_path_name, user_level_id):
        """Recommend course berdasarkan user level dari assessment"""
        roadmap = self.loader.get_roadmap(learning_path_name)
        
        if not roadmap:
            return None
        
        # Cari course dengan level yang sesuai atau lebih tinggi
        for course_info in roadmap['courses']:
            if course_info['level_id'] >= user_level_id:
                return course_info
        
        # Fallback: ambil course pertama
        return roadmap['courses'][0] if roadmap['courses'] else None
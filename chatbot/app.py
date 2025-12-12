# app.py
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import os
from roadmap_loader import RoadmapDataLoader
from roadmap_generator import RoadmapGenerator
from nlp_engine import SimpleNLP, detect_intent, extract_entities
import pandas as pd
import random


# Load environment variables from
load_dotenv()

app = Flask(__name__)
CORS(app)

# ============================================
# SKILL DEFINITIONS PER JOB ROLE
# ============================================
JOB_ROLES = {
    "Android Developer": {
        "description": "Membangun aplikasi mobile Android",
        "skills": [
            {"name": "Kotlin Fundamentals", "level": "Beginner", "courses": ["Memulai Pemrograman dengan Kotlin"]},
            {"name": "Android UI/UX", "level": "Beginner", "courses": ["Belajar Membuat Aplikasi Android untuk Pemula"]},
            {"name": "Android Jetpack", "level": "Intermediate", "courses": ["Belajar Android Jetpack Pro"]},
            {"name": "Android Architecture", "level": "Intermediate", "courses": ["Belajar Fundamental Aplikasi Android"]},
            {"name": "Testing & Debugging", "level": "Advanced", "courses": ["Menjadi Android Developer Expert"]},
            {"name": "App Deployment", "level": "Advanced", "courses": ["Menjadi Android Developer Expert"]}
        ]
    },
    "Web Developer": {
        "description": "Membangun aplikasi dan website",
        "skills": [
            {"name": "HTML & CSS", "level": "Beginner", "courses": ["Belajar Dasar Pemrograman Web"]},
            {"name": "JavaScript", "level": "Beginner", "courses": ["Belajar Dasar Pemrograman JavaScript"]},
            {"name": "Frontend Framework", "level": "Intermediate", "courses": ["Belajar Fundamental Front-End Web Development"]},
            {"name": "Backend Development", "level": "Intermediate", "courses": ["Belajar Membuat Aplikasi Back-End untuk Pemula"]},
            {"name": "API Development", "level": "Advanced", "courses": ["Belajar Fundamental Aplikasi Back-End"]},
            {"name": "DevOps & Deployment", "level": "Advanced", "courses": ["Menjadi Back-End Developer Expert"]}
        ]
    },
    "Machine Learning Engineer": {
        "description": "Membangun model AI dan Machine Learning",
        "skills": [
            {"name": "Python Programming", "level": "Beginner", "courses": ["Memulai Pemrograman dengan Python"]},
            {"name": "Data Analysis", "level": "Beginner", "courses": ["Belajar Dasar Visualisasi Data"]},
            {"name": "Machine Learning Basics", "level": "Intermediate", "courses": ["Belajar Machine Learning untuk Pemula"]},
            {"name": "Deep Learning", "level": "Intermediate", "courses": ["Belajar Fundamental Deep Learning"]},
            {"name": "ML Deployment", "level": "Advanced", "courses": ["Belajar Pengembangan Machine Learning"]},
            {"name": "MLOps", "level": "Advanced", "courses": ["Machine Learning Operations"]}
        ]
    },
    "iOS Developer": {
        "description": "Membangun aplikasi mobile iOS",
        "skills": [
            {"name": "Swift Fundamentals", "level": "Beginner", "courses": ["Memulai Pemrograman Dengan Swift"]},
            {"name": "iOS UI Development", "level": "Beginner", "courses": ["Belajar Membuat Aplikasi iOS untuk Pemula"]},
            {"name": "iOS Networking", "level": "Intermediate", "courses": ["Belajar Fundamental Aplikasi iOS"]},
            {"name": "iOS Architecture", "level": "Intermediate", "courses": ["Belajar Fundamental Aplikasi iOS"]},
            {"name": "iOS Testing", "level": "Advanced", "courses": ["Menjadi iOS Developer Expert"]},
            {"name": "App Store Deployment", "level": "Advanced", "courses": ["Menjadi iOS Developer Expert"]}
        ]
    },
    "Cloud Engineer": {
        "description": "Mengelola infrastruktur cloud",
        "skills": [
            {"name": "Cloud Fundamentals", "level": "Beginner", "courses": ["Belajar Dasar-Dasar Azure Cloud"]},
            {"name": "Networking", "level": "Beginner", "courses": ["Belajar Jaringan Komputer untuk Pemula"]},
            {"name": "Cloud Architecture", "level": "Intermediate", "courses": ["Menjadi Google Cloud Engineer"]},
            {"name": "Container & Kubernetes", "level": "Intermediate", "courses": ["Belajar Membangun Arsitektur Microservices"]},
            {"name": "Cloud Security", "level": "Advanced", "courses": ["Menjadi AWS Solutions Architect Associate"]},
            {"name": "DevOps Practices", "level": "Advanced", "courses": ["Menjadi Azure Cloud Developer"]}
        ]
    },
    "Flutter Developer": {
        "description": "Membangun aplikasi cross-platform dengan Flutter",
        "skills": [
            {"name": "Dart Programming", "level": "Beginner", "courses": ["Memulai Pemrograman dengan Dart"]},
            {"name": "Flutter Basics", "level": "Beginner", "courses": ["Belajar Membuat Aplikasi Flutter untuk Pemula"]},
            {"name": "Flutter State Management", "level": "Intermediate", "courses": ["Belajar Fundamental Aplikasi Flutter"]},
            {"name": "Flutter Networking", "level": "Intermediate", "courses": ["Belajar Fundamental Aplikasi Flutter"]},
            {"name": "Flutter Testing", "level": "Advanced", "courses": ["Menjadi Flutter Developer Expert"]},
            {"name": "Flutter Deployment", "level": "Advanced", "courses": ["Menjadi Flutter Developer Expert"]}
        ]
    }
}

# Assessment Questions
ASSESSMENT_QUESTIONS = {
    "experience": {
        "question": "Berapa lama pengalaman programming kamu?",
        "options": [
            {"text": "Belum pernah / < 6 bulan", "score": 1},
            {"text": "6 bulan - 2 tahun", "score": 2},
            {"text": "> 2 tahun", "score": 3}
        ]
    },
    "interest": {
        "question": "Apa yang paling menarik minatmu?",
        "options": [
            {"text": "📱 Mobile Apps (Android/iOS)", "value": ["Android Developer", "iOS Developer", "Flutter Developer"]},
            {"text": "🌐 Website & Web Apps", "value": ["Web Developer"]},
            {"text": "🤖 AI & Data Science", "value": ["Machine Learning Engineer"]},
            {"text": "☁️ Cloud & Infrastructure", "value": ["Cloud Engineer"]}
        ]
    },
    "platform": {
        "question": "Platform mana yang kamu minati untuk mobile development?",
        "options": [
            {"text": "Android (Kotlin)", "value": "Android Developer"},
            {"text": "iOS (Swift)", "value": "iOS Developer"},
            {"text": "Cross-platform (Flutter)", "value": "Flutter Developer"}
        ]
    }
}

# ============================================
# DYNAMIC COURSE ENRICHMENT FROM API
# ============================================
def enrich_job_roles_from_api(loader):
    """Enrich JOB_ROLES dengan data terbaru dari API"""
    if not loader or not loader.courses:
        return JOB_ROLES
    
    enriched_roles = {k: dict(v) for k, v in JOB_ROLES.items()}  # Deep copy
    
    # Mapping learning path name ke job role
    LP_TO_ROLE_MAP = {
        "Android Developer": "Android Developer",
        "iOS Developer": "iOS Developer", 
        "Multi-Platform App Developer": "Flutter Developer",
        "Front-End Web Developer": "Web Developer",
        "Back-End Developer": "Web Developer",
        "Machine Learning Developer": "Machine Learning Engineer",
        "Google Cloud Engineer": "Cloud Engineer",
    }
    
    for lp_name, roadmap in loader.roadmaps.items():
        role_name = LP_TO_ROLE_MAP.get(lp_name)
        if not role_name or role_name not in enriched_roles:
            continue
        
        # Get API courses for this learning path
        api_courses = [c['course_name'] for c in roadmap['courses']]
        
        # Update courses dari API untuk setiap skill
        for skill in enriched_roles[role_name]['skills']:
            for api_course in api_courses:
                # Match by keyword
                skill_keywords = skill['name'].lower().split()
                if any(kw in api_course.lower() for kw in skill_keywords):
                    if api_course not in skill['courses']:
                        skill['courses'].append(api_course)
    
    print("✅ JOB_ROLES enriched with API data")
    return enriched_roles

# Session storage
user_sessions = {}

# ============================================
# INITIALIZATION
# ============================================
print("🚀 Initializing Dicoding Learning Buddy...\n")

# Get API key from environment variable
api_key = os.getenv('SUPABASE_API_KEY')

if not api_key:
    print("⚠️ WARNING: SUPABASE_API_KEY not found in environment variables!")
    print("   Please create a .env file with SUPABASE_API_KEY=your_key")
    api_key = None

try:
    if api_key:
        loader = RoadmapDataLoader(api_key)
        roadmap_gen = RoadmapGenerator(loader)
        
        if not loader.roadmaps:
            print("⚠️ No data from API, using local job roles data")
        else:
            print(f"✅ Successfully built {len(loader.roadmaps)} roadmaps")
            # TAMBAHKAN INI: Enrich JOB_ROLES dengan data API
            JOB_ROLES = enrich_job_roles_from_api(loader)
    else:
        loader = None
        roadmap_gen = None
        print("⚠️ Running without API connection")
    
except Exception as e:
    print(f"⚠️ API load warning: {str(e)}")
    loader = None
    roadmap_gen = None

# Load student progress
try:
    progress_df = pd.read_csv('data/student_progress.csv')
    progress_df['exam_score'] = pd.to_numeric(progress_df['exam_score'], errors='coerce')
    progress_df['completed_tutorials'] = pd.to_numeric(progress_df['completed_tutorials'], errors='coerce')
    progress_df['active_tutorials'] = pd.to_numeric(progress_df['active_tutorials'], errors='coerce')
    print(f"✅ Loaded {len(progress_df)} student progress records")
    print(f"👥 Total unique students: {len(progress_df['name'].unique())}\n")
except Exception as e:
    print(f"⚠️  Failed to load student progress: {str(e)}\n")
    progress_df = pd.DataFrame()

# ============================================
# HELPER FUNCTIONS
# ============================================

def get_session(session_id):
    """Get or create user session"""
    if session_id not in user_sessions:
        user_sessions[session_id] = {
            'state': 'init',
            'user_name': None,
            'selected_role': None,
            'assessment_scores': {},
            'current_question': None
        }
    return user_sessions[session_id]

def analyze_user_skills(user_name, job_role):
    """Analyze user's skill levels based on their course progress"""
    user_data = progress_df[progress_df['name'].str.lower() == user_name.lower()]
    
    if len(user_data) == 0:
        return None
    
    role_skills = JOB_ROLES.get(job_role, {}).get('skills', [])
    skill_analysis = []
    
    for skill in role_skills:
        skill_courses = skill['courses']
        user_courses = user_data[user_data['course_name'].isin(skill_courses)]
        
        if len(user_courses) > 0:
            total_tutorials = user_courses['active_tutorials'].sum()
            completed_tutorials = user_courses['completed_tutorials'].sum()
            graduated_count = user_courses['is_graduated'].sum()
            avg_score = user_courses['exam_score'].mean()
            
            progress_pct = (completed_tutorials / total_tutorials * 100) if total_tutorials > 0 else 0
            
            if graduated_count > 0 and progress_pct >= 100:
                if pd.notna(avg_score) and avg_score >= 80:
                    user_level = "Advanced"
                else:
                    user_level = "Intermediate"
            elif progress_pct >= 50:
                user_level = "Intermediate"
            elif progress_pct > 0:
                user_level = "Beginner"
            else:
                user_level = "Not Started"
            
            skill_analysis.append({
                'skill_name': skill['name'],
                'target_level': skill['level'],
                'user_level': user_level,
                'progress': round(progress_pct, 1),
                'courses': skill_courses,
                'exam_score': avg_score if pd.notna(avg_score) else None,
                'is_completed': graduated_count > 0
            })
        else:
            skill_analysis.append({
                'skill_name': skill['name'],
                'target_level': skill['level'],
                'user_level': "Not Started",
                'progress': 0,
                'courses': skill_courses,
                'exam_score': None,
                'is_completed': False
            })
    
    return skill_analysis

def get_skill_recommendations(skill_analysis):
    """Get course recommendations based on skill gaps"""
    recommendations = []
    
    for skill in skill_analysis:
        if skill['user_level'] == "Not Started" or skill['progress'] < 100:
            for course in skill['courses']:
                if course not in [r['course'] for r in recommendations]:
                    recommendations.append({
                        'skill': skill['skill_name'],
                        'course': course,
                        'priority': 'High' if skill['target_level'] == 'Beginner' else 'Medium',
                        'reason': f"Untuk menguasai {skill['skill_name']}"
                    })
    
    return recommendations[:3]

def generate_skill_roadmap(job_role):
    """Generate visual roadmap for a job role"""
    role_data = JOB_ROLES.get(job_role)
    if not role_data:
        return None
    
    roadmap = f"🎯 **Roadmap: {job_role}**\n"
    roadmap += f"_{role_data['description']}_\n\n"
    
    levels = {"Beginner": [], "Intermediate": [], "Advanced": []}
    for skill in role_data['skills']:
        levels[skill['level']].append(skill)
    
    roadmap += "📗 **BEGINNER LEVEL**\n"
    for i, skill in enumerate(levels['Beginner'], 1):
        roadmap += f"   {i}. {skill['name']}\n"
        roadmap += f"      📚 Course: {skill['courses'][0]}\n"
    
    roadmap += "\n📘 **INTERMEDIATE LEVEL**\n"
    for i, skill in enumerate(levels['Intermediate'], 1):
        roadmap += f"   {i}. {skill['name']}\n"
        roadmap += f"      📚 Course: {skill['courses'][0]}\n"
    
    roadmap += "\n📕 **ADVANCED LEVEL**\n"
    for i, skill in enumerate(levels['Advanced'], 1):
        roadmap += f"   {i}. {skill['name']}\n"
        roadmap += f"      📚 Course: {skill['courses'][0]}\n"
    
    roadmap += f"\n🏆 **GOAL:** Menjadi {job_role} Professional!"
    
    return roadmap

def generate_adaptive_roadmap(user_name, job_role):
    """Generate roadmap dengan progress indicator visual (adaptive)"""
    skill_analysis = analyze_user_skills(user_name, job_role)
    role_data = JOB_ROLES.get(job_role)
    
    if not role_data:
        return None
    
    # Jika tidak ada data skill analysis, fallback ke static roadmap
    if not skill_analysis:
        return generate_skill_roadmap(job_role)
    
    roadmap = f"🎯 **Personal Roadmap: {job_role}**\n"
    roadmap += f"_{role_data['description']}_\n\n"
    
    # Calculate overall progress
    total_progress = sum(s['progress'] for s in skill_analysis) / len(skill_analysis)
    
    # Visual progress bar (10 segments)
    filled = int(total_progress / 10)
    empty = 10 - filled
    progress_bar = "█" * filled + "░" * empty
    roadmap += f"📊 **Overall Progress:** [{progress_bar}] {total_progress:.1f}%\n\n"
    
    # Group skills by level
    levels = {"Beginner": [], "Intermediate": [], "Advanced": []}
    for skill in skill_analysis:
        levels[skill['target_level']].append(skill)
    
    level_icons = {"Beginner": "📗", "Intermediate": "📘", "Advanced": "📕"}
    level_names = ["Beginner", "Intermediate", "Advanced"]
    
    for level_name in level_names:
        skills = levels[level_name]
        if not skills:
            continue
        
        # Calculate level completion
        level_progress = sum(s['progress'] for s in skills) / len(skills) if skills else 0
        level_completed = sum(1 for s in skills if s['is_completed'])
        
        roadmap += f"{level_icons[level_name]} **{level_name.upper()} LEVEL** ({level_completed}/{len(skills)} selesai)\n"
        
        for skill in skills:
            # Status icon based on progress
            if skill['is_completed']:
                status = "✅"
            elif skill['progress'] >= 50:
                status = "🔄"
            elif skill['progress'] > 0:
                status = "🔶"
            else:
                status = "⬜"
            
            # Mini progress bar per skill (5 segments)
            skill_filled = int(skill['progress'] / 20)
            skill_bar = "▓" * skill_filled + "░" * (5 - skill_filled)
            
            roadmap += f"   {status} **{skill['skill_name']}**\n"
            roadmap += f"      [{skill_bar}] {skill['progress']}% | Level: {skill['user_level']}\n"
            
            # Show next action if not completed
            if not skill['is_completed']:
                roadmap += f"      📚 Lanjutkan: {skill['courses'][0]}\n"
            
            roadmap += "\n"
    
    # Add motivational message based on progress
    if total_progress >= 80:
        roadmap += "🏆 **Luar biasa!** Kamu hampir menguasai semua skill!"
    elif total_progress >= 50:
        roadmap += "🔥 **Mantap!** Progress kamu sudah setengah jalan!"
    elif total_progress >= 20:
        roadmap += "💪 **Terus semangat!** Kamu sudah mulai berkembang!"
    else:
        roadmap += "🚀 **Yuk mulai!** Perjalananmu baru dimulai!"
    
    roadmap += f"\n\n🎯 **GOAL:** Menjadi {job_role} Professional!"
    
    return roadmap


def get_user_progress_summary(user_name):
    """Get comprehensive progress summary for a user"""
    user_data = progress_df[progress_df['name'].str.lower() == user_name.lower()]
    
    if len(user_data) == 0:
        return None
    
    total_courses = len(user_data)
    completed_courses = len(user_data[user_data['is_graduated'] == 1])
    in_progress = len(user_data[user_data['is_graduated'] == 0])
    
    total_tutorials = user_data['active_tutorials'].sum()
    completed_tutorials = user_data['completed_tutorials'].sum()
    
    avg_score = user_data[user_data['exam_score'].notna()]['exam_score'].mean()
    
    course_names = user_data['course_name'].tolist()
    skill_areas = []
    for role, data in JOB_ROLES.items():
        for skill in data['skills']:
            for course in skill['courses']:
                if course in course_names:
                    skill_areas.append(skill['name'])
    
    most_active_skill = max(set(skill_areas), key=skill_areas.count) if skill_areas else "Umum"
    
    return {
        'total_courses': total_courses,
        'completed_courses': completed_courses,
        'in_progress': in_progress,
        'total_tutorials': int(total_tutorials),
        'completed_tutorials': int(completed_tutorials),
        'avg_score': round(avg_score, 1) if pd.notna(avg_score) else None,
        'most_active_skill': most_active_skill,
        'overall_progress': round(completed_tutorials / total_tutorials * 100, 1) if total_tutorials > 0 else 0
    }

def handle_nlp_intent(intent_result, session):
    """Handle detected intent and generate response"""
    intent = intent_result['intent']
    entities = extract_entities(intent_result['text'], list(JOB_ROLES.keys()))
    
    user_name = session.get('user_name')
    
    # FIX: Pastikan job_role tidak None
    job_role = entities.get('job_role')
    if not job_role:
        job_role = session.get('selected_role')
    if not job_role:
        job_role = 'Android Developer'  # Default fallback
    
    # DEBUG
    print(f"🔍 handle_nlp_intent: intent={intent}, user_name={user_name}, job_role={job_role}")
    
    # Weekly Progress
    if intent == 'weekly_progress':
        if not user_name:
            return {
                'response': "Untuk melihat progress mingguan, aku perlu tahu namamu dulu. Siapa nama kamu? 😊",
                'quick_replies': ['Mulai']
            }
        
        progress = get_user_progress_summary(user_name)
        if progress:
            response = f"📈 **Progress Minggu Ini - {user_name}**\n\n"
            response += f"🌟 Skill yang paling berkembang: **{progress['most_active_skill']}**\n\n"
            response += f"📚 Tutorial diselesaikan: {progress['completed_tutorials']}/{progress['total_tutorials']}\n"
            response += f"📊 Progress keseluruhan: {progress['overall_progress']}%\n\n"
            
            if progress['overall_progress'] >= 50:
                response += "🔥 Kamu lagi on fire! Pertahankan momentum-nya!"
            elif progress['overall_progress'] >= 20:
                response += "💪 Bagus! Terus tingkatkan progressmu!"
            else:
                response += "🚀 Yuk mulai belajar lebih giat minggu ini!"
            
            return {
                'response': response,
                'quick_replies': ['Lihat Skill Analysis', 'Rekomendasi Kelas', 'Lihat Roadmap']
            }
    
    # Monthly Progress
    elif intent == 'monthly_progress':
        if not user_name:
            return {
                'response': "Untuk melihat progress bulanan, aku perlu tahu namamu dulu. Siapa nama kamu? 😊",
                'quick_replies': ['Mulai']
            }
        
        progress = get_user_progress_summary(user_name)
        if progress:
            response = f"📅 **Progress Bulan Ini - {user_name}**\n\n"
            response += f"🎯 Kelas aktif: {progress['total_courses']}\n"
            response += f"✅ Kelas selesai: {progress['completed_courses']}\n"
            response += f"📚 Tutorial: {progress['completed_tutorials']}/{progress['total_tutorials']}\n"
            response += f"📊 Overall: {progress['overall_progress']}%\n\n"
            response += f"🌟 Skill terfokus: **{progress['most_active_skill']}**"
            
            return {
                'response': response,
                'quick_replies': ['Lihat Skill Analysis', 'Rekomendasi Kelas']
            }
    
    # General Progress
    elif intent == 'general_progress':
        if not user_name:
            return {
                'response': "Untuk melihat progress, aku perlu tahu namamu dulu. Siapa nama kamu? 😊",
                'quick_replies': ['Mulai']
            }
        
        progress = get_user_progress_summary(user_name)
        if progress:
            response = f"📊 **Progress - {user_name}**\n\n"
            response += f"• Total Kelas: {progress['total_courses']}\n"
            response += f"• Selesai: {progress['completed_courses']} ✅\n"
            response += f"• Sedang Berjalan: {progress['in_progress']} 📚\n"
            response += f"• Tutorial: {progress['completed_tutorials']}/{progress['total_tutorials']}\n"
            response += f"• Progress: {progress['overall_progress']}%\n"
            
            if progress['avg_score']:
                response += f"• Rata-rata Nilai: {progress['avg_score']}\n"
            
            return {
                'response': response,
                'quick_replies': ['Cek Skill Analysis', 'Lihat Rekomendasi', 'Progress Mingguan']
            }
    
    # Skill Analysis
    elif intent == 'skill_analysis':
        print(f"🔍 SKILL_ANALYSIS: user_name={user_name}, job_role={job_role}")
        
        if not user_name:
            return {
                'response': "Untuk melihat analisis skill, aku perlu tahu namamu dulu. Siapa nama kamu? 😊",
                'quick_replies': ['Mulai']
            }
        
        skill_analysis = analyze_user_skills(user_name, job_role)
        print(f"🔍 skill_analysis = {skill_analysis}")
        
        # DEBUG
        print(f"🔍 skill_analysis result: {skill_analysis}")
        
        if skill_analysis:
            response = f"🎯 **Skill Analysis - {job_role}**\n\n"
            
            for skill in skill_analysis:
                level_emoji = "🟢" if skill['user_level'] == "Advanced" else ("🟡" if skill['user_level'] in ["Intermediate", "Beginner"] else "⚪")
                response += f"{level_emoji} **{skill['skill_name']}**\n"
                response += f"   Target: {skill['target_level']} | Current: {skill['user_level']}\n"
                response += f"   Progress: {skill['progress']}%\n\n"
            
            return {
                'response': response,
                'quick_replies': ['Lihat Rekomendasi', 'Ganti Job Role', 'Progress Mingguan']
            }
        else:
            return {
                'response': f"Maaf {user_name}, aku tidak menemukan data progress untuk job role {job_role}.",
                'quick_replies': ['Mulai Assessment', 'Lihat Job Role Lain']
            }
    
    # Recommendation
    elif intent == 'recommendation':
        if user_name:
            skill_analysis = analyze_user_skills(user_name, job_role)
            
            if skill_analysis:
                recommendations = get_skill_recommendations(skill_analysis)
                
                if recommendations:
                    response = "📚 **Rekomendasi Kelas Dicoding untuk Kamu:**\n\n"
                    
                    for i, rec in enumerate(recommendations, 1):
                        response += f"{i}. **{rec['course']}**\n"
                        response += f"   🎯 {rec['reason']}\n"
                        response += f"   Priority: {rec['priority']}\n\n"
                    
                    return {
                        'response': response,
                        'quick_replies': ['Mulai Belajar', 'Lihat Skill Analysis', 'Progress Saya']
                    }
        
        # Fallback: show beginner courses
        role_data = JOB_ROLES.get(job_role, {})
        beginner_courses = [s['courses'][0] for s in role_data.get('skills', []) if s['level'] == 'Beginner']
        
        if beginner_courses:
            response = f"📚 **Rekomendasi Kelas untuk {job_role}:**\n\n"
            for i, course in enumerate(beginner_courses, 1):
                response += f"{i}. {course}\n"
            
            return {
                'response': response,
                'quick_replies': ['Mulai Assessment', 'Lihat Job Role Lain']
            }
        # ============================================
        # PROSES NLP INTENT JIKA TERDETEKSI (TAMBAHAN BARU!)
        # ============================================
        if intent_result['intent'] != 'unknown' and intent_result['confidence'] >= 0.3:
            response = handle_nlp_intent(intent_result, session)
            if response:
                return jsonify(response)


        # Roadmap
    elif intent == 'roadmap':
        if user_name:
            # Generate adaptive roadmap with progress for existing users
            roadmap = generate_adaptive_roadmap(user_name, job_role)
        else:
            # Static roadmap for new users
            roadmap = generate_skill_roadmap(job_role)
        
        if roadmap:
            return {
                'response': roadmap,
                'quick_replies': ['Mulai Assessment', 'Lihat Job Role Lain', 'Cek Progress']
            }
    
    # Greeting
    elif intent == 'greeting':
        return {
            'response': "Halo! 👋 Aku **Learning Buddy**, asisten belajar AI-mu!\n\n" +
                       "Untuk memulai, aku perlu tahu minat dan kemampuanmu.\n\n" +
                       "**Pilih salah satu:**\n" +
                       "🎯 **Mulai Assessment** - Jawab beberapa pertanyaan untuk menemukan learning path yang cocok\n" +
                       "📋 **Lihat Job Role** - Pilih langsung job role yang kamu minati",
            'quick_replies': ['Mulai Assessment', 'Lihat Semua Job Role']
        }
    
    # Thanks
    elif intent == 'thanks':
        responses = [
            "Sama-sama! 😊 Ada yang bisa kubantu lagi?",
            "Senang bisa membantu! 🎉 Mau tanya apa lagi?",
            "You're welcome! 💪 Semangat belajarnya ya!"
        ]
        return {
            'response': random.choice(responses),
            'quick_replies': ['Cek Progress', 'Lihat Rekomendasi', 'Mulai Assessment']
        }
    
    # Help
    elif intent == 'help':
        return {
            'response': "🤖 **Learning Buddy Features:**\n\n" +
                       "1️⃣ **Roadmap Rekomendasi** - Dapatkan learning path sesuai minatmu\n" +
                       "2️⃣ **Skill Assessment** - Evaluasi level skill-mu (Beginner/Intermediate/Advanced)\n" +
                       "3️⃣ **Progress Tracking** - Tanya progress belajarmu kapan saja\n" +
                       "4️⃣ **Course Recommendations** - Rekomendasi kelas Dicoding\n\n" +
                       "**Contoh pertanyaan:**\n" +
                       "• \"Skill apa yang berkembang minggu ini?\"\n" +
                       "• \"Rekomendasi kelas untuk saya\"\n" +
                       "• \"Lihat progress saya\"\n\n" +
                       "Ketik 'mulai' untuk memulai! 🚀",
            'quick_replies': ['Mulai', 'Lihat Semua Job Role', 'Mulai Assessment']
        }
    
    # Assessment
    elif intent == 'assessment':
        session['state'] = 'assessment_experience'
        session['assessment_scores'] = {}
        
        q = ASSESSMENT_QUESTIONS['experience']
        options = [opt['text'] for opt in q['options']]
        
        return {
            'response': f"📝 **Skill Assessment**\n\n{q['question']}",
            'state': 'assessment',
            'quick_replies': options
        }
    
    # Job Roles
    elif intent == 'job_roles':
        roles_list = "\n".join([f"• **{role}** - {data['description']}" for role, data in JOB_ROLES.items()])
        return {
            'response': f"🎯 **Job Roles yang Tersedia:**\n\n{roles_list}\n\nPilih salah satu untuk melihat roadmap!",
            'quick_replies': list(JOB_ROLES.keys())[:5]
        }
    
    return None

# Mapping quick reply ke intent
QUICK_REPLY_MAP = {
    # Skill Analysis - TAMBAHKAN SEMUA VARIASI
    'lihat skill analysis': 'skill_analysis',
    'skill analysis': 'skill_analysis',
    'cek skill analysis': 'skill_analysis',
    
    # Recommendation
    'rekomendasi kelas': 'recommendation',
    'lihat rekomendasi kelas': 'recommendation',
    'lihat rekomendasi': 'recommendation',
    
    # Roadmap - TAMBAHKAN SEMUA VARIASI
    'lihat roadmap': 'roadmap',
    
    # Progress
    'progress mingguan': 'weekly_progress',
    'cek progress': 'general_progress',
    'progress saya': 'general_progress',
    'cek progress saya': 'general_progress',
    
    # Common
    'mulai': 'greeting',
    'info': 'help',
    'lihat semua job role': 'job_roles',
    'ganti job role': 'job_roles',
    'lihat job role lain': 'job_roles',
    'mulai assessment': 'assessment',
    'assessment ulang': 'assessment',
    'mulai belajar': 'recommendation',

    # Skill Test
    'mulai tes skill': 'skill_test',
    'lihat roadmap dulu': 'roadmap',
    'pilih role lain': 'job_roles',
    'tes ulang': 'skill_test',
}
# ============================================
# ROUTES
# ============================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/demo')
def demo():
    return render_template('dashboard_demo.html')

@app.route('/static/js/<path:filename>')
def serve_js(filename):
    return send_from_directory('static/js', filename, mimetype='application/javascript')

@app.route('/api/info', methods=['GET'])
def api_info():
    return jsonify({
        'status': 'ok',
        'job_roles': list(JOB_ROLES.keys()),
        'total_skills': sum(len(r['skills']) for r in JOB_ROLES.values()),
        'students_count': len(progress_df['name'].unique()) if not progress_df.empty else 0
    })

@app.route('/api/roles', methods=['GET'])
def get_roles():
    roles = []
    for role_name, role_data in JOB_ROLES.items():
        roles.append({
            'name': role_name,
            'description': role_data['description'],
            'skills_count': len(role_data['skills'])
        })
    return jsonify({'roles': roles})

@app.route('/api/chat', methods=['POST'])
def chat():
    """Main chat endpoint with NLU capabilities"""
    data = request.json
    message = data.get('message', '').strip()
    session_id = data.get('session_id', 'default')
    
    session = get_session(session_id)
    message_lower = message.lower()
    
    # DEBUG
    print(f"DEBUG: message = '{message}', message_lower = '{message_lower}'")
    print(f"DEBUG: session state = '{session.get('state')}'")
    
    # ============================================
    # 1. HANDLE STATE-BASED FLOWS FIRST (PRIORITAS TERTINGGI!)
    # ============================================
    
    # Handle assessment experience question
    if session.get('state') == 'assessment_experience':
        for opt in ASSESSMENT_QUESTIONS['experience']['options']:
            if opt['text'] == message:
                session['assessment_scores']['experience'] = opt['score']
                break
        
        session['state'] = 'assessment_interest'
        q = ASSESSMENT_QUESTIONS['interest']
        options = [opt['text'] for opt in q['options']]
        
        return jsonify({
            'response': f"👍 Noted!\n\n{q['question']}",
            'state': 'assessment',
            'quick_replies': options
        })
    
    # Handle assessment interest question
    if session.get('state') == 'assessment_interest':
        recommended_roles = []
        for opt in ASSESSMENT_QUESTIONS['interest']['options']:
            if opt['text'] == message:
                recommended_roles = opt['value']
                session['assessment_scores']['interest'] = recommended_roles
                break
        
        if any(r in recommended_roles for r in ['Android Developer', 'iOS Developer', 'Flutter Developer']):
            session['state'] = 'assessment_platform'
            q = ASSESSMENT_QUESTIONS['platform']
            options = [opt['text'] for opt in q['options']]
            
            return jsonify({
                'response': f"📱 Menarik! Kamu tertarik mobile development.\n\n{q['question']}",
                'state': 'assessment',
                'quick_replies': options
            })
        else:
            final_role = recommended_roles[0] if recommended_roles else "Web Developer"
            session['selected_role'] = final_role
            session['state'] = 'skill_test_intro'
            
            role_data = JOB_ROLES[final_role]
            skills_preview = "\n".join([f"• {s['name']} ({s['level']})" for s in role_data['skills'][:3]])
            
            return jsonify({
                'response': f"🎉 **Kamu cocok menjadi {final_role}!**\n_{role_data['description']}_\n\n" +
                           f"**Skills yang akan kamu pelajari:**\n{skills_preview}\n...dan lainnya\n\n" +
                           "Sekarang, mari kita tes kemampuan awalmu! 💪",
                'state': 'skill_test_intro',
                'quick_replies': ['Mulai Tes Skill', 'Lihat Roadmap Dulu', 'Pilih Role Lain']
            })
    
    # Handle assessment platform question
    if session.get('state') == 'assessment_platform':
        final_role = None
        for opt in ASSESSMENT_QUESTIONS['platform']['options']:
            if opt['text'] == message:
                final_role = opt['value']
                break
        
        if not final_role:
            final_role = "Android Developer"
        
        session['selected_role'] = final_role
        session['state'] = 'skill_test_intro'
        
        role_data = JOB_ROLES[final_role]
        skills_preview = "\n".join([f"• {s['name']} ({s['level']})" for s in role_data['skills'][:3]])
        
        return jsonify({
            'response': f"🎉 **Kamu cocok menjadi {final_role}!**\n_{role_data['description']}_\n\n" +
                       f"**Skills yang akan kamu pelajari:**\n{skills_preview}\n...dan lainnya\n\n" +
                       "Sekarang, mari kita tes kemampuan awalmu! 💪",
            'state': 'skill_test_intro',
            'quick_replies': ['Mulai Tes Skill', 'Lihat Roadmap Dulu', 'Pilih Role Lain']
        })
    
    # Handle skill test intro
    if session.get('state') == 'skill_test_intro':
        if message_lower == 'mulai tes skill':
            job_role = session.get('selected_role', 'Android Developer')
            session['state'] = 'skill_test'
            session['skill_test_index'] = 0
            session['skill_test_scores'] = {}
            
            skills = JOB_ROLES[job_role]['skills']
            first_skill = skills[0]
            
            return jsonify({
                'response': f"📝 **Tes Kemahiran Skill**\n\n" +
                           f"Pertanyaan 1 dari {len(skills)}:\n\n" +
                           f"**{first_skill['name']}**\n" +
                           f"Seberapa familiar kamu dengan {first_skill['name']}?",
                'state': 'skill_test',
                'quick_replies': ['Belum pernah belajar', 'Sudah belajar dasar', 'Cukup mahir', 'Sangat mahir']
            })
        elif message_lower == 'lihat roadmap dulu':
            job_role = session.get('selected_role', 'Android Developer')
            roadmap = generate_skill_roadmap(job_role)
            return jsonify({
                'response': roadmap + "\n\n💡 Mau lanjut tes skill untuk tahu dari mana mulai belajar?",
                'quick_replies': ['Mulai Tes Skill', 'Pilih Role Lain']
            })
        elif message_lower == 'pilih role lain':
            roles_list = "\n".join([f"• **{role}** - {data['description']}" for role, data in JOB_ROLES.items()])
            session['state'] = 'init'
            return jsonify({
                'response': f"🎯 **Job Roles yang Tersedia:**\n\n{roles_list}\n\nPilih salah satu!",
                'quick_replies': list(JOB_ROLES.keys())[:5]
            })
    
    # Handle skill test questions
    if session.get('state') == 'skill_test':
        job_role = session.get('selected_role', 'Android Developer')
        skills = JOB_ROLES[job_role]['skills']
        current_index = session.get('skill_test_index', 0)
        
        score_map = {
            'belum pernah belajar': 0,
            'sudah belajar dasar': 1,
            'cukup mahir': 2,
            'sangat mahir': 3
        }
        
        if message_lower in score_map:
            current_skill = skills[current_index]
            session['skill_test_scores'][current_skill['name']] = score_map[message_lower]
            
            next_index = current_index + 1
            session['skill_test_index'] = next_index
            
            if next_index < len(skills):
                next_skill = skills[next_index]
                return jsonify({
                    'response': f"👍 Noted!\n\n" +
                               f"Pertanyaan {next_index + 1} dari {len(skills)}:\n\n" +
                               f"**{next_skill['name']}**\n" +
                               f"Seberapa familiar kamu dengan {next_skill['name']}?",
                    'state': 'skill_test',
                    'quick_replies': ['Belum pernah belajar', 'Sudah belajar dasar', 'Cukup mahir', 'Sangat mahir']
                })
            else:
                session['state'] = 'skill_test_complete'
                scores = session['skill_test_scores']
                
                avg_score = sum(scores.values()) / len(scores)
                if avg_score >= 2.5:
                    overall_level = "Advanced"
                    start_from = "Advanced Level"
                elif avg_score >= 1.5:
                    overall_level = "Intermediate"
                    start_from = "Intermediate Level"
                elif avg_score >= 0.5:
                    overall_level = "Beginner"
                    start_from = "Beginner Level"
                else:
                    overall_level = "Pemula Total"
                    start_from = "Awal (Beginner Level)"
                
                response = f"🎉 **Hasil Tes Skill - {job_role}**\n\n"
                response += f"📊 **Level Kamu:** {overall_level}\n"
                response += f"🚀 **Mulai dari:** {start_from}\n\n"
                response += "**Detail per Skill:**\n"
                
                level_names = ['Belum', 'Dasar', 'Cukup', 'Mahir']
                for skill_name, score in scores.items():
                    emoji = "⚪" if score == 0 else ("🟡" if score == 1 else ("🟢" if score == 2 else "🌟"))
                    response += f"{emoji} {skill_name}: {level_names[score]}\n"
                
                recommended_courses = []
                for skill in skills:
                    if scores.get(skill['name'], 0) < 2:
                        recommended_courses.append(skill['courses'][0])
                        if len(recommended_courses) >= 2:
                            break
                
                if recommended_courses:
                    response += f"\n📚 **Rekomendasi Kelas Pertama:**\n"
                    for i, course in enumerate(recommended_courses, 1):
                        response += f"{i}. {course}\n"
                
                return jsonify({
                    'response': response,
                    'state': 'skill_test_complete',
                    'quick_replies': ['Lihat Roadmap', 'Mulai Belajar', 'Tes Ulang', 'Pilih Role Lain']
                })
    
    # Handle post skill test
    if session.get('state') == 'skill_test_complete':
        if message_lower == 'tes ulang':
            session['state'] = 'skill_test_intro'
            return jsonify({
                'response': "Oke, mari kita ulang tes skill! 💪",
                'quick_replies': ['Mulai Tes Skill', 'Pilih Role Lain']
            })
        elif message_lower == 'lihat roadmap':
            job_role = session.get('selected_role', 'Android Developer')
            roadmap = generate_skill_roadmap(job_role)
            return jsonify({
                'response': roadmap,
                'quick_replies': ['Mulai Belajar', 'Pilih Role Lain']
            })
    
    # Handle name input (asking_name state)
    if session.get('state') == 'asking_name':
        session['user_name'] = message
        session['state'] = 'named'
        
        user_data = progress_df[progress_df['name'].str.lower() == message.lower()]
        
        if len(user_data) > 0:
            progress = get_user_progress_summary(message)
            
            response = f"Hai {message}! 👋 Senang bertemu denganmu!\n\n"
            response += f"📊 **Progress Overview:**\n"
            response += f"• Total Kelas: {progress['total_courses']}\n"
            response += f"• Selesai: {progress['completed_courses']} ✅\n"
            response += f"• Overall Progress: {progress['overall_progress']}%\n"
            
            return jsonify({
                'response': response,
                'state': 'named',
                'quick_replies': ['Progress Mingguan', 'Skill Analysis', 'Rekomendasi Kelas']
            })
        else:
            return jsonify({
                'response': f"Halo {message}! 🎉 Selamat datang!\n\nYuk mulai assessment untuk menemukan learning path yang cocok!",
                'state': 'new_user',
                'quick_replies': ['Mulai Assessment', 'Lihat Semua Job Role']
            })
    
    # ============================================
    # 2. HANDLE QUICK REPLY BUTTONS
    # ============================================
    print(f"DEBUG: In QUICK_REPLY_MAP? {message_lower in QUICK_REPLY_MAP}")
    
    if message_lower in QUICK_REPLY_MAP:
        intent_type = QUICK_REPLY_MAP[message_lower]
        print(f"🔘 Quick Reply: '{message}' -> Intent: {intent_type}")
        intent_result = {
            'intent': intent_type,
            'confidence': 1.0,
            'text': message
        }
        response = handle_nlp_intent(intent_result, session)
        if response:
            return jsonify(response)
    
    # ============================================
    # 3. HANDLE JOB ROLE SELECTION
    # ============================================
    if message in JOB_ROLES:
        session['selected_role'] = message
        session['state'] = 'skill_test_intro'
        
        role_data = JOB_ROLES[message]
        skills_preview = "\n".join([f"• {s['name']} ({s['level']})" for s in role_data['skills'][:3]])
        
        return jsonify({
            'response': f"🎯 **{message}**\n_{role_data['description']}_\n\n" +
                       f"**Skills yang akan kamu pelajari:**\n{skills_preview}\n...dan lainnya\n\n" +
                       "Mari kita tes kemampuan awalmu! 💪",
            'state': 'skill_test_intro',
            'quick_replies': ['Mulai Tes Skill', 'Lihat Roadmap Dulu', 'Pilih Role Lain']
        })
    
    # ============================================
    # 4. CHECK IF INPUT IS A USER NAME IN DATABASE
    # ============================================
    user_data = progress_df[progress_df['name'].str.lower() == message.lower()]
    if len(user_data) > 0:
        session['user_name'] = user_data.iloc[0]['name']
        session['state'] = 'named'
        
        progress = get_user_progress_summary(message)
        
        response = f"Hai {session['user_name']}! 👋\n\n"
        response += f"📊 **Progress Overview:**\n"
        response += f"• Total Kelas: {progress['total_courses']}\n"
        response += f"• Selesai: {progress['completed_courses']} ✅\n"
        response += f"• Overall Progress: {progress['overall_progress']}%\n"
        
        return jsonify({
            'response': response,
            'state': 'named',
            'quick_replies': ['Progress Mingguan', 'Skill Analysis', 'Rekomendasi Kelas']
        })
    
    # ============================================
    # 5. USE NLP ENGINE (LOWEST PRIORITY)
    # ============================================
    intent_result = detect_intent(message)
    print(f"🧠 NLP: '{message}' -> Intent: {intent_result['intent']} (confidence: {intent_result['confidence']})")
    
    if intent_result['intent'] != 'unknown' and intent_result['confidence'] >= 0.3:
        response = handle_nlp_intent(intent_result, session)
        if response:
            return jsonify(response)
    
    # ============================================
    # 6. DEFAULT FALLBACK
    # ============================================
    return jsonify({
        'response': "Hmm, aku belum mengerti pertanyaanmu. 🤔\n\n" +
                   "Ketik **'mulai'** untuk memulai assessment!",
        'quick_replies': ['Mulai', 'Info', 'Lihat Semua Job Role']
    })


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🌐 Server running at: http://localhost:5000")
    print("📱 Standalone Chatbot: http://localhost:5000")
    print("🎬 Demo Dashboard: http://localhost:5000/demo")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)
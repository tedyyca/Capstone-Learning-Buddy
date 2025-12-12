# nlp_engine.py
"""
Simple NLP Engine for Intent Recognition
Supports pattern matching, keyword detection, and similarity scoring
"""

import re

class SimpleNLP:
    """Simple NLP engine for intent recognition"""
    
    # Intent definitions dengan patterns dan synonyms
    INTENTS = {
        'weekly_progress': {
            'patterns': [
                r'skill.*(berkembang|meningkat|naik|progress).*minggu',
                r'minggu.*(skill|kemampuan|progress)',
                r'perkembangan.*(minggu|weekly)',
                r'progress.*minggu',
                r'apa.*berkembang.*minggu',
                r'kemajuan.*minggu',
                r'belajar.*apa.*minggu',
            ],
            'keywords': {
                'required': [['minggu', 'weekly', 'pekan', '7 hari', 'seminggu']],
                'optional': [['skill', 'kemampuan', 'progress', 'perkembangan', 'berkembang', 'meningkat', 'naik', 'kemajuan', 'belajar']]
            },
            'examples': [
                'skill apa yang berkembang minggu ini',
                'kemampuan apa yang meningkat minggu ini',
                'progress minggu ini gimana',
                'apa yang sudah saya pelajari minggu ini',
                'perkembangan skill seminggu terakhir',
                'weekly progress saya',
                'kemajuan belajar minggu ini',
                'minggu ini belajar apa',
                'udah belajar apa aja minggu ini'
            ]
        },
        'monthly_progress': {
            'patterns': [
                r'skill.*(berkembang|meningkat|naik|progress).*bulan',
                r'bulan.*(skill|kemampuan|progress)',
                r'perkembangan.*(bulan|monthly)',
                r'progress.*bulan',
            ],
            'keywords': {
                'required': [['bulan', 'monthly', 'sebulan', '30 hari']],
                'optional': [['skill', 'kemampuan', 'progress', 'perkembangan', 'berkembang', 'meningkat']]
            },
            'examples': [
                'skill apa yang berkembang bulan ini',
                'progress bulan ini',
                'perkembangan bulanan'
            ]
        },
        'general_progress': {
            'patterns': [
                r'(lihat|cek|tampilkan|show).*progress',
                r'progress.*(saya|ku|gue|aku)',
                r'berapa.*progress',
                r'sudah.*selesai.*apa',
                r'apa.*sudah.*selesai',
                r'sudah.*belajar.*apa',
                r'gimana.*progress',
                r'progress.*gimana',
            ],
            'keywords': {
                'required': [['progress', 'kemajuan', 'selesai', 'sudah', 'belajar']],
                'optional': [['saya', 'ku', 'aku', 'gue', 'lihat', 'cek', 'gimana']]
            },
            'examples': [
                'lihat progress saya',
                'cek progress',
                'progress saya berapa',
                'sudah selesai apa saja',
                'sudah belajar apa',
                'gimana progress ku',
                'progress gue gimana'
            ]
        },
        'skill_analysis': {
            'patterns': [
                r'(analisis|analysis|cek|lihat).*skill',
                r'skill.*(saya|ku|aku)',
                r'kemampuan.*(saya|ku|aku)',
                r'level.*skill',
                r'skill.*level',
                r'seberapa.*jago',
                r'kemampuan.*apa',
            ],
            'keywords': {
                'required': [['skill', 'kemampuan', 'keahlian', 'kompetensi', 'jago', 'bisa', 'analisis']],
                'optional': [['analisis', 'cek', 'lihat', 'level', 'saya', 'aku']]
            },
            'examples': [
                'analisis skill saya',
                'cek kemampuan saya',
                'skill level saya berapa',
                'seberapa jago saya',
                'kemampuan apa yang sudah saya kuasai',
                'skill saya gimana',
                'lihat skill analysis'
            ]
        },
        'recommendation': {
            'patterns': [
                r'(rekomendasi|saran|suggest).*kelas',
                r'kelas.*(rekomendasi|saran|selanjutnya)',
                r'(harus|sebaiknya).*belajar.*apa',
                r'apa.*(harus|sebaiknya).*belajar',
                r'mau.*belajar.*apa',
                r'next.*course',
                r'course.*selanjutnya',
                r'kelas.*selanjutnya',
                r'lanjut.*belajar.*apa',
                r'kasih.*(saran|rekomendasi)',
            ],
            'keywords': {
                'required': [['rekomendasi', 'saran', 'suggest', 'selanjutnya', 'next', 'harus', 'sebaiknya', 'lanjut', 'kasih']],
                'optional': [['kelas', 'course', 'belajar', 'pelajari']]
            },
            'examples': [
                'rekomendasi kelas untuk saya',
                'saran kelas selanjutnya',
                'harus belajar apa selanjutnya',
                'next course apa',
                'kelas apa yang harus saya ambil',
                'lanjut belajar apa ya',
                'kasih saran dong',
                'rekomendasikan kelas'
            ]
        },
        'roadmap': {
            'patterns': [
                r'(lihat|tampilkan|show).*roadmap',
                r'roadmap.*(saya|untuk)',
                r'learning.*path',
                r'jalur.*belajar',
                r'urutan.*belajar',
            ],
            'keywords': {
                'required': [['roadmap', 'path', 'jalur', 'urutan']],
                'optional': [['belajar', 'learning', 'lihat', 'tampilkan']]
            },
            'examples': [
                'lihat roadmap saya',
                'tampilkan learning path',
                'jalur belajar android',
                'urutan belajar web developer'
            ]
        },
        'greeting': {
            'patterns': [
                r'^(halo|hai|hi|hello|hey|hei|p|yo|woi)$',
                r'^selamat.*(pagi|siang|sore|malam)$',
            ],
            'keywords': {
                'required': [['halo', 'hai', 'hi', 'hello', 'hey', 'hei', 'selamat', 'p', 'yo', 'woi']],
                'optional': []
            },
            'examples': ['halo', 'hai', 'hi', 'hello', 'selamat pagi', 'hey', 'p']
        },
        'thanks': {
            'patterns': [
                r'(terima\s*kasih|thanks|thank\s*you|makasih|thx|tq|trims)',
            ],
            'keywords': {
                'required': [['terima kasih', 'thanks', 'makasih', 'thx', 'tq', 'thank', 'trims']],
                'optional': []
            },
            'examples': ['terima kasih', 'thanks', 'makasih', 'thx', 'trims']
        },
        'help': {
            'patterns': [
                r'(bantuan|help|tolong|bantu|cara.*pakai|gimana.*cara)',
                r'bisa.*apa.*saja',
                r'fitur.*apa',
            ],
            'keywords': {
                'required': [['bantuan', 'help', 'tolong', 'bantu', 'cara', 'fitur', 'bisa']],
                'optional': [['pakai', 'gunakan', 'apa']]
            },
            'examples': ['bantuan', 'help', 'cara pakai', 'bisa apa saja', 'fitur apa aja']
        },
        'assessment': {
            'patterns': [
                r'(mulai|start).*assessment',
                r'^assessment$',
                r'tes.*kemampuan',
                r'evaluasi.*skill',
                r'ikut.*tes',
            ],
            'keywords': {
                'required': [['assessment', 'tes', 'evaluasi', 'uji']],
                'optional': [['mulai', 'start', 'kemampuan', 'skill', 'ikut']]
            },
            'examples': ['mulai assessment', 'tes kemampuan', 'evaluasi skill', 'ikut tes']
        },
        'job_roles': {
            'patterns': [
                r'(lihat|tampilkan).*job.*role',
                r'job.*role.*apa',
                r'karir.*apa.*saja',
                r'profesi.*apa',
                r'mau.*jadi.*apa',
                r'pilihan.*karir',
            ],
            'keywords': {
                'required': [['job', 'role', 'karir', 'profesi', 'pekerjaan', 'jadi']],
                'optional': [['lihat', 'apa', 'saja', 'pilihan']]
            },
            'examples': ['lihat job role', 'karir apa saja', 'mau jadi apa', 'pilihan karir']
        }
    }
    
    # Synonym mapping untuk normalisasi
    SYNONYMS = {
        'skill': ['skill', 'kemampuan', 'keahlian', 'kompetensi', 'ability'],
        'progress': ['progress', 'kemajuan', 'perkembangan', 'pencapaian'],
        'berkembang': ['berkembang', 'meningkat', 'naik', 'bertambah', 'improve', 'growing', 'bagus'],
        'minggu': ['minggu', 'weekly', 'pekan', 'seminggu', 'week'],
        'bulan': ['bulan', 'monthly', 'sebulan', 'month'],
        'belajar': ['belajar', 'learn', 'pelajari', 'study', 'kursus'],
        'lihat': ['lihat', 'cek', 'tampilkan', 'show', 'display', 'tunjukkan', 'kasih'],
        'rekomendasi': ['rekomendasi', 'saran', 'suggest', 'recommend', 'anjuran'],
        'saya': ['saya', 'aku', 'ku', 'gue', 'gw', 'my', 'i', 'gua'],
        'apa': ['apa', 'gimana', 'bagaimana', 'what', 'how'],
    }
    
    @classmethod
    def normalize_text(cls, text):
        """Normalize text: lowercase, remove extra spaces, handle typos"""
        text = text.lower().strip()
        text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
        text = re.sub(r'[^\w\s]', '', text)  # Remove punctuation
        return text
    
    @classmethod
    def expand_synonyms(cls, text):
        """Expand text to include synonym variations"""
        words = text.split()
        expanded_words = set(words)
        
        for word in words:
            for base, syns in cls.SYNONYMS.items():
                if word in syns:
                    expanded_words.update(syns)
        
        return expanded_words
    
    @classmethod
    def calculate_similarity(cls, text, examples):
        """Calculate similarity between text and example sentences"""
        text_words = cls.expand_synonyms(cls.normalize_text(text))
        
        best_score = 0
        for example in examples:
            example_words = set(cls.normalize_text(example).split())
            
            # Jaccard similarity
            intersection = len(text_words & example_words)
            union = len(text_words | example_words)
            
            if union > 0:
                score = intersection / union
                best_score = max(best_score, score)
        
        return best_score
    
    @classmethod
    def check_keywords(cls, text, keywords_config):
        """Check if required and optional keywords are present"""
        text_lower = cls.normalize_text(text)
        text_words = cls.expand_synonyms(text_lower)
        
        # Check required keywords (at least one from each group)
        required_score = 0
        for keyword_group in keywords_config.get('required', []):
            if any(kw in text_lower or kw in text_words for kw in keyword_group):
                required_score += 1
        
        # All required groups must have at least one match
        required_match = required_score == len(keywords_config.get('required', []))
        
        # Check optional keywords (bonus score)
        optional_score = 0
        for keyword_group in keywords_config.get('optional', []):
            if any(kw in text_lower or kw in text_words for kw in keyword_group):
                optional_score += 0.5
        
        return required_match, optional_score
    
    @classmethod
    def detect_intent(cls, text):
        """Detect user intent from text"""
        text_normalized = cls.normalize_text(text)
        
        best_intent = None
        best_score = 0
        confidence = 0
        
        for intent_name, intent_data in cls.INTENTS.items():
            score = 0
            
            # 1. Check regex patterns (highest weight)
            for pattern in intent_data['patterns']:
                if re.search(pattern, text_normalized):
                    score += 3
                    break
            
            # 2. Check keywords
            required_match, optional_score = cls.check_keywords(text, intent_data['keywords'])
            if required_match:
                score += 2 + optional_score
            
            # 3. Calculate similarity with examples
            similarity = cls.calculate_similarity(text, intent_data['examples'])
            score += similarity * 2
            
            if score > best_score:
                best_score = score
                best_intent = intent_name
                confidence = min(score / 5, 1.0)  # Normalize to 0-1
        
        # Only return intent if confidence is above threshold
        if confidence >= 0.3:
            return {
                'intent': best_intent,
                'confidence': round(confidence, 2),
                'text': text
            }
        
        return {
            'intent': 'unknown',
            'confidence': 0,
            'text': text
        }
    
    @classmethod
    def extract_entities(cls, text, job_roles=None):
        """Extract entities from text (time period, job role, etc)"""
        entities = {}
        text_lower = text.lower()
        
        # Extract time period
        if any(w in text_lower for w in ['minggu', 'weekly', 'seminggu', 'pekan']):
            entities['time_period'] = 'week'
        elif any(w in text_lower for w in ['bulan', 'monthly', 'sebulan']):
            entities['time_period'] = 'month'
        elif any(w in text_lower for w in ['hari', 'today', 'daily']):
            entities['time_period'] = 'day'
        
        # Extract job role mentions
        if job_roles:
            for role in job_roles:
                if role.lower() in text_lower:
                    entities['job_role'] = role
                    break
        
        # Check for role keywords
        role_keywords = {
            'android': 'Android Developer',
            'ios': 'iOS Developer',
            'web': 'Web Developer',
            'flutter': 'Flutter Developer',
            'ml': 'Machine Learning Engineer',
            'machine learning': 'Machine Learning Engineer',
            'cloud': 'Cloud Engineer',
            'ai': 'Machine Learning Engineer',
            'data science': 'Machine Learning Engineer'
        }
        
        for keyword, role in role_keywords.items():
            if keyword in text_lower:
                entities['job_role'] = role
                break
        
        return entities


# Fungsi helper untuk kemudahan penggunaan
def detect_intent(text):
    """Shortcut function to detect intent"""
    return SimpleNLP.detect_intent(text)

def extract_entities(text, job_roles=None):
    """Shortcut function to extract entities"""
    return SimpleNLP.extract_entities(text, job_roles)
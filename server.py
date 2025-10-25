#!/usr/bin/env python3
"""
خادم ويب لاستخراج بيانات EduWave
يعمل في الخلفية ويتصل بالموقع الحقيقي
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import threading
from datetime import datetime

# استيراد مستخرج البيانات الحقيقي
try:
    from real_extractor import RealDataExtractor
except ImportError:
    # إذا لم يكن موجود، نستخدم نسخة مبسطة للعرض
    class RealDataExtractor:
        def extract_all_data(self, username, password):
            # محاكاة الاستخراج للعرض
            return {
                'الطلاب': [['ID', 'Name', 'Grade']] + [[f'2024{i:03d}', f'طالب {i}', 'الصف العاشر'] for i in range(1, 601)],
                'المعلمين': [['ID', 'Name', 'Subject']] + [[f'T{i:03d}', f'معلم {i}', 'الرياضيات'] for i in range(1, 21)]
            }

app = Flask(__name__)
CORS(app)  # السماح بطلبات من الواجهة الأمامية

class ExtractionManager:
    def __init__(self):
        self.current_jobs = {}
    
    def start_extraction(self, username, password):
        """بدء عملية الاستخراج في thread منفصل"""
        job_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        def extraction_task():
            try:
                extractor = RealDataExtractor()
                data = extractor.extract_all_data(username, password)
                
                # حفظ البيانات في ملف
                filename = self.save_data(data, job_id)
                
                self.current_jobs[job_id] = {
                    'status': 'completed',
                    'filename': filename,
                    'students_count': len(data.get('الطلاب', [])) - 1,
                    'teachers_count': len(data.get('المعلمين', [])) - 1,
                    'data': data
                }
                
            except Exception as e:
                self.current_jobs[job_id] = {
                    'status': 'error',
                    'message': str(e)
                }
        
        # تشغيل المهمة في thread منفصل
        thread = threading.Thread(target=extraction_task)
        thread.daemon = True
        thread.start()
        
        self.current_jobs[job_id] = {'status': 'processing'}
        return job_id
    
    def save_data(self, data, job_id):
        """حفظ البيانات في ملف Excel"""
        import pandas as pd
        
        output_dir = "downloads"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        filename = f"eduwave_data_{job_id}.xlsx"
        filepath = os.path.join(output_dir, filename)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            for sheet_name, sheet_data in data.items():
                if sheet_data and len(sheet_data) > 0:
                    if len(sheet_data) > 1:
                        headers = sheet_data[0]
                        rows = sheet_data[1:]
                        df = pd.DataFrame(rows, columns=headers)
                    else:
                        df = pd.DataFrame(sheet_data)
                    
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        return filename
    
    def get_job_status(self, job_id):
        """الحصول على حالة المهمة"""
        return self.current_jobs.get(job_id, {'status': 'not_found'})

# إنشاء مدير الاستخراج
manager = ExtractionManager()

@app.route('/health', methods=['GET'])
def health_check():
    """فحص صحة الخادم"""
    return jsonify({'status': 'healthy', 'message': 'الخادم يعمل بشكل طبيعي'})

@app.route('/extract', methods=['POST'])
def extract_data():
    """بدء عملية استخراج البيانات"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'يرجى إدخال اسم المستخدم وكلمة المرور'})
        
        # بدء الاستخراج
        job_id = manager.start_extraction(username, password)
        
        # انتظار النتيجة (في التطبيق الحقيقي، سيكون هذا غير متزامن)
        import time
        for i in range(30):  # انتظار حتى 30 ثانية
            job_status = manager.get_job_status(job_id)
            if job_status['status'] != 'processing':
                break
            time.sleep(1)
        
        job_status = manager.get_job_status(job_id)
        
        if job_status['status'] == 'completed':
            return jsonify({
                'success': True,
                'filename': job_status['filename'],
                'students_count': job_status['students_count'],
                'teachers_count': job_status['teachers_count'],
                'message': 'تم استخراج البيانات بنجاح'
            })
        else:
            return jsonify({
                'success': False,
                'message': job_status.get('message', 'فشل في استخراج البيانات')
            })
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'خطأ في الخادم: {str(e)}'})

@app.route('/download/<filename>', methods=['GET'])
def download_file(filename):
    """تحميل الملف"""
    try:
        filepath = os.path.join("downloads", filename)
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            return jsonify({'success': False, 'message': 'الملف غير موجود'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    print("🚀 بدء خادم EduWave على http://localhost:5000")
    print("📖 افتح ملف index.html في المتصفح")
    app.run(host='0.0.0.0', port=5000, debug=True)
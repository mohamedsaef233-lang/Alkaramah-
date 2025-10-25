// تطبيق ويب EduWave - الواجهة الأمامية
class EduWaveWebApp {
    constructor() {
        this.serverUrl = 'http://localhost:5000'; // خادم البايثون
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.checkServerStatus();
    }

    setupEventListeners() {
        const form = document.getElementById('extractForm');
        form.addEventListener('submit', (e) => this.handleExtraction(e));
        
        const downloadBtn = document.getElementById('downloadBtn');
        downloadBtn.addEventListener('click', () => this.downloadFile());
    }

    async checkServerStatus() {
        try {
            const response = await fetch(`${this.serverUrl}/health`);
            if (response.ok) {
                console.log('✅ الخادم يعمل');
            }
        } catch (error) {
            this.showError('❌ الخادم غير متوفر. يرجى تشغيل خادم البايثون أولاً.');
        }
    }

    async handleExtraction(e) {
        e.preventDefault();
        
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        
        if (!username || !password) {
            this.showError('⚠️ يرجى إدخال اسم المستخدم وكلمة المرور');
            return;
        }

        this.showProgress(0, 'جاري التحضير...');
        this.toggleForm(false);

        try {
            // بدء الاستخراج
            const response = await fetch(`${this.serverUrl}/extract`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ username, password })
            });

            if (!response.ok) {
                throw new Error('فشل في الاتصال بالخادم');
            }

            const data = await response.json();
            
            if (data.success) {
                this.showSuccess(data);
            } else {
                this.showError(data.message || 'فشل في استخراج البيانات');
            }

        } catch (error) {
            this.showError(`❌ خطأ: ${error.message}`);
        } finally {
            this.toggleForm(true);
        }
    }

    showProgress(percent, message) {
        const progressSection = document.getElementById('progressSection');
        const progressBar = document.getElementById('progressBar');
        const progressText = document.getElementById('progressText');
        
        progressSection.style.display = 'block';
        progressBar.style.width = percent + '%';
        progressText.textContent = message;
    }

    showSuccess(data) {
        const resultSection = document.getElementById('resultSection');
        const resultDetails = document.getElementById('resultDetails');
        
        resultDetails.innerHTML = `
            <div class="result-stats">
                <p><strong>الطلاب:</strong> ${data.students_count} طالب</p>
                <p><strong>المعلمين:</strong> ${data.teachers_count} معلم</p>
                <p><strong>الملف:</strong> ${data.filename}</p>
            </div>
        `;
        
        resultSection.style.display = 'block';
        this.currentFile = data.filename;
    }

    showError(message) {
        const resultSection = document.getElementById('resultSection');
        const resultDetails = document.getElementById('resultDetails');
        
        resultDetails.innerHTML = `
            <div class="result-stats">
                <p style="color: #e74c3c;">${message}</p>
            </div>
        `;
        
        resultSection.style.display = 'block';
        resultSection.querySelector('.result-card').classList.add('error');
    }

    async downloadFile() {
        if (!this.currentFile) return;
        
        try {
            const response = await fetch(`${this.serverUrl}/download/${this.currentFile}`);
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = this.currentFile;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
            }
        } catch (error) {
            this.showError('❌ فشل في تحميل الملف');
        }
    }

    toggleForm(enable) {
        const form = document.getElementById('extractForm');
        const button = document.getElementById('extractBtn');
        
        form.querySelectorAll('input, button').forEach(element => {
            element.disabled = !enable;
        });
        
        button.innerHTML = enable ? 
            '<i class="fas fa-play"></i> بدء الاستخراج' : 
            '<i class="fas fa-spinner fa-spin"></i> جاري العمل...';
    }
}

// بدء التطبيق عند تحميل الصفحة
document.addEventListener('DOMContentLoaded', () => {
    new EduWaveWebApp();
});
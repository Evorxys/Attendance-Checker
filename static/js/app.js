// static/js/app.js

// Register Service Worker for PWA
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/static/sw.js')
            .then(reg => console.log('Service Worker registered'))
            .catch(err => console.log('Service Worker registration failed', err));
    });
}

// PWA Install Prompt
let deferredPrompt;

window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredPrompt = e;
    showInstallPromotion();
});

function showInstallPromotion() {
    const installPrompt = document.createElement('div');
    installPrompt.className = 'install-prompt show';
    installPrompt.innerHTML = `
        <span>📱 Install this app for offline access</span>
        <button class="install-btn" onclick="installApp()">Install</button>
    `;
    document.querySelector('.container').prepend(installPrompt);
}

async function installApp() {
    if (!deferredPrompt) return;
    
    deferredPrompt.prompt();
    const { outcome } = await deferredPrompt.userChoice;
    console.log(`User response: ${outcome}`);
    deferredPrompt = null;
    
    document.querySelector('.install-prompt').remove();
}

// Load Programs
async function loadPrograms() {
    try {
        const res = await fetch('/api/programs');
        const programs = await res.json();
        
        const list = document.getElementById('programList');
        
        if (programs.length === 0) {
            list.innerHTML = '<div class="empty-state">No programs yet. Create one to get started!</div>';
            return;
        }
        
        list.innerHTML = programs.map(p => `
            <div class="program-item">
                <div class="program-info">
                    <h3>${p.name}</h3>
                    <p>📅 Date: ${p.date}</p>
                    <p>🕒 Created: ${new Date(p.created_at).toLocaleString()}</p>
                </div>
                <a href="/attendance?id=${p.id}" class="view-btn">
                    View Attendance
                </a>
            </div>
        `).join('');
    } catch (err) {
        console.error('Error loading programs:', err);
        document.getElementById('programList').innerHTML = 
            '<div class="empty-state">Error loading programs. Please refresh.</div>';
    }
}

// Create Program Form Handler
const programForm = document.getElementById('programForm');
if (programForm) {
    programForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const name = document.getElementById('programName').value;
        const date = document.getElementById('programDate').value;
        
        try {
            const res = await fetch('/api/programs', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ name, date })
            });
            
            if (res.ok) {
                document.getElementById('programName').value = '';
                document.getElementById('programDate').value = '';
                loadPrograms();
            }
        } catch (err) {
            console.error('Error creating program:', err);
            alert('Failed to create program. Please try again.');
        }
    });
}

// Initialize
if (document.getElementById('programList')) {
    loadPrograms();
}

// Set today's date as default
const dateInput = document.getElementById('programDate');
if (dateInput) {
    dateInput.value = new Date().toISOString().split('T')[0];
}

// Product: Secret Diary Storage Engine (Serverless Edition)
const STORAGE_KEY = 'diary_app_data';
const SETTINGS_KEY = 'diary_app_settings';

const Storage = {
    async init() {
        if (!localStorage.getItem(STORAGE_KEY)) {
            try {
                const response = await fetch('./diary_data.json');
                const data = await response.json();
                localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
            } catch (e) {
                console.error('Failed to load initial data', e);
                localStorage.setItem(STORAGE_KEY, JSON.stringify([]));
            }
        }
        if (!localStorage.getItem(SETTINGS_KEY)) {
            localStorage.setItem(SETTINGS_KEY, JSON.stringify({
                title: '天青色的朋友 - 日记',
                username: '天青色等烟雨',
                avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Felix',
                gender: 'male' // 'male' or 'female'
            }));
        }
    },

    getEntries() {
        return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
    },

    saveEntry(entry) {
        const entries = this.getEntries();
        entries.unshift(entry); // New entries at the top
        localStorage.setItem(STORAGE_KEY, JSON.stringify(entries));
    },

    deleteEntry(id) {
        const entries = this.getEntries();
        const filtered = entries.filter(e => e.id !== id);
        localStorage.setItem(STORAGE_KEY, JSON.stringify(filtered));
        return filtered;
    },

    getSettings() {
        return JSON.parse(localStorage.getItem(SETTINGS_KEY) || '{}');
    },

    updateSettings(newSettings) {
        const settings = this.getSettings();
        const updated = { ...settings, ...newSettings };
        localStorage.setItem(SETTINGS_KEY, JSON.stringify(updated));
        return updated;
    }
};

window.DiaryStorage = Storage;

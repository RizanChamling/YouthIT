class CourseTimer {
    constructor() {
        this.timeSpent = 0;
        this.minTimeRequired = 0;
        this.sectionId = null;
        this.csrfToken = null;
        this.isCompleted = false;
        this.lastSaveTime = 0;
        this.timerInterval = null;
        this.saveInterval = null;
        this.saveTimeout = null; // ✅ For debounce
        this.isSaving = false;   // ✅ Prevent concurrent saves
        this.isInitialized = false;

        window.logger.info('[Timer] Initializing course timer');
        this.initializeWithConfig();
    }

    formatTime(seconds) {
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        return `${minutes}m ${remainingSeconds}s`;
    }

    updateProgress() {
        try {
            const progressPercent = Math.min((this.timeSpent / this.minTimeRequired) * 100, 100);
            const progressBar = document.getElementById('timeProgress');
            if (progressBar) {
                progressBar.style.width = `${progressPercent}%`;
                progressBar.setAttribute('aria-valuenow', progressPercent);
            }
            const timeSpentEl = document.getElementById('timeSpent');
            if (timeSpentEl) {
                timeSpentEl.textContent = this.formatTime(this.timeSpent);
            }
            const progressPercentEl = document.getElementById('progressPercent');
            if (progressPercentEl) {
                progressPercentEl.textContent = `${Math.round(progressPercent)}%`;
            }

            // ✅ Reduced logging spam: Logs only every 10 seconds
            if (this.timeSpent % 10 === 0) {
                window.logger.debug('[Timer] Progress updated:', {
                    timeSpent: this.timeSpent,
                    progressPercent,
                });
            }
        } catch (error) {
            window.logger.error('[Timer] Error updating progress:', error);
        }
    }

    debounceSaveProgress() {
        clearTimeout(this.saveTimeout);
        this.saveTimeout = setTimeout(() => this.saveProgress(), 500); // ✅ Save after 500ms delay
    }

    async saveProgress() {
        if (!this.csrfToken) {
            window.logger.error('[Timer] CSRF token is missing, skipping save');
            return;
        }

        if (this.timeSpent > this.minTimeRequired) {
            window.logger.info('[Timer] Time already met, skipping database update');
            return;
        }

        if (this.timeSpent === this.lastSaveTime) {
            window.logger.debug('[Timer] Skipping save: No new progress');
            return;
        }

        if (this.isSaving) return; // ✅ Prevent concurrent saves
        this.isSaving = true;

        this.lastSaveTime = this.timeSpent;

        try {
            window.logger.info('[Timer] Saving progress:', {
                timeSpent: this.timeSpent,
                sectionId: this.sectionId
            });

            const updateUrl = '/course/update_progress/';
            const response = await fetch(updateUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.csrfToken
                },
                body: JSON.stringify({
                    section_id: this.sectionId,
                    time_spent: this.timeSpent
                })
            });

            if (!response.ok) throw new Error(`HTTP error! Status: ${response.status}`);

            const data = await response.json();
            window.logger.debug('[Timer] saveProgress response:', data);
            if (data.status !== 'success') throw new Error('Backend error: ' + data.message);

            this.lastSaveTime = this.timeSpent;
            window.logger.info('[Timer] Progress saved successfully:', this.timeSpent);

            if (this.timeSpent > this.minTimeRequired) {
                window.logger.info('[Timer] Minimum time met, stopping progress updates');
                this.clearIntervals(); // ✅ Stop intervals when time is met
            }
        } catch (error) {
            window.logger.error('[Timer] Error saving progress:', error);
        } finally {
            this.isSaving = false;
        }
    }

    async initializeWithConfig() {
        window.logger.debug('[Timer] initializeWithConfig called');
        const configElement = document.getElementById('timerConfig');
        if (!configElement) {
            window.logger.error('[Timer] Timer config element not found');
            return;
        }

        try {
            const rawConfig = configElement.textContent.trim();
            let config = JSON.parse(rawConfig);

            window.logger.info('[Timer] Config loaded:', config);

            this.timeSpent = Math.max(0, parseInt(config.initialTimeSpent) || 0);
            this.minTimeRequired = Math.max(0, parseInt(config.minTimeRequired));
            this.sectionId = config.sectionId;
            this.csrfToken = config.csrfToken;
            this.isCompleted = Boolean(config.isCompleted);
            this.lastSaveTime = this.timeSpent;

            this.isInitialized = true;
            this.updateProgress();
            this.initTimer();
            this.initSaveInterval(); // ✅ Initialize save interval
            this.setupVisibilityHandler();
            this.setupBeforeUnloadHandler();
        } catch (error) {
            window.logger.error('[Timer] Initialization error:', error);
        }
    }

    initTimer() {
        if (!this.isInitialized) {
            window.logger.warn('[Timer] Timer not initialized, skipping initTimer');
            return;
        }
    
        if (this.timerInterval) return; // ✅ Prevent duplicate intervals
    
        this.timerInterval = setInterval(() => {
            if (this.timeSpent >= this.minTimeRequired) {
                this.clearIntervals();
                this.updateProgress();   // ✅ Update the UI one last time
                this.saveProgress();     // ✅ Save the final progress
                window.logger.info('[Timer] Minimum time reached, stopping timer and saving progress');
                return;
            }
            this.timeSpent++;
            this.updateProgress();
        }, 1000);
    
        window.logger.info('[Timer] Timer interval set:', this.timerInterval);
    }
    
    

    initSaveInterval() {
        if (this.saveInterval) return; // ✅ Prevent duplicate intervals

        this.saveInterval = setInterval(() => {
            this.debounceSaveProgress(); // ✅ Use debounced save
        }, 30000);

        window.logger.info('[Timer] Save interval set for every 30 seconds');
    }

    setupVisibilityHandler() {
        document.addEventListener('visibilitychange', () => {
            if (!this.isInitialized) return;

            if (document.visibilityState === 'visible') {
                if (!this.timerInterval) this.initTimer();
                if (!this.saveInterval) this.initSaveInterval();
            }
        });
    }

    setupBeforeUnloadHandler() {
        window.addEventListener('pagehide', () => {
            navigator.sendBeacon('/course/update_progress/', JSON.stringify({
                section_id: this.sectionId,
                time_spent: this.timeSpent,
                csrfmiddlewaretoken: this.csrfToken
            }));
            window.logger.info('[Timer] Page hidden - Saving progress with beacon');
        }, { once: true }); // ✅ Only triggers once per page load
    }

    clearIntervals() {
        if (this.timerInterval) clearInterval(this.timerInterval);
        if (this.saveInterval) clearInterval(this.saveInterval);
        this.timerInterval = null;
        this.saveInterval = null;
    }
}

class CourseTimer {
  constructor() {
      this.timeSpent = 0;
      this.minTimeRequired = 0;
      this.sectionId = null;
      this.csrfToken = null;
      this.isCompleted = false;
      this.lastSaveTime = 0;
      this.timerInterval = null;
      this.lastSaveRequest = null;
      this.isInitialized = false;
      this.lastSaveAttempt = Date.now(); // Track last save attempt to prevent rapid calls

      window.logger.info('[Timer] Initializing course timer');
      this.initializeWithConfig();
  }

  formatTime(seconds) {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${minutes}m ${remainingSeconds}s`; // ✅ Correct format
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

          window.logger.debug('[Timer] Progress updated:', {
              timeSpent: this.timeSpent,
              progressPercent,
          });
      } catch (error) {
          window.logger.error('[Timer] Error updating progress:', error);
      }
  }

  async saveProgress() {
    if (!this.csrfToken) {
        window.logger.error('[Timer] CSRF token is missing, skipping save');
        return;
    }
    
    if (this.timeSpent >= this.minTimeRequired) {
        window.logger.info('[Timer] Time already met, skipping database update');
        return; // 🛑 Prevent unnecessary DB updates
    }

    window.logger.debug('[Timer] saveProgress called');

    const now = Date.now();
    if (this.timeSpent === this.lastSaveTime || now - this.lastSaveAttempt < 30000) {
        window.logger.debug('[Timer] Skipping save: No new progress or save too frequent');
        return;
    }

    this.lastSaveAttempt = now;
    this.lastSaveTime = this.timeSpent;

    try {
        window.logger.info('[Timer] Saving progress:', { timeSpent: this.timeSpent, sectionId: this.sectionId });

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

        const data = await response.json();
        window.logger.debug('[Timer] saveProgress response:', data);

        if (data.status === 'success') {
            this.lastSaveTime = this.timeSpent;
            window.logger.info('[Timer] Progress saved successfully:', this.timeSpent);

            if (this.timeSpent >= this.minTimeRequired) {
                window.logger.info('[Timer] Minimum time met, stopping progress updates');
                return;
            }
        } else {
            window.logger.error('[Timer] Error saving progress:', data);
        }
    } catch (error) {
        window.logger.error('[Timer] Error saving progress:', error);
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
          this.setupVisibilityHandler();
          this.setupBeforeUnloadHandler();

          await this.saveProgress(); // Ensure initial progress is saved only if changed
      } catch (error) {
          window.logger.error('[Timer] Initialization error:', error);
      }
  }

  initTimer() {
    if (!this.isInitialized) {
        window.logger.warn('[Timer] Timer not initialized, skipping initTimer');
        return;
    }

    if (this.timerInterval) {
        window.logger.warn('[Timer] Timer is already running, skipping duplicate initTimer call');
        return;
    }

    this.timerInterval = setInterval(() => {
        if (document.visibilityState === 'visible') {
            if (this.timeSpent >= this.minTimeRequired) {
                clearInterval(this.timerInterval); // 🛑 Stop the timer once time is met
                window.logger.info('[Timer] Minimum time reached, stopping timer');
                return;
            }
            this.timeSpent++;
            this.updateProgress();

            if (this.timeSpent % 30 === 0 || this.timeSpent === this.minTimeRequired) {
                this.saveProgress();
            }
        }
    }, 1000);

    window.logger.info('[Timer] Timer interval set:', this.timerInterval);
}




  setupVisibilityHandler() {
      document.addEventListener('visibilitychange', () => {
          if (document.hidden) {
              this.saveProgress();
              clearInterval(this.timerInterval);
              this.timerInterval = null;
          } else {
              if (!this.timerInterval) {
                  this.initTimer();
              }
          }
      });
  }

  setupBeforeUnloadHandler() {
    window.addEventListener('beforeunload', (event) => {
        navigator.sendBeacon('/course/update_progress/', JSON.stringify({
            section_id: this.sectionId,
            time_spent: this.timeSpent
        }));
    });
}

}

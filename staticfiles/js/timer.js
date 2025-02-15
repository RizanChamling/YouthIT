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

        window.logger.info('[Timer] Initializing course timer');
        this.initializeWithConfig();
    }

    formatTime(seconds) {
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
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

              // ✅ Log to confirm timer is running
        console.log(`[Timer] Time Spent: ${this.timeSpent} seconds`);
        console.log(`[Timer] Progress: ${progressPercent}%`);

            window.logger.debug('[Timer] Progress updated:', {
                timeSpent: this.timeSpent,
                progressPercent,
                formattedTime: this.formatTime(this.timeSpent),
                elements: {
                    progressBar: !!progressBar,
                    timeSpentEl: !!timeSpentEl,
                    progressPercentEl: !!progressPercentEl
                }
            });
        } catch (error) {
            window.logger.error('[Timer] Error updating progress:', error);
        }
    }

    async saveProgress() {
      console.log(`[Timer] Saving progress: ${this.timeSpent} seconds`);
        window.logger.debug('[Timer] saveProgress called');
        // Don't save if no time has passed since last save
        if (this.timeSpent === this.lastSaveTime) {
            window.logger.debug('[Timer] No new progress to save');
            return;
        }

        // Cancel any pending save request
        if (this.lastSaveRequest) {
            clearTimeout(this.lastSaveRequest);
        }

        // Throttle save requests
        this.lastSaveRequest = setTimeout(async () => {
            try {
                window.logger.info('[Timer] Saving progress:', {
                    timeSpent: this.timeSpent,
                    sectionId: this.sectionId
                });

                const updateUrl = '/course/update_progress/';
                window.logger.debug('[Timer] updateProgress URL:', updateUrl);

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
                console.log('[Timer] Save Response:', data);

                window.logger.debug('[Timer] saveProgress response:', data);
                if (data.status === 'success') {
                  console.log('[Timer] Progress saved successfully.');
                    window.logger.info('[Timer] Progress saved successfully:', this.timeSpent);
                    this.lastSaveTime = this.timeSpent;
                    if (this.timeSpent >= this.minTimeRequired) {
                        window.logger.info('[Timer] Minimum time requirement met, reloading page');
                        location.reload();
                    }
                } else {
                  console.error('[Timer] Failed to save progress:', data);
                    window.logger.error('[Timer] Error saving progress:', data);
                }
            } catch (error) {
                window.logger.error('[Timer] Error saving progress:', error);
            }
        }, 1000); // Throttle to 1 second
    }

  async initializeWithConfig() {
    window.logger.debug('[Timer] initializeWithConfig called');
    const configElement = document.getElementById('timerConfig');
    if (!configElement) {
      window.logger.error('[Timer] Timer config element not found');
      console.error('[Timer] Timer config element not found');
      this.showError('Timer configuration not found');
      return;
    }

    try {
      const rawConfig = configElement.textContent.trim();
      window.logger.debug('[Timer] Raw config content:', rawConfig);
      console.log('[Timer] Raw config content:', rawConfig);

      if (!rawConfig) {
        throw new Error('Timer configuration is empty');
      }

      // Workaround: Extract JSON string using a regular expression,
      // and handle potential missing '}' at the end.
      let jsonMatch = rawConfig.match(/{[^}]*}/s);
      let jsonString = '';

      if (jsonMatch) {
          jsonString = jsonMatch[0];
          // Check if the extracted string is missing a closing brace
          if (!jsonString.trim().endsWith('}')) {
              jsonString += '}'; // Append the missing closing brace
          }
          window.logger.debug('[Timer] Extracted JSON string:', jsonString);
      } else {
          // If no match, try a more permissive regex (in case of malformed HTML)
          jsonMatch = rawConfig.match(/{.*}(?=<\/script>)/s);
          if (jsonMatch) {
              jsonString = jsonMatch[0];
              window.logger.warn('[Timer] Extracted JSON with permissive regex:', jsonString);
          }
          else {
            window.logger.error('[Timer] Could not extract JSON string from rawConfig:', rawConfig);
            throw new Error('Could not extract JSON string from timer configuration');
          }
      }

      let config;
      try {
        window.logger.debug('[Timer] Attempting to parse:', jsonString);
        config = JSON.parse(jsonString);
      } catch (parseError) {
        console.error('[Timer] Failed to parse config:', parseError);
        window.logger.error('[Timer] Failed to parse config:', {
          error: parseError,
          rawConfig: rawConfig,
          jsonString: jsonString
        });
        throw parseError;
      }

      window.logger.info('[Timer] Config loaded:', config);
      console.log('[Timer] Config loaded:', config);
      window.logger.debug('[Timer] config:', config);

      // Validate required configuration fields
      const requiredFields = {
        minTimeRequired: config.minTimeRequired,
        sectionId: config.sectionId,
        csrfToken: config.csrfToken
      };

      const missingFields = Object.entries(requiredFields)
        .filter(([, value]) => !value)
        .map(([field]) => field);

      if (missingFields.length > 0) {
        const error = `Missing required config fields: ${missingFields.join(', ')}`;
        window.logger.error('[Timer] ' + error);
        console.error('[Timer] ' + error);
        this.showError(error);
        return;
      }

      // Initialize timer state with strict type checking and logging
      this.timeSpent = Math.max(0, parseInt(config.initialTimeSpent) || 0);
      this.minTimeRequired = Math.max(0, parseInt(config.minTimeRequired));
      
      console.log('[Timer] Initialized values:', {
        timeSpent: this.timeSpent,
        minTimeRequired: this.minTimeRequired
      });
      this.sectionId = config.sectionId;
      this.csrfToken = config.csrfToken;
      this.isCompleted = Boolean(config.isCompleted);
      this.lastSaveTime = this.timeSpent;

      // Log initialization values
      window.logger.debug('[Timer] Initialized values:', { timeSpent: this.timeSpent, minTimeRequired: this.minTimeRequired, sectionId: this.sectionId, csrfToken: this.csrfToken, isCompleted: this.isCompleted });

      // Verify and initialize UI elements
      const elements = {
        progressBar: document.getElementById('timeProgress'),
        timeSpentEl: document.getElementById('timeSpent'),
        progressPercentEl: document.getElementById('progressPercent')
      };

      // Check for missing elements
      const missingElements = Object.entries(elements)
        .filter(([, element]) => !element)
        .map(([name]) => name);

      if (missingElements.length > 0) {
        window.logger.error('[Timer] Required timer elements not found:', missingElements);
        return;
      }
      window.logger.debug('[Timer] Required timer elements found:', missingElements);

      // Set initialization flag and start timer
      this.isInitialized = true;
      window.logger.info('[Timer] Initialization successful');

      // Initialize UI with current values
      this.updateProgress();
      this.initTimer();
      this.setupVisibilityHandler();
      this.setupBeforeUnloadHandler();

      // Force an immediate progress update to ensure UI is in sync
      await this.saveProgress();
    } catch (error) {
      window.logger.error('[Timer] Initialization error:', error);
      window.logger.error('[Timer] Config element:', configElement);
      if (configElement) {
        window.logger.error('[Timer] Config element textContent:', configElement.textContent);
      }
      
      this.showError('Error initializing timer: ' + error.message);
      console.error('[Timer] Initialization error:', error);
    }
  }

  initTimer() {
    console.log('[Timer] Timer started!');

    window.logger.debug('[Timer] initTimer called');
    if (!this.isInitialized) {
      window.logger.warn('[Timer] Timer not initialized - initTimer exiting');
      return;
    }

    this.updateProgress();

    window.logger.info('[Timer] Timer interval before:', this.timerInterval);

    if (this.timerInterval) {
      clearInterval(this.timerInterval);
      window.logger.info('[Timer] Cleared existing timer interval');
    }

    this.timerInterval = setInterval(() => {
      window.logger.debug('[Timer] Timer tick', { timeSpent: this.timeSpent, visibilityState: document.visibilityState });
      if (document.visibilityState === 'visible') {
        this.timeSpent++;
        this.updateProgress();

        console.log(`[Timer] Time Updated: ${this.timeSpent} seconds`);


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
        console.log('[Timer] Tab hidden, saving progress...');
        this.saveProgress();
        if (this.timerInterval) {
          clearInterval(this.timerInterval);
          this.timerInterval = null;
        }
      } else {
        console.log('[Timer] Tab active, resuming timer...');
        if (!this.timerInterval) {
          this.initTimer();
        }
      }
    });
  }

  setupBeforeUnloadHandler() {
    window.addEventListener('beforeunload', () => {
      this.saveProgress();
    });
  }
}

/*
document.addEventListener('DOMContentLoaded', () => {
  try {
    new CourseTimer();
  } catch (error) {
    console.error('Error creating timer:', error);
  }
});
*/

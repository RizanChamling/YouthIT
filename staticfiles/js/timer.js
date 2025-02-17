console.log("[🔥 DEBUG] Checking if timer.js is loaded...");

document.addEventListener("DOMContentLoaded", function () {
    console.log("[🔥 DEBUG] DOMContentLoaded fired! Waiting for `timerConfig`...");

    function initializeCourseTimer() {
        console.log("[🔥 DEBUG] Checking for `timerConfig`...");

        const configElement = document.getElementById("timerConfig");
        if (!configElement) {
            console.error("[❌ ERROR] `timerConfig` element not found! Retrying in 500ms...");
            setTimeout(initializeCourseTimer, 500);
            return;
        }

        console.log("[✅ DEBUG] `timerConfig` found:", configElement);

        let config;
        try {
            config = JSON.parse(configElement.textContent.trim());
            console.log("[🔥 DEBUG] Parsed `timerConfig`:", config);
        } catch (error) {
            console.error("[❌ ERROR] Failed to parse `timerConfig` JSON:", error);
            return;
        }

        if (!window.CourseTimerInstance) {
            console.log("[🔥 DEBUG] Attempting to create `CourseTimerInstance`...");
            try {
                window.CourseTimerInstance = new CourseTimer(config);
                console.log("[✅ DEBUG] `CourseTimerInstance` successfully created:", window.CourseTimerInstance);
            } catch (error) {
                console.error("[❌ ERROR] Failed to create `CourseTimerInstance`:", error);
            }
        } else {
            console.warn("[⚠️ WARNING] `CourseTimerInstance` already exists. Skipping reinitialization.");
        }
    }

    // 🚀 Delay execution slightly to allow `timer.js` to fully load
    setTimeout(initializeCourseTimer, 300);
});


// ✅ Class Definition
class CourseTimer {
    constructor(config) {
        this.timeSpent = config.initialTimeSpent || 0;
        this.minTimeRequired = config.minTimeRequired;
        this.sectionId = config.sectionId;
        this.csrfToken = document.querySelector("meta[name='csrf-token']").getAttribute("content");
        this.isCompleted = config.isCompleted;
        this.lastSaveTime = 0;
        this.timerInterval = null;
        this.isInitialized = false;

        console.log("[🔥 DEBUG] Initializing CourseTimer...");
        this.initTimer();
    }

    initTimer() {
        console.log("[Timer] Timer started!");

        if (this.isCompleted) {
            console.log("[✅ DEBUG] Section already completed, stopping timer.");
            this.markAsCompleted();
            return;
        }

        if (this.timerInterval) {
            clearInterval(this.timerInterval);
        }

        this.timerInterval = setInterval(() => {
            if (document.visibilityState === "visible") {
                if (this.timeSpent >= this.minTimeRequired || this.isCompleted) {
                    console.log("[✅ DEBUG] Minimum time reached! Stopping timer.");
                    clearInterval(this.timerInterval);
                    this.markAsCompleted();
                    return;
                }

                this.timeSpent++;
                this.updateProgress();

                if (this.timeSpent % 30 === 0) {
                    this.saveProgress();
                }
            }
        }, 1000);
    }

    updateProgress() {
        const progressPercent = Math.min((this.timeSpent / this.minTimeRequired) * 100, 100);

        requestAnimationFrame(() => {
            document.getElementById("timeProgress").style.width = `${progressPercent}%`;
            document.getElementById("progressPercent").textContent = `${Math.round(progressPercent)}%`;
            document.getElementById("timeSpent").textContent = `${Math.floor(this.timeSpent / 60)}m ${this.timeSpent % 60}s`;

            if (this.timeSpent >= this.minTimeRequired) {
                console.log("[✅ DEBUG] Minimum time reached! Marking section as completed.");
                this.markAsCompleted();
            }
        });

        console.log(`[Timer] Progress Updated: ${progressPercent}%`);
    }

    async saveProgress() {
        console.log(`[🔥 DEBUG] Sending progress update: ${this.timeSpent} seconds`);
        const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;

        if (this.timeSpent === this.lastSaveTime) {
            console.log("[🔥 DEBUG] No new progress to save.");
            return;
        }

        try {
          const response = await fetch('/api/course/update_progress/', { 
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken,
            },
            body: JSON.stringify({ section_id: sectionId, time_spent: timeSpent }),
        });
        
        
        
        

            const data = await response.json();
            console.log("[🔥 DEBUG] Save Response:", data);

            if (data.status === "success") {
                this.lastSaveTime = this.timeSpent;

                if (data.completed) {
                    this.markAsCompleted();
                }
            } else {
                console.error("[❌ DEBUG] Failed to save progress:", data);
            }
        } catch (error) {
            console.error("[❌ DEBUG] Error saving progress:", error);
        }
    }

    markAsCompleted() {
        console.log("[✅ DEBUG] Marking section as completed...");
        document.querySelector(".badge.bg-warning").textContent = "Completed";
        document.getElementById("timeProgress").style.width = "100%";
        document.getElementById("progressPercent").textContent = "100%";
        document.getElementById("timeSpent").textContent = `${this.minTimeRequired / 60}m 00s`;

        setTimeout(() => {
            const nextSectionLink = document.querySelector(".navigation-buttons a.btn-primary");
            if (nextSectionLink) {
                window.location.href = nextSectionLink.href;
            }
        }, 2000);
    }
}

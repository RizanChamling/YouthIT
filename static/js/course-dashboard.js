// Course Dashboard Logging and Diagnostics
class CourseDashboard {
    constructor() {
        console.log('[Dashboard] Initializing course dashboard');
        this.initializeDashboard();
    }

    initializeDashboard() {
        try {
            console.log('[Dashboard] Starting dashboard initialization');
            
            // Log initial page state
            this.logPageState();
            
            // Monitor section content
            this.setupSectionMonitoring();
            
            // Monitor progress updates
            this.setupProgressTracking();
            
            console.log('[Dashboard] Dashboard initialization completed');
        } catch (error) {
            console.error('[Dashboard] Initialization error:', {
                error: error,
                stack: error.stack
            });
        }
    }

    logPageState() {
        // Log current section information
        const currentSection = document.querySelector('.section-content-inner');
        console.log('[Dashboard] Current section state:', {
            exists: !!currentSection,
            content: currentSection ? {
                height: currentSection.offsetHeight,
                visibility: window.getComputedStyle(currentSection).visibility,
                display: window.getComputedStyle(currentSection).display,
                overflow: window.getComputedStyle(currentSection).overflow
            } : null
        });

        // Log progress bar state
        const progressBar = document.querySelector('.progress-bar');
        if (progressBar) {
            console.log('[Dashboard] Progress bar state:', {
                width: progressBar.style.width,
                ariaValue: progressBar.getAttribute('aria-valuenow'),
                computedWidth: window.getComputedStyle(progressBar).width
            });
        }

        // Log section list state
        const sectionList = document.querySelector('.section-list');
        if (sectionList) {
            const sections = sectionList.querySelectorAll('.section-item');
            console.log('[Dashboard] Section list state:', {
                totalSections: sections.length,
                visibleSections: Array.from(sections).filter(s => 
                    window.getComputedStyle(s).display !== 'none'
                ).length,
                activeSections: Array.from(sections).filter(s => 
                    s.classList.contains('active')
                ).length
            });
        }
    }

    setupSectionMonitoring() {
        // Monitor section content changes
        const sectionContent = document.querySelector('.section-content');
        if (sectionContent) {
            console.log('[Dashboard] Setting up section content monitoring');
            
            // Create an observer for content changes
            const observer = new MutationObserver((mutations) => {
                mutations.forEach((mutation) => {
                    console.log('[Dashboard] Section content changed:', {
                        type: mutation.type,
                        target: mutation.target.className,
                        addedNodes: mutation.addedNodes.length,
                        removedNodes: mutation.removedNodes.length
                    });
                    this.logPageState();
                });
            });

            observer.observe(sectionContent, {
                childList: true,
                subtree: true,
                attributes: true
            });
        }

        // Monitor section link clicks
        const sectionLinks = document.querySelectorAll('.section-item a');
        sectionLinks.forEach(link => {
            link.addEventListener('click', (event) => {
                console.log('[Dashboard] Section link clicked:', {
                    href: link.getAttribute('href'),
                    isLocked: link.classList.contains('locked'),
                    parentClasses: link.parentElement.className
                });
            });
        });
    }

    setupProgressTracking() {
        // Monitor progress updates
        const progressBars = document.querySelectorAll('.progress-bar');
        progressBars.forEach(bar => {
            console.log('[Dashboard] Progress bar found:', {
                parentClass: bar.parentElement.className,
                width: bar.style.width,
                ariaValue: bar.getAttribute('aria-valuenow')
            });

            // Create an observer for progress changes
            const observer = new MutationObserver((mutations) => {
                mutations.forEach((mutation) => {
                    if (mutation.type === 'attributes' && mutation.attributeName === 'style') {
                        console.log('[Dashboard] Progress updated:', {
                            newWidth: bar.style.width,
                            newAriaValue: bar.getAttribute('aria-valuenow'),
                            timestamp: new Date().toISOString()
                        });
                    }
                });
            });

            observer.observe(bar, {
                attributes: true,
                attributeFilter: ['style']
            });
        });
    }
}

// Initialize dashboard when DOM is ready
/*
document.addEventListener('DOMContentLoaded', () => {
    try {
        console.log('[Dashboard] DOM Content Loaded - Starting dashboard initialization');
        new CourseDashboard();
    } catch (error) {
        console.error('[Dashboard] Error creating dashboard:', error);
    }
});
*/

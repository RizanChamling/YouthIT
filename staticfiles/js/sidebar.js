console.log('[Sidebar] sidebar.js loaded'); // Log outside DOMContentLoaded

/*
document.addEventListener('DOMContentLoaded', () => {
    console.log('[Sidebar] DOMContentLoaded event fired'); // Log inside DOMContentLoaded

    try {
        new CourseSidebar(); // Instantiate the class
    } catch (error) {
        console.error('Error creating sidebar:', error);
    }
});
*/

class CourseSidebar {
    constructor() {
        this.MOBILE_BREAKPOINT = 768;
        this.isInitialized = false;
        this.sidebar = document.getElementById('sectionSidebar');

        if (!this.sidebar) {
            console.error('[Sidebar] Sidebar element not found in DOM');
            return;
        }

        // Initialize isCollapsed
        this.isCollapsed = false;
        console.log('[Sidebar] Constructor: isCollapsed initial value:', this.isCollapsed);

        this.initializeSidebar();
        this.setupEventListeners();
    }

    isMobileView() {
        const isMobile = window.innerWidth <= this.MOBILE_BREAKPOINT;
        console.log('[Sidebar] isMobileView:', isMobile);
        return isMobile;
    }

    initializeSidebar() {
        if (!this.sidebar) return;

        try {
            // Clear any existing classes
            this.sidebar.classList.remove('collapsed', 'expanded');
            // this.sidebar.classList.add('collapsed'); // Don't add collapsed by default

            console.log('[Sidebar] initializeSidebar: Classes after removing "collapsed/expanded":', Array.from(this.sidebar.classList));

            const toggleButton = this.sidebar.querySelector('.toggle-sidebar');
            if (toggleButton) {
                // If sidebar is collapsed on mobile, we need to set aria-expanded to false
                toggleButton.setAttribute('aria-expanded', this.isMobileView() ? 'false' : 'true');
                toggleButton.setAttribute('aria-label', this.isMobileView() ? 'Expand course sections sidebar' : 'Collapse course sections sidebar');
            }

            this.isInitialized = true;
        } catch (error) {
            console.error('[Sidebar] Initialization error:', error);
        }
    }

    toggleSidebar() {
        if (!this.sidebar) return;

        try {
            const toggleButton = this.sidebar.querySelector('.toggle-sidebar');
            if (!toggleButton) return;

            this.isCollapsed = !this.isCollapsed;
      this.sidebar.classList.toggle('collapsed', this.isCollapsed);
      console.log('[Sidebar] toggleSidebar: isCollapsed after toggle:', this.isCollapsed);
      console.log('[Sidebar] toggleSidebar: Classes after toggle:', Array.from(this.sidebar.classList));

      // Toggle classes on the button itself.
      toggleButton.classList.toggle('expanded', !this.isCollapsed);
      toggleButton.classList.toggle('collapsed-button', this.isCollapsed);


      toggleButton.setAttribute('aria-expanded', (!this.isCollapsed).toString());
      toggleButton.setAttribute('aria-label',
        this.isCollapsed ? 'Expand course sections sidebar' : 'Collapse course sections sidebar'
      );
    } catch (error) {
      console.error('[Sidebar] Toggle error:', error);
    }
  }

    setupEventListeners() {
        // console.log('[Sidebar] Setting up event listeners');

        const toggleButton = this.sidebar.querySelector('.toggle-sidebar');
        if (toggleButton) {
            // console.log('[Sidebar] Found toggle button, setting up click handler');

            toggleButton.addEventListener('click', () => {
                // console.log('[Sidebar] Toggle button clicked');
                this.toggleSidebar();
            });

            toggleButton.setAttribute('aria-controls', 'sectionSidebar');
            toggleButton.setAttribute('aria-expanded', 'true');
            toggleButton.setAttribute('aria-label', 'Collapse course sections sidebar');

            toggleButton.addEventListener('keydown', (event) => {
                // console.log('[Sidebar] Keyboard event on toggle:', event.key);
                if (event.key === 'Enter' || event.key === ' ') {
                    event.preventDefault();
                    this.toggleSidebar();
                }
            });
        } else {
            console.error('[Sidebar] Toggle button not found in sidebar');
        }

        const sectionLinks = this.sidebar.querySelectorAll('.section-item a');
        // console.log('[Sidebar] Setting up section links:', {
        //     totalLinks: sectionLinks.length
        // });

        sectionLinks.forEach((link, index) => {
            if (link.classList.contains('locked')) {
                link.setAttribute('aria-disabled', 'true');
                link.setAttribute('tabindex', '-1');
            } else {
                link.setAttribute('tabindex', '0');
            }
            // console.log(`[Sidebar] Configured link ${index + 1}:`, {
            //     href: link.getAttribute('href'),
            //     isLocked: link.classList.contains('locked'),
            //     isActive: link.classList.contains('active'),
            //     classes: Array.from(link.classList),
            //     parentClasses: Array.from(link.parentElement.classList),
            //     tabindex: link.getAttribute('tabindex')
            // });
        });

        let resizeTimeout;
        window.addEventListener('resize', () => {
            // console.log('[Sidebar] Window resize event triggered');

            if (resizeTimeout) {
                clearTimeout(resizeTimeout);
            }

            resizeTimeout = setTimeout(() => {
                // Only re-initialize if the view mode (mobile/desktop) has changed
                const currentIsMobile = this.isMobileView();
                if (this.isInitialized && (this.isMobile !== currentIsMobile)) {
                  console.log('[Sidebar] Resize timeout completed, reinitializing. Was mobile:', this.isMobile, 'Now:', currentIsMobile);
                    this.isMobile = currentIsMobile;
                    this.initializeSidebar();
                }
            }, 500); // Increased timeout
        });
      this.isMobile = this.isMobileView(); // Initialize isMobile
        // console.log('[Sidebar] Event listeners setup completed');
    }
}

// Save original console methods BEFORE any overrides
const originalConsole = {
    log: console.log.bind(console),
    info: console.info.bind(console),
    warn: console.warn.bind(console),
    error: console.error.bind(console),
    debug: console.debug.bind(console)
};

class FrontendLogger {
    constructor() {
        this.logQueue = [];
        this.batchSize = 10;
        this.flushInterval = 5000; // 5 seconds
        this.lastFlush = Date.now();
        this.isLogging = false; // Add guard flag
        this.setupIntervalFlush();
    }

    static getInstance() {
        if (!FrontendLogger.instance) {
            FrontendLogger.instance = new FrontendLogger();
        }
        return FrontendLogger.instance;
    }

    log(level, message, context = {}) {
        // Prevent recursive logging
        if (this.isLogging) {
            originalConsole.log(message); // Use saved reference
            return;
        }

        // Skip logging if message is from our own logger
        if (message && typeof message === 'string' && message.startsWith('[Logger]')) {
            return;
        }

        this.isLogging = true;

        try {
            const logEntry = {
                timestamp: new Date().toISOString(),
                level: level,
                message: message,
                url: window.location.href,
                userAgent: navigator.userAgent,
                context: {
                    ...context,
                    viewportWidth: window.innerWidth,
                    viewportHeight: window.innerHeight,
                    pathname: window.location.pathname
                }
            };

            this.logQueue.push(logEntry);

            if (this.logQueue.length >= this.batchSize) {
                this.flush();
            }
        } finally {
            this.isLogging = false;
        }
    }

    debug(message, context = {}) {
        this.log('DEBUG', message, context);
    }

    info(message, context = {}) {
        this.log('INFO', message, context);
    }

    warning(message, context = {}) {
        this.log('WARNING', message, context);
    }

    error(message, context = {}) {
        this.log('ERROR', message, context);
    }

    setupIntervalFlush() {
        setInterval(() => {
            const now = Date.now();
            if (now - this.lastFlush >= this.flushInterval && this.logQueue.length > 0) {
                this.flush();
            }
        }, this.flushInterval);
    }

    async flush() {
        if (this.logQueue.length === 0 || this.isLogging) return;

        this.isLogging = true;
        const logsToSend = [...this.logQueue];
        this.logQueue = [];
        this.lastFlush = Date.now();

        try {
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value;
            const response = await fetch('/api/log/frontend/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken
                },
                body: JSON.stringify({
                    logs: logsToSend
                })
            });

            if (!response.ok) {
                originalConsole.error('Failed to send logs to server:', response.statusText);
                // Put the logs back in the queue
                this.logQueue = [...logsToSend, ...this.logQueue];
            }
        } catch (error) {
            originalConsole.error('Error sending logs to server:', error);
            // Put the logs back in the queue
            this.logQueue = [...logsToSend, ...this.logQueue];
        } finally {
            this.isLogging = false;
        }
    }
}

// Create global logger instance
window.logger = FrontendLogger.getInstance();

// Helper function to check if a message is from our logger
function isLoggerMessage(message) {
    return message && typeof message === 'string' && message.startsWith('[Logger]');
}

// Override console methods with guards against recursion
const overrideConsole = (method, loggerMethod) => {
    console[method] = function(...args) {
        // Always call original first
        originalConsole[method].apply(console, args);
        
        // Skip logging if it's a logger message or if we're already logging
        if (args.length > 0 && !isLoggerMessage(args[0]) && !window.logger.isLogging) {
            window.logger[loggerMethod](`[Logger] ${args[0]}`, args.length > 1 ? { context: args.slice(1) } : {});
        }
    };
};

overrideConsole('log', 'info');
overrideConsole('info', 'info');
overrideConsole('warn', 'warning');
overrideConsole('error', 'error');
overrideConsole('debug', 'debug');

// Add global error handler
window.addEventListener('error', (event) => {
    window.logger.error('Uncaught error', {
        message: event.message,
        filename: event.filename,
        lineno: event.lineno,
        colno: event.colno,
        error: event.error?.stack
    });
});

// Add unhandled promise rejection handler
window.addEventListener('unhandledrejection', (event) => {
    window.logger.error('Unhandled promise rejection', {
        reason: event.reason?.stack || event.reason
    });
});
